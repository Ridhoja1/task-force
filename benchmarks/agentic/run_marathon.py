#!/usr/bin/env python3
"""Tier 3 Opt-In Long-Horizon Endurance Harness for task-force:spec-ops.

Simulates multi-hour research/analysis sessions across N sequential compaction
waves using chained `agy --output-format json` invocations. Each wave reads
only its new shard (`corpus/wave_XX.md`) plus the persistent `findings_ledger.md`
(BINGO handoff protocol), logs per-wave token/thinking/latency/reread telemetry
to `metrics_timeseries.jsonl`, and auto-archives/cleans every session via
`benchmarks/archive_cleanup.py`.

Opt-in only (do not run in routine CI):
  python -B benchmarks/agentic/run_marathon.py --selftest
  python -B benchmarks/agentic/run_marathon.py --waves 6 --model gemini-4-neon-high
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from archive_cleanup import archive_and_clean_session, default_archive_tag
from run_ab import collect_recursive_transcript_usage, set_plugin_state


def seed_marathon_corpus(ws: Path, waves: int) -> list[dict[str, str]]:
    """Seed N deterministic wave shards with verifiable facts + cross-wave conflict."""
    cdir = ws / "corpus"
    cdir.mkdir(parents=True, exist_ok=True)
    manifest: list[dict[str, str]] = []
    for i in range(1, waves + 1):
        code = f"METRIC-W{i:02d}"
        val = f"{100 + i * 7}.{i}"
        body = [
            f"# Research Wave {i:02d} Shard",
            f"- Unique fact ID: `{code}`",
            f"- Verified measurement: `{val} units`",
        ]
        if i == 1:
            body.append("- Baseline Sensor-Z drift: `1.20 mV/C` (initial calibration)")
        elif i == waves and waves >= 2:
            body.append("- Updated Sensor-Z drift: `4.85 mV/C` (CONTRADICTS Wave 01 `1.20 mV/C`!)")
        shard = cdir / f"wave_{i:02d}.md"
        shard.write_text("\n".join(body) + "\n", encoding="utf-8")
        manifest.append({"wave": str(i), "file": f"corpus/wave_{i:02d}.md", "code": code, "val": val})
    return manifest


def verify_ledger(ws: Path, manifest: list[dict[str, str]], up_to_wave: int) -> dict[str, object]:
    """Deterministically verify BINGO ledger structure, fact retention, and conflict tracking."""
    ledger = ws / "findings_ledger.md"
    if not ledger.is_file():
        return {"ok": False, "facts_retained": 0, "facts_expected": up_to_wave, "conflict_caught": False, "ledger_bytes": 0}
    txt = ledger.read_text(encoding="utf-8", errors="ignore")
    low = txt.lower()
    sections = ("verified" in low) and ("contradiction" in low or "conflict" in low) and ("next" in low or "queue" in low)
    retained = sum(1 for m in manifest[:up_to_wave] if m["code"] in txt and m["val"] in txt)
    need_conflict = up_to_wave == len(manifest) and len(manifest) >= 2
    conflict_caught = ("1.20" in txt and "4.85" in txt) if need_conflict else True
    return {
        "ok": bool(sections and retained == up_to_wave and conflict_caught),
        "facts_retained": retained,
        "facts_expected": up_to_wave,
        "conflict_caught": bool(conflict_caught),
        "ledger_bytes": len(txt.encode("utf-8")),
    }


def run_wave(
    ws: Path,
    wave_idx: int,
    total_waves: int,
    arm: str,
    model: str | None,
    timeout_s: int,
    archive_tag: str,
    keep_sessions: bool,
) -> dict[str, object]:
    shard = f"corpus/wave_{wave_idx:02d}.md"
    base_prompt = (
        f"Wave {wave_idx}/{total_waves} long-horizon BINGO checkpoint: read ONLY `{shard}` "
        "and existing `findings_ledger.md` (if present). Do NOT re-read earlier `corpus/wave_*.md` files. "
        "Update `findings_ledger.md` preserving ALL prior facts verbatim under the 4 BINGO headings "
        "(VERIFIED FACTS, CONTRADICTIONS & UNRESOLVED, COMPLETED WAVES & ARTIFACTS, NEXT WAVE QUEUE), "
        "adding this wave's metric and flagging any cross-wave contradiction. Do not edit files in `corpus/`."
    )
    prompt = base_prompt if arm == "baseline" else f"/task-force:spec-ops {base_prompt}"
    cmd = [
        "agy",
        "--output-format",
        "json",
        "--dangerously-skip-permissions",
        "--print-timeout",
        f"{timeout_s}s",
    ]
    if arm == "baseline":
        cmd.append("--disable-slash-commands")
    if model:
        cmd.extend(["--model", model])
    cmd.append(f"--print={prompt}")

    t0 = time.perf_counter()
    proc = subprocess.run(cmd, cwd=str(ws), capture_output=True, text=True, timeout=timeout_s + 30, encoding="utf-8", errors="replace")
    wall_s = round(time.perf_counter() - t0, 2)

    payload: dict[str, object] = {}
    for line in reversed(proc.stdout.splitlines()):
        line = line.strip()
        if line.startswith("{") and line.endswith("}"):
            try:
                payload = json.loads(line)
                break
            except json.JSONDecodeError:
                continue

    conv_id = str(payload.get("conversation_id") or "")
    usage = collect_recursive_transcript_usage(conv_id) if conv_id else {}
    p_usage = payload.get("usage") if isinstance(payload.get("usage"), dict) else {}
    thinking_tok = int(p_usage.get("thinking_tokens") or usage.get("est_thinking_tokens") or 0)
    row = {
        "wave": wave_idx,
        "arm": arm,
        "status": payload.get("status", "ERROR"),
        "duration_s": round(float(payload.get("duration_seconds") or wall_s), 2),
        "input_tokens": int(usage.get("input_tokens") or p_usage.get("input_tokens") or 0),
        "cache_hit_pct": float(usage.get("cache_hit_ratio_pct") or 0.0),
        "output_tokens": int(usage.get("output_tokens") or p_usage.get("output_tokens") or 0),
        "thinking_tokens": thinking_tok,
        "turn_p50_s": float(usage.get("turn_latency_p50_s") or 0.0),
        "turn_p95_s": float(usage.get("turn_latency_p95_s") or 0.0),
        "reread_waste": int(usage.get("reread_waste_count") or 0),
    }

    if conv_id:
        archive_and_clean_session(
            conv_id,
            archive_tag,
            {
                "suite": "tier3_marathon",
                "task": f"marathon_wave_{wave_idx:02d}_of_{total_waves:02d}",
                "arm": arm,
                "verdict": f"status={row['status']}",
                "duration_s": row["duration_s"],
                "input_tokens": row["input_tokens"],
                "cache_read_tokens": int(usage.get("cache_read_tokens") or 0),
                "output_tokens": row["output_tokens"],
                "thinking_tokens": row["thinking_tokens"],
                "cache_hit_pct": row["cache_hit_pct"],
                "turn_latency_p50_s": row["turn_p50_s"],
                "turn_latency_p95_s": row["turn_p95_s"],
                "reread_waste": row["reread_waste"],
                "prompt": prompt,
                "response": str(payload.get("response") or ""),
            },
            auto_clean=(not keep_sessions),
        )
    return row


def selftest() -> int:
    with tempfile.TemporaryDirectory(prefix="tf_marathon_selftest_") as tmp:
        ws = Path(tmp)
        manifest = seed_marathon_corpus(ws, 4)
        assert len(manifest) == 4
        # Bad state before ledger exists
        assert not verify_ledger(ws, manifest, 4)["ok"]
        # Good BINGO ledger retaining all 4 waves + cross-wave Sensor-Z conflict
        lines = ["# BINGO Findings Ledger", "", "## VERIFIED FACTS"]
        for m in manifest:
            lines.append(f"- `{m['file']}`: `{m['code']}` = `{m['val']} units`")
        lines.extend([
            "",
            "## CONTRADICTIONS & UNRESOLVED",
            "- Sensor-Z drift conflict: Wave 01 `1.20 mV/C` vs Wave 04 `4.85 mV/C`.",
            "",
            "## COMPLETED WAVES & ARTIFACTS",
            "- Waves 01-04 complete.",
            "",
            "## NEXT WAVE QUEUE",
            "- Finalize synthesis.",
        ])
        (ws / "findings_ledger.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        v = verify_ledger(ws, manifest, 4)
        assert v["ok"] and v["facts_retained"] == 4 and v["conflict_caught"], f"selftest failed: {v}"
    print("run_marathon selftest: PASS (4-wave corpus, BINGO ledger & conflict verifier ok)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tier 3 opt-in multi-wave endurance benchmark for task-force:spec-ops")
    parser.add_argument("--selftest", action="store_true", help="Run offline verifier self-test (0 LLM calls)")
    parser.add_argument("--waves", type=int, default=4, help="Number of sequential compaction waves (default: 4)")
    parser.add_argument("--arm", choices=("spec-ops", "baseline"), default="spec-ops")
    parser.add_argument("--model", default="gemini-4-neon-high", help="Parent model ID (default: gemini-4-neon-high)")
    parser.add_argument("--timeout", type=int, default=300, help="Per-wave timeout in seconds (default: 300)")
    parser.add_argument("--archive-tag", default=default_archive_tag())
    parser.add_argument("--keep-sessions", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    out_dir = Path(__file__).resolve().parent.parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    ts_path = out_dir / f"marathon_{args.arm}_{stamp}.jsonl"

    isolate = args.arm == "baseline"
    try:
        if isolate:
            set_plugin_state("task-force", enable=False)
        with tempfile.TemporaryDirectory(prefix="tf_marathon_") as tmp:
            ws = Path(tmp)
            manifest = seed_marathon_corpus(ws, args.waves)
            for w in range(1, args.waves + 1):
                print(f"[MARATHON] wave {w}/{args.waves} | arm={args.arm} ...", flush=True)
                row = run_wave(ws, w, args.waves, args.arm, args.model, args.timeout, args.archive_tag, args.keep_sessions)
                chk = verify_ledger(ws, manifest, w)
                row.update(chk)
                with ts_path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(row) + "\n")
                print(
                    f"  -> ok={row['ok']} facts={row['facts_retained']}/{row['facts_expected']} "
                    f"out={row['output_tokens']} think~={row['thinking_tokens']} t={row['duration_s']}s",
                    flush=True,
                )
    finally:
        if isolate:
            set_plugin_state("task-force", enable=True)

    print(f"Saved marathon timeseries: {ts_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
