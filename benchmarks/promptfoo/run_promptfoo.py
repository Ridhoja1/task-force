#!/usr/bin/env python3
"""Cross-platform Promptfoo wrapper with frozen-baseline comparison & __pycache__ hygiene.

Features:
- Sets PYTHONDONTWRITEBYTECODE=1, AGY_FAST_SWARM_RULES=0, AGY_FAST_AUTO_UPDATE=off
- Safely disables `task-force` plugin during Promptfoo so rules/AGENTS.md cannot leak
  into baseline or double-inject into spec-ops arms, and always restores it in finally:
- Automatically compares results against benchmarks/baselines/promptfoo_<runner>_<model>.json
  with SHA-256 staleness verification on tests_v034.yaml
- Cleans any stray benchmarks/promptfoo/__pycache__ directory
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True

PF_DIR = Path(__file__).resolve().parent
BENCH_DIR = PF_DIR.parent
ROOT_DIR = BENCH_DIR.parent
BASELINES_DIR = BENCH_DIR / "baselines"
RESULTS_DIR = BENCH_DIR / "results"


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.replace("\r\n", "\n").encode("utf-8")).hexdigest()[:16]


def _pct_delta(new_val: float, base_val: float) -> str:
    if base_val <= 0:
        return "n/a"
    d = (new_val - base_val) / base_val * 100.0
    sign = "+" if d > 0 else ""
    return f"{sign}{d:.1f}%"


def summarize_promptfoo_json(pf_json_path: Path) -> dict[str, object]:
    data = json.loads(pf_json_path.read_text(encoding="utf-8"))
    rows = data.get("results", {}).get("results", [])
    arms: dict[str, dict[str, object]] = {}
    fails: list[tuple[str, str, str]] = []
    for r in rows:
        arm = str((r.get("prompt") or {}).get("label") or "?")
        check = str((r.get("vars") or {}).get("check") or "?")
        a = arms.setdefault(
            arm,
            {"pass": 0, "total": 0, "chars": 0, "comp_tok": 0, "think_tok": 0, "prompt_tok": 0, "cached_tok": 0, "lat_ms": 0},
        )
        a["total"] = int(a["total"]) + 1
        if r.get("success"):
            a["pass"] = int(a["pass"]) + 1
        else:
            reason = str((r.get("gradingResult") or {}).get("reason") or "")[:180]
            fails.append((arm, check, reason))
        resp = r.get("response") or {}
        out = str(resp.get("output") or "")
        tu = resp.get("tokenUsage") or {}
        meta = resp.get("metadata") or {}
        a["chars"] = int(a["chars"]) + len(out)
        a["comp_tok"] = int(a["comp_tok"]) + int(tu.get("completion") or 0)
        a["prompt_tok"] = int(a["prompt_tok"]) + int(tu.get("prompt") or 0)
        a["cached_tok"] = int(a["cached_tok"]) + int(tu.get("cached") or 0)
        a["think_tok"] = int(a["think_tok"]) + int(meta.get("thinking_tokens") or 0)
        a["lat_ms"] = int(a["lat_ms"]) + int(r.get("latencyMs") or 0)
    for a in arms.values():
        tot_in = int(a["prompt_tok"]) + int(a["cached_tok"])
        a["cache_hit_pct"] = round(int(a["cached_tok"]) / tot_in * 100.0, 1) if tot_in else 0.0
        a["lat_s"] = round(int(a["lat_ms"]) / 1000.0, 1)
    return {"arms": arms, "fails": fails, "total_cases": len(rows)}


def render_comparison(summary: dict[str, object], baseline_path: Path | None) -> str:
    arms: dict[str, dict[str, object]] = summary["arms"]  # type: ignore[assignment]
    fails: list[tuple[str, str, str]] = summary["fails"]  # type: ignore[assignment]
    base_totals: dict[str, object] | None = None
    base_status = "NONE"

    if "baseline (no skill)" in arms:
        base_totals = arms["baseline (no skill)"]
        base_status = "LIVE"
    elif baseline_path and baseline_path.is_file():
        bdata = json.loads(baseline_path.read_text(encoding="utf-8"))
        base_totals = bdata.get("totals")
        tests_file = PF_DIR / str(bdata.get("tests_file") or "tests_v034.yaml")
        cur_hash = _sha256_text(tests_file.read_text(encoding="utf-8")) if tests_file.is_file() else ""
        stale = bool(cur_hash and bdata.get("tests_sha256") and cur_hash != bdata["tests_sha256"])
        base_status = f"FROZEN({bdata.get('source_version', '?')}, {'STALE_TESTS' if stale else 'FRESH'})"

    lines = [
        f"=== PROMPTFOO SUMMARY (baseline={base_status}) ===",
        "| Arm | Pass | Chars (Δ) | Comp Tok (Δ) | Think Tok (Δ) | Latency (Δ) | Cache% |",
        "| :--- | :---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    if base_totals and base_status.startswith("FROZEN"):
        lines.append(
            f"| `baseline [FROZEN]` | {base_totals['pass']}/{base_totals['total']} | "
            f"{int(base_totals['chars']):,} | {int(base_totals['comp_tok']):,} | "
            f"{int(base_totals['think_tok']):,} | {base_totals['lat_s']}s | {base_totals.get('cache_hit_pct', 0.0)}% |"
        )
    for arm, a in arms.items():
        if base_totals and arm != "baseline (no skill)":
            dc = _pct_delta(float(a["chars"]), float(base_totals["chars"]))
            dt = _pct_delta(float(a["comp_tok"]), float(base_totals["comp_tok"]))
            dth = _pct_delta(float(a["think_tok"]), float(base_totals["think_tok"]))
            dl = _pct_delta(float(a["lat_s"]), float(base_totals["lat_s"]))
            lines.append(
                f"| `{arm}` | {a['pass']}/{a['total']} | {int(a['chars']):,} ({dc}) | "
                f"{int(a['comp_tok']):,} ({dt}) | {int(a['think_tok']):,} ({dth}) | "
                f"{a['lat_s']}s ({dl}) | {a['cache_hit_pct']}% |"
            )
        else:
            lines.append(
                f"| `{arm}` | {a['pass']}/{a['total']} | {int(a['chars']):,} | "
                f"{int(a['comp_tok']):,} | {int(a['think_tok']):,} | {a['lat_s']}s | {a['cache_hit_pct']}% |"
            )
    if fails:
        lines.append("\nFailures:")
        for arm, check, reason in fails:
            lines.append(f"  - {arm} :: {check} -> {reason}")
    return "\n".join(lines)


def _set_plugin(enable: bool) -> None:
    if shutil.which("agy") is None:
        return
    subprocess.run(
        ["agy", "plugin", "enable" if enable else "disable", "task-force"],
        capture_output=True,
        text=True,
        timeout=30,
    )


def _selftest() -> int:
    base_file = BASELINES_DIR / "promptfoo_agy_gemini-4-neon-high.json"
    assert base_file.is_file(), f"Missing frozen promptfoo baseline: {base_file}"
    assert (PF_DIR / "promptfooconfig.tuning.yaml").is_file(), "Missing promptfooconfig.tuning.yaml"
    with tempfile.TemporaryDirectory(prefix="pf_wrap_test_") as tmp:
        fake = Path(tmp) / "fake_pf.json"
        fake.write_text(
            json.dumps(
                {
                    "results": {
                        "results": [
                            {
                                "prompt": {"label": "spec-ops (strict radio)"},
                                "vars": {"check": "code_minimal"},
                                "success": True,
                                "latencyMs": 12000,
                                "response": {
                                    "output": "BLUF: SHACK",
                                    "tokenUsage": {"prompt": 1000, "completion": 500, "cached": 4000},
                                    "metadata": {"thinking_tokens": 300},
                                },
                            }
                        ]
                    }
                }
            ),
            encoding="utf-8",
        )
        summary = summarize_promptfoo_json(fake)
        report = render_comparison(summary, base_file)
        assert "FROZEN(" in report and "FRESH)" in report and "spec-ops (strict radio)" in report
    print("run_promptfoo selftest: PASS (frozen baseline load + SHA-256 freshness + delta table ok)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Promptfoo with frozen-baseline comparison & clean env isolation")
    parser.add_argument("--selftest", action="store_true", help="Offline verification (0 LLM calls)")
    parser.add_argument("--mode", choices=("tuning", "full"), default="tuning", help="tuning=spec-ops arms only (default); full=incl. baseline")
    parser.add_argument("--concurrency", "-j", type=int, default=4, help="Promptfoo concurrency (default: 4)")
    parser.add_argument("--out", default=None, help="Output JSON path (default: benchmarks/results/promptfoo_<mode>.json)")
    parser.add_argument("--baseline-ref", default="auto", help="Frozen baseline JSON path or 'auto'")
    parser.add_argument("--compare-only", default=None, help="Compare an existing Promptfoo JSON against frozen baseline (0 LLM calls)")
    args = parser.parse_args(argv)

    if args.selftest:
        return _selftest()

    base_path = (
        BASELINES_DIR / "promptfoo_agy_gemini-4-neon-high.json"
        if args.baseline_ref == "auto"
        else Path(args.baseline_ref)
    )

    if args.compare_only:
        summary = summarize_promptfoo_json(Path(args.compare_only))
        print(render_comparison(summary, base_path))
        return 0

    cfg = PF_DIR / ("promptfooconfig.tuning.yaml" if args.mode == "tuning" else "promptfooconfig.yaml")
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = Path(args.out) if args.out else RESULTS_DIR / f"promptfoo_{args.mode}.json"

    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["AGY_FAST_SWARM_RULES"] = "0"
    env["AGY_FAST_AUTO_UPDATE"] = "off"

    npx_cmd = "npx.cmd" if os.name == "nt" else "npx"
    cmd = [npx_cmd, "--yes", "promptfoo", "eval", "-c", str(cfg), "--no-cache", "-j", str(args.concurrency), "-o", str(out_path)]

    rc = 1
    try:
        _set_plugin(False)
        proc = subprocess.run(cmd, cwd=str(ROOT_DIR), env=env)
        rc = proc.returncode
    finally:
        _set_plugin(True)
        shutil.rmtree(PF_DIR / "__pycache__", ignore_errors=True)

    if out_path.is_file():
        summary = summarize_promptfoo_json(out_path)
        print("\n" + render_comparison(summary, base_path))
        sum_out = out_path.with_name(out_path.stem + "_summary.json")
        sum_out.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return 0 if (rc in (0, 100) and out_path.is_file()) else rc


if __name__ == "__main__":
    raise SystemExit(main())
