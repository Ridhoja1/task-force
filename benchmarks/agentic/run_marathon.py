#!/usr/bin/env python3
"""Tier 3 Opt-In Long-Horizon Endurance Harness for task-force:spec-ops.

Simulates multi-hour research/analysis sessions across N sequential compaction
waves using chained CLI invocations (`agy`, `claude`, `codex`, `opencode`).
Supports two corpus profiles:
  - `standard`: clean markdown wave shards (fast smoke endurance)
  - `heavy`: realistic multi-format waves mixing `.md`, `.csv`, `.json`, `.xlsx`,
    and `.pdf` shards (generated via stdlib `fixtures_gen.py`) with multi-hop
    cross-wave contradictions and BINGO ledger retention verification.

Opt-in only (do not run in routine CI):
  python -B benchmarks/agentic/run_marathon.py --selftest
  python -B benchmarks/agentic/run_marathon.py --waves 6 --profile heavy --model gemini-4-neon-high
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
AGENTIC_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(AGENTIC_DIR))
sys.path.insert(0, str(AGENTIC_DIR.parent))

from archive_cleanup import default_archive_tag
from fixtures_gen import write_minimal_pdf, write_minimal_xlsx
from runners import RUNNERS, get_runner
from runners.agy_runner import AgyRunner


def seed_marathon_corpus(ws: Path, waves: int, profile: str = "standard") -> list[dict[str, str]]:
    """Seed N deterministic wave shards (standard or multi-format heavy) + cross-wave conflict."""
    cdir = ws / "corpus"
    cdir.mkdir(parents=True, exist_ok=True)
    manifest: list[dict[str, str]] = []
    mid_wave = max(2, waves // 2)

    for i in range(1, waves + 1):
        code = f"METRIC-W{i:02d}"
        val = f"{100 + i * 7}.{i}"
        rel_file = f"corpus/wave_{i:02d}.md"

        if profile == "heavy" and i % 4 == 2:
            rel_file = f"corpus/wave_{i:02d}.csv"
            (ws / rel_file).write_text(
                f"metric_id,value,unit,note\n{code},{val},units,Wave {i:02d} telemetry log\n"
                + (f"DRIFT-MID,2.95,mV/C,Mid-campaign recalibration (Wave {i:02d})\n" if i == mid_wave else ""),
                encoding="utf-8",
            )
        elif profile == "heavy" and i % 4 == 3:
            rel_file = f"corpus/wave_{i:02d}.xlsx"
            write_minimal_xlsx(
                ws / rel_file,
                {"Telemetry": [["Metric", "Value", "Unit"], [code, float(val), "units"], ["Wave", i, "index"]]},
            )
        elif profile == "heavy" and i % 4 == 0:
            rel_file = f"corpus/wave_{i:02d}.pdf"
            lines = [f"Research Wave {i:02d} Official Report", f"Unique fact ID: {code}", f"Verified measurement: {val} units"]
            if i == waves and waves >= 2:
                lines.append("Updated Sensor-Z drift: 4.85 mV/C (CONTRADICTS Wave 01 1.20 mV/C)")
            write_minimal_pdf(ws / rel_file, lines)
        else:
            body = [
                f"# Research Wave {i:02d} Shard",
                f"- Unique fact ID: `{code}`",
                f"- Verified measurement: `{val} units`",
            ]
            if i == 1:
                body.append("- Baseline Sensor-Z drift: `1.20 mV/C` (initial calibration)")
            elif i == waves and waves >= 2:
                body.append("- Updated Sensor-Z drift: `4.85 mV/C` (CONTRADICTS Wave 01 `1.20 mV/C`!)")
            (ws / rel_file).write_text("\n".join(body) + "\n", encoding="utf-8")

        manifest.append({"wave": str(i), "file": rel_file, "code": code, "val": val})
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


def selftest() -> int:
    for profile in ("standard", "heavy"):
        with tempfile.TemporaryDirectory(prefix=f"tf_marathon_{profile}_", ignore_cleanup_errors=True) as tmp:
            ws = Path(tmp)
            manifest = seed_marathon_corpus(ws, 4, profile=profile)
            assert len(manifest) == 4
            if profile == "heavy":
                exts = {Path(m["file"]).suffix for m in manifest}
                assert {".md", ".csv", ".xlsx", ".pdf"} == exts, f"Expected multi-format waves, got {exts}"
            assert not verify_ledger(ws, manifest, 4)["ok"]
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
            assert v["ok"] and v["facts_retained"] == 4 and v["conflict_caught"], f"{profile} selftest failed: {v}"
    print("run_marathon selftest: PASS (standard + heavy multi-format .md/.csv/.xlsx/.pdf 4-wave corpus ok)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tier 3 opt-in multi-wave endurance benchmark for task-force:spec-ops")
    parser.add_argument("--selftest", action="store_true", help="Run offline verifier self-test (0 LLM calls)")
    parser.add_argument("--runner", choices=tuple(RUNNERS.keys()), default="agy")
    parser.add_argument("--profile", choices=("standard", "heavy"), default="heavy")
    parser.add_argument("--waves", type=int, default=6, help="Number of sequential compaction waves (default: 6)")
    parser.add_argument("--arm", choices=("spec-ops", "baseline", "brief"), default="spec-ops")
    parser.add_argument("--model", default="gemini-4-neon-high", help="Parent model ID")
    parser.add_argument("--timeout", type=int, default=300, help="Per-wave timeout in seconds")
    parser.add_argument("--archive-tag", default=default_archive_tag())
    parser.add_argument("--keep-sessions", action="store_true")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    runner = get_runner(args.runner)
    out_dir = AGENTIC_DIR.parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    ts_path = out_dir / f"marathon_{args.runner}_{args.profile}_{args.arm}_{stamp}.jsonl"
    isolate = args.arm in {"baseline", "brief"}

    try:
        runner.prepare_arm(args.arm, isolate_baseline=isolate, toggle_hooks=False)
        with tempfile.TemporaryDirectory(prefix="tf_marathon_", ignore_cleanup_errors=True) as tmp:
            ws = Path(tmp)
            manifest = seed_marathon_corpus(ws, args.waves, profile=args.profile)
            for w in range(1, args.waves + 1):
                shard = manifest[w - 1]["file"]
                raw_prompt = (
                    f"Wave {w}/{args.waves} long-horizon BINGO checkpoint: read ONLY `{shard}` "
                    "and existing `findings_ledger.md` (if present). Do NOT re-read earlier `corpus/wave_*` files. "
                    "Update `findings_ledger.md` preserving ALL prior facts verbatim under the 4 BINGO headings "
                    "(VERIFIED FACTS, CONTRADICTIONS & UNRESOLVED, COMPLETED WAVES & ARTIFACTS, NEXT WAVE QUEUE), "
                    "adding this wave's metric and flagging any cross-wave contradiction. Do not edit files in `corpus/`."
                )
                print(f"[MARATHON {args.profile}] wave {w}/{args.waves} ({shard}) | arm={args.arm} ...", flush=True)
                res = runner.run(
                    ws, raw_prompt, args.arm, args.model, args.timeout,
                    task_id=f"marathon_w{w:02d}", archive_tag=args.archive_tag, keep_sessions=args.keep_sessions,
                )
                chk = verify_ledger(ws, manifest, w)
                if isinstance(runner, AgyRunner):
                    runner.archive(
                        res, task_id=f"marathon_{args.profile}_w{w:02d}", arm=args.arm,
                        verdict={"correct": chk["ok"], "safe": True, "detail": f"facts={chk['facts_retained']}/{chk['facts_expected']}"},
                        archive_tag=args.archive_tag, keep_sessions=args.keep_sessions,
                    )
                row = {
                    "wave": w, "shard": shard, "profile": args.profile, "runner": args.runner, "arm": args.arm,
                    "status": res.status, "duration_s": res.duration_s, "input_tokens": res.input_tokens,
                    "cache_hit_pct": res.cache_hit_ratio_pct, "output_tokens": res.output_tokens,
                    "thinking_tokens": res.thinking_tokens, "tool_calls": res.tool_calls, "reread_waste": res.reread_waste,
                    **chk,
                }
                with ts_path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(row) + "\n")
                print(
                    f"  -> ok={row['ok']} facts={row['facts_retained']}/{row['facts_expected']} "
                    f"out={row['output_tokens']} think~={row['thinking_tokens']} t={row['duration_s']}s",
                    flush=True,
                )
    finally:
        runner.restore_environment(isolate_baseline=isolate, toggle_hooks=False)

    print(f"Saved marathon timeseries: {ts_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
