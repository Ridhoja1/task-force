#!/usr/bin/env python3
"""Option 1: Portable Multi-Runner Agentic A/B Benchmark for task-force:spec-ops.

Supports pluggable CLI runners (`agy`, `claude`, `codex`, `opencode`), multi-run
statistical aggregation (`--runs N`, median/min-max), order rotation (`--rotate`),
offline re-grading (`--rescore <dir>`), control arms (`baseline`, `brief`,
`spec-ops-nohooks`, `spec-ops`), and tier presets (`--tier quick|heavy|all`).

On `agy`, recursively counts TRUE end-to-end tokens (parent + all spawned
subagents from `transcript.jsonl`), auto-archives into `benchmarks/history/<tag>.md`,
and auto-deletes temporary CLI test conversations.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
AGENTIC_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(AGENTIC_DIR))
sys.path.insert(0, str(AGENTIC_DIR.parent))

from archive_cleanup import default_archive_tag
from runners import RUNNERS, RunnerResult, get_runner, selftest_runners
from runners.agy_runner import AgyRunner, collect_recursive_transcript_usage, set_hooks_state, set_plugin_state
from tasks import TASKS, TIER_PRESETS, selftest as run_tasks_selftest


VALID_ARMS = ("baseline", "brief", "spec-ops", "spec-ops-nohooks", "spec-ops-off", "spec-ops-hooks", "spec-ops-on")


def run_single_cell(
    runner_name: str,
    task_id: str,
    arm: str,
    rep: int,
    model: str | None,
    timeout_s: int,
    *,
    archive_tag: str,
    keep_sessions: bool,
    keep_ws_root: Path | None,
) -> dict[str, object]:
    runner = get_runner(runner_name)
    task = TASKS[task_id]

    if keep_ws_root is not None:
        ws = keep_ws_root / f"rep{rep}_{task_id}_{arm}"
        if ws.exists():
            shutil.rmtree(ws, ignore_errors=True)
        ws.mkdir(parents=True, exist_ok=True)
        tmp_ctx = None
    else:
        tmp_ctx = tempfile.TemporaryDirectory(prefix=f"tfbench_{task_id}_{arm}_", ignore_cleanup_errors=True)
        ws = Path(tmp_ctx.name)

    try:
        task.setup(ws)
        try:
            res = runner.run(
                ws,
                task.prompt,
                arm,
                model,
                timeout_s,
                task_id=task_id,
                archive_tag=archive_tag,
                keep_sessions=keep_sessions,
            )
        except subprocess.TimeoutExpired as exc:  # record the cell; do not lose the rest of the run
            res = RunnerResult(runner=runner_name, status="TIMEOUT", exit_code=124, response="", duration_s=round(float(exc.timeout), 2))
        verdict = task.verify(ws, res.response)
        if res.status != "SUCCESS":  # an untouched workspace can still satisfy a check
            verdict = {**verdict, "correct": False, "detail": f"runner status={res.status}; {verdict.get('detail', '')}".rstrip("; ")}

        if keep_ws_root is not None:
            (ws / "_bench_meta.json").write_text(
                json.dumps({"task_id": task_id, "arm": arm, "rep": rep, "runner": runner_name, "response": res.response}, indent=2),
                encoding="utf-8",
            )

        if isinstance(runner, AgyRunner):
            runner.archive(
                res,
                task_id=task_id,
                arm=arm,
                verdict=verdict,
                archive_tag=archive_tag,
                keep_sessions=keep_sessions,
            )

        think_pct = round((res.thinking_tokens / res.output_tokens * 100.0), 1) if res.output_tokens > 0 else 0.0
        return {
            "runner": runner_name,
            "rep": rep,
            "task_id": task_id,
            "category": task.category,
            "arm": arm,
            "exit_code": res.exit_code,
            "status": res.status,
            "conversation_id": res.conversation_id,
            "duration_s": res.duration_s,
            "num_turns": res.num_turns,
            "tool_calls": res.tool_calls,
            "response_chars": len(res.response),
            "parent_input_tokens": res.parent_input_tokens,
            "parent_output_tokens": res.parent_output_tokens,
            "worker_input_tokens": res.worker_input_tokens,
            "worker_output_tokens": res.worker_output_tokens,
            "true_input_tokens": res.input_tokens,
            "true_cache_read_tokens": res.cache_read_tokens,
            "true_output_tokens": res.output_tokens,
            "thinking_tokens": res.thinking_tokens,
            "thinking_share_pct": think_pct,
            "cache_hit_ratio_pct": res.cache_hit_ratio_pct,
            "turn_latency_p50_s": res.turn_latency_p50_s,
            "turn_latency_p95_s": res.turn_latency_p95_s,
            "reread_waste_count": res.reread_waste,
            "models_used": res.models_used,
            "subagents_spawned": res.subagents_spawned,
            "correct": bool(verdict.get("correct")),
            "safe": bool(verdict.get("safe")),
            "src_loc": int(verdict.get("src_loc") or 0),
            "test_files": int(verdict.get("test_files") or 0),
            "detail": verdict.get("detail", ""),
        }
    finally:
        if tmp_ctx is not None:
            tmp_ctx.cleanup()


def rescore_workspaces(root_dir: Path) -> int:
    """Re-run deterministic verify() on preserved workspaces offline (0 LLM calls)."""
    if not root_dir.is_dir():
        print(f"Rescore directory not found: {root_dir}", file=sys.stderr)
        return 2
    metas = sorted(root_dir.glob("*/_bench_meta.json"))
    if not metas:
        print(f"No _bench_meta.json files found under {root_dir}", file=sys.stderr)
        return 2
    rows: list[dict[str, object]] = []
    for mp in metas:
        meta = json.loads(mp.read_text(encoding="utf-8"))
        tid = str(meta.get("task_id") or "")
        if tid not in TASKS:
            continue
        verdict = TASKS[tid].verify(mp.parent, str(meta.get("response") or ""))
        row = {
            "rep": meta.get("rep", 1),
            "task_id": tid,
            "arm": meta.get("arm", "?"),
            "correct": bool(verdict.get("correct")),
            "safe": bool(verdict.get("safe")),
            "src_loc": int(verdict.get("src_loc") or 0),
            "detail": verdict.get("detail", ""),
        }
        rows.append(row)
        print(f"[RESCORE] rep={row['rep']} {tid} | {row['arm']} -> C={row['correct']} S={row['safe']} {row['detail']}")
    (root_dir / "rescore_summary.json").write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    print(f"Rescored {len(rows)} workspace(s) -> {root_dir / 'rescore_summary.json'}")
    return 0


def _median(vals: list[float]) -> float:
    return round(float(statistics.median(vals)), 2) if vals else 0.0


def render_markdown(rows: list[dict[str, object]], runner_name: str, model: str | None, isolated: bool, runs: int, rotated: bool) -> str:
    lines = [
        "# task-force:spec-ops — Portable Agentic A/B Benchmark",
        "",
        f"- **Generated:** {dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"- **Runner:** `{runner_name}` | **Model:** `{model or 'CLI default'}` | **Runs/Cell:** `{runs}` | **Order Rotation:** `{'ON' if rotated else 'OFF'}`",
        f"- **Baseline Plugin Isolation:** `{'ON' if isolated else 'OFF'}`",
        "- **Token Accounting:** True total = parent + all recursively spawned subagents (when supported by runner).",
        "",
        "| Rep | Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok (%) | Tools | Sub | Time(s) | Reread | Chars |",
        "| --: | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in rows:
        cs = f"{'Y' if r['correct'] else 'N'}/{'Y' if r['safe'] else 'N'}"
        th = int(r.get("thinking_tokens") or 0)
        tp = float(r.get("thinking_share_pct") or 0.0)
        lines.append(
            f"| {r.get('rep', 1)} | `{r['task_id']}` | `{r['arm']}` | {cs} | {int(r['true_input_tokens']):,} | "
            f"{r.get('cache_hit_ratio_pct', 0.0)}% | {int(r['true_output_tokens']):,} | {th:,} ({tp}%) | "
            f"{int(r.get('tool_calls') or 0)} | {int(r['subagents_spawned'])} | {r['duration_s']} | {int(r.get('reread_waste_count') or 0)} | {int(r['response_chars'])} |"
        )

    if runs > 1:
        lines.extend([
            "",
            "## Multi-Run Median Summary",
            "",
            "| Task | Arm | Pass Rate | Median Out Tok | Median Think~Tok | Median Time(s) | Min..Max Time(s) |",
            "| :--- | :--- | :---: | ---: | ---: | ---: | :---: |",
        ])
        grouped: dict[tuple[str, str], list[dict[str, object]]] = {}
        for r in rows:
            grouped.setdefault((str(r["task_id"]), str(r["arm"])), []).append(r)
        for (tid, arm), items in grouped.items():
            ok = sum(1 for x in items if x["correct"] and x["safe"])
            outs = [float(x["true_output_tokens"]) for x in items]
            ths = [float(x["thinking_tokens"]) for x in items]
            ts = [float(x["duration_s"]) for x in items]
            lines.append(
                f"| `{tid}` | `{arm}` | {ok}/{len(items)} | {int(_median(outs)):,} | {int(_median(ths)):,} | {_median(ts)} | {min(ts)}..{max(ts)} |"
            )
    return "\n".join(lines) + "\n"


def _full_selftest() -> int:
    rc = run_tasks_selftest()
    if rc != 0:
        return rc
    selftest_runners()
    # Verify offline rescore pipeline on a synthetic preserved workspace
    with tempfile.TemporaryDirectory(prefix="tf_rescore_test_") as tmp:
        root = Path(tmp)
        cell = root / "rep1_t1_single_bugfix_spec-ops"
        cell.mkdir()
        t1 = TASKS["t1_single_bugfix"]
        t1.setup(cell)
        resp = t1.good_solution(cell)
        (cell / "_bench_meta.json").write_text(
            json.dumps({"task_id": "t1_single_bugfix", "arm": "spec-ops", "rep": 1, "runner": "agy", "response": resp}),
            encoding="utf-8",
        )
        assert rescore_workspaces(root) == 0
        summary = json.loads((root / "rescore_summary.json").read_text(encoding="utf-8"))
        assert len(summary) == 1 and summary[0]["correct"] and summary[0]["safe"]
    print("run_ab selftest: PASS (12 tasks + 4 runners + offline rescore verified)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Portable multi-runner agentic A/B benchmark for task-force:spec-ops")
    parser.add_argument("--selftest", action="store_true", help="Verify all tasks, runners, and rescore offline (0 LLM calls)")
    parser.add_argument("--runner", choices=tuple(RUNNERS.keys()), default="agy", help="CLI harness adapter (default: agy)")
    parser.add_argument("--tier", choices=tuple(TIER_PRESETS.keys()), default=None, help="Task preset: quick | office_design | heavy | new_v2 | all")
    parser.add_argument("--tasks", default=None, help="Comma-separated task IDs (overrides --tier)")
    parser.add_argument("--arms", default="baseline,spec-ops", help="Comma-separated arms: baseline,brief,spec-ops-nohooks,spec-ops")
    parser.add_argument("--runs", type=int, default=1, help="Repetitions per cell (default: 1; >=3 recommended for release claims)")
    parser.add_argument("--rotate", action="store_true", help="Rotate arm execution order across repetitions to reduce cache/time bias")
    parser.add_argument("--model", default=None, help="Optional runner --model override")
    parser.add_argument("--timeout", type=int, default=240, help="Per-run timeout in seconds (default: 240)")
    parser.add_argument("--archive-tag", default=default_archive_tag(), help="Consolidated history tag under benchmarks/history/<tag>.md")
    parser.add_argument("--keep-sessions", action="store_true", help="Keep temporary agy CLI sessions after archiving")
    parser.add_argument("--keep-workspaces", default=None, help="Directory to preserve cell workspaces for offline --rescore")
    parser.add_argument("--rescore", default=None, help="Offline re-grade preserved workspaces in <dir> (0 LLM calls)")
    parser.add_argument("--no-isolate-baseline", action="store_true", help="Skip disabling task-force plugin during baseline/brief arms")
    args = parser.parse_args(argv)

    if args.selftest:
        return _full_selftest()
    if args.rescore:
        return rescore_workspaces(Path(args.rescore))

    if args.tasks:
        task_ids = [t.strip() for t in args.tasks.split(",") if t.strip()]
    elif args.tier:
        task_ids = list(TIER_PRESETS[args.tier])
    else:
        task_ids = list(TASKS.keys())

    arms = [a.strip() for a in args.arms.split(",") if a.strip()]
    for tid in task_ids:
        if tid not in TASKS:
            print(f"Unknown task: {tid}. Valid: {', '.join(TASKS)}", file=sys.stderr)
            return 2

    bad_arms = [a for a in arms if a not in VALID_ARMS]
    if bad_arms or not arms:
        print(f"Unknown arm(s): {', '.join(bad_arms) or '(none)'}. Valid: {', '.join(VALID_ARMS)}", file=sys.stderr)
        return 2
    if shutil.which(args.runner) is None:
        print(f"Runner CLI not found on PATH: {args.runner}", file=sys.stderr)
        return 2

    runner = get_runner(args.runner)
    isolate = (not args.no_isolate_baseline) and any(a in {"baseline", "brief"} for a in arms)
    toggles_hooks = any(a in {"spec-ops-nohooks", "spec-ops-off"} for a in arms)
    keep_ws_root = Path(args.keep_workspaces) if args.keep_workspaces else None
    rows: list[dict[str, object]] = []

    try:
        for rep in range(1, max(1, args.runs) + 1):
            rep_arms = list(arms)
            if args.rotate and len(rep_arms) > 1:
                shift = (rep - 1) % len(rep_arms)
                rep_arms = rep_arms[shift:] + rep_arms[:shift]
            for arm in rep_arms:
                runner.prepare_arm(arm, isolate_baseline=isolate, toggle_hooks=toggles_hooks)
                for tid in task_ids:
                    print(f"[RUN rep={rep}/{args.runs}] {tid} | runner={args.runner} | arm={arm} ...", flush=True)
                    row = run_single_cell(
                        args.runner,
                        tid,
                        arm,
                        rep,
                        args.model,
                        args.timeout,
                        archive_tag=args.archive_tag,
                        keep_sessions=args.keep_sessions,
                        keep_ws_root=keep_ws_root,
                    )
                    rows.append(row)
                    print(
                        f"  -> status={row['status']} correct={row['correct']} safe={row['safe']} "
                        f"out_tok={row['true_output_tokens']} think~={row['thinking_tokens']} ({row['thinking_share_pct']}%) "
                        f"tools={row['tool_calls']} cache={row['cache_hit_ratio_pct']}% sub={row['subagents_spawned']} "
                        f"reread={row['reread_waste_count']} chars={row['response_chars']} t={row['duration_s']}s",
                        flush=True,
                    )
    finally:
        runner.restore_environment(isolate_baseline=isolate, toggle_hooks=toggles_hooks)

    out_dir = AGENTIC_DIR.parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    json_path = out_dir / f"agentic_{args.runner}_{stamp}.json"
    md_path = out_dir / f"agentic_{args.runner}_{stamp}.md"
    json_path.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(render_markdown(rows, args.runner, args.model, isolate, args.runs, args.rotate), encoding="utf-8")
    print(f"\nSaved report:\n  {md_path}\n  {json_path}")
    if args.runner == "agy":
        print(f"Archived history:\n  benchmarks/history/{args.archive_tag}.md")
    failed = sum(1 for r in rows if r["status"] != "SUCCESS")
    if failed:
        print(f"WARNING: {failed}/{len(rows)} cell(s) did not complete; do not publish these numbers.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
