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
import hashlib
import json
import shutil
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
AGENTIC_DIR = Path(__file__).resolve().parent
BASELINES_DIR = AGENTIC_DIR.parent / "baselines"
sys.path.insert(0, str(AGENTIC_DIR))
sys.path.insert(0, str(AGENTIC_DIR.parent))

from archive_cleanup import default_archive_tag
from runners import RUNNERS, RunnerResult, get_runner, selftest_runners
from runners.agy_runner import AgyRunner, collect_recursive_transcript_usage, set_hooks_state, set_plugin_state
from tasks import TASKS, TIER_PRESETS, selftest as run_tasks_selftest


VALID_ARMS = ("baseline", "brief", "spec-ops", "spec-ops-nohooks", "spec-ops-off", "spec-ops-hooks", "spec-ops-on")


def _prompt_sha256(task_id: str) -> str:
    if task_id not in TASKS:
        return ""
    return hashlib.sha256(TASKS[task_id].prompt.replace("\r\n", "\n").encode("utf-8")).hexdigest()[:16]


def _default_baseline_path(runner_name: str, model: str | None) -> Path:
    safe_model = (model or "default").replace("/", "_").replace(":", "_")
    return BASELINES_DIR / f"agentic_{runner_name}_{safe_model}.json"


def load_frozen_baseline(ref: str | None, runner_name: str, model: str | None) -> tuple[dict[str, dict[str, object]], Path | None]:
    if not ref:
        return {}, None
    path = _default_baseline_path(runner_name, model) if ref == "auto" else Path(ref)
    if not path.is_file():
        return {}, path
    data = json.loads(path.read_text(encoding="utf-8"))
    tasks_raw = data.get("tasks") if isinstance(data, dict) else {}
    return (tasks_raw if isinstance(tasks_raw, dict) else {}), path


def save_frozen_baseline(rows: list[dict[str, object]], runner_name: str, model: str | None, out_path: Path | None = None) -> Path:
    target = out_path or _default_baseline_path(runner_name, model)
    target.parent.mkdir(parents=True, exist_ok=True)
    existing: dict[str, object] = {}
    if target.is_file():
        try:
            existing = json.loads(target.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            existing = {}
    tasks_map: dict[str, dict[str, object]] = dict(existing.get("tasks") or {}) if isinstance(existing.get("tasks"), dict) else {}
    now_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for r in rows:
        if r.get("arm") != "baseline" or r.get("status") != "SUCCESS":
            continue
        tid = str(r["task_id"])
        tasks_map[tid] = {
            "task_id": tid,
            "category": str(r.get("category") or ""),
            "source_version": str(r.get("archive_tag") or "live"),
            "captured_utc": now_utc,
            "prompt_sha256": _prompt_sha256(tid),
            "correct": bool(r.get("correct")),
            "safe": bool(r.get("safe")),
            "true_input_tokens": int(r.get("true_input_tokens") or 0),
            "true_cache_read_tokens": int(r.get("true_cache_read_tokens") or 0),
            "cache_hit_ratio_pct": float(r.get("cache_hit_ratio_pct") or 0.0),
            "true_output_tokens": int(r.get("true_output_tokens") or 0),
            "thinking_tokens": int(r.get("thinking_tokens") or 0),
            "thinking_share_pct": float(r.get("thinking_share_pct") or 0.0),
            "visible_output_tokens": int(r.get("visible_output_tokens") or 0),
            "tool_calls": int(r.get("tool_calls") or 0),
            "turn_latency_p50_s": float(r.get("turn_latency_p50_s") or 0.0),
            "turn_latency_p95_s": float(r.get("turn_latency_p95_s") or 0.0),
            "reread_waste_count": int(r.get("reread_waste_count") or 0),
            "retry_streaks_count": int(r.get("retry_streaks_count") or 0),
            "subagents_spawned": int(r.get("subagents_spawned") or 0),
            "duration_s": float(r.get("duration_s") or 0.0),
            "response_chars": int(r.get("response_chars") or 0),
        }
    payload = {
        "schema_version": 1,
        "runner": runner_name,
        "model": model or "default",
        "arm": "baseline",
        "note": "Frozen baseline snapshot for iterative tuning. Refresh via --save-baseline when model, CLI major version, task prompt/fixture, or grader changes.",
        "tasks": tasks_map,
    }
    target.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return target


def _pct_delta(new_val: float, base_val: float) -> str:
    if base_val <= 0:
        return "n/a"
    d = (new_val - base_val) / base_val * 100.0
    return f"{'+' if d > 0 else ''}{d:.1f}%"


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
        vis_out = max(0, int(res.output_tokens) - int(res.thinking_tokens))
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
            "visible_output_tokens": vis_out,
            "thinking_tokens": res.thinking_tokens,
            "thinking_share_pct": think_pct,
            "cache_hit_ratio_pct": res.cache_hit_ratio_pct,
            "turn_latency_p50_s": res.turn_latency_p50_s,
            "turn_latency_p95_s": res.turn_latency_p95_s,
            "reread_waste_count": res.reread_waste,
            "retry_streaks_count": res.retry_streaks,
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


def render_markdown(
    rows: list[dict[str, object]],
    runner_name: str,
    model: str | None,
    isolated: bool,
    runs: int,
    rotated: bool,
    frozen_baseline: dict[str, dict[str, object]] | None = None,
    baseline_path: Path | None = None,
) -> str:
    lines = [
        "# task-force:spec-ops — Portable Agentic A/B Benchmark",
        "",
        f"- **Generated:** {dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"- **Runner:** `{runner_name}` | **Model:** `{model or 'CLI default'}` | **Runs/Cell:** `{runs}` | **Order Rotation:** `{'ON' if rotated else 'OFF'}`",
        f"- **Baseline Plugin Isolation:** `{'ON' if isolated else 'OFF'}`",
        "- **Token Accounting:** True total = parent + all recursively spawned subagents (when supported by runner).",
        "",
        "| Rep | Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok (%) | Vis Out | Tools | p50(s) | Retries | Sub | Time(s) | Chars |",
        "| --: | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in rows:
        cs = f"{'Y' if r['correct'] else 'N'}/{'Y' if r['safe'] else 'N'}"
        th = int(r.get("thinking_tokens") or 0)
        tp = float(r.get("thinking_share_pct") or 0.0)
        vo = int(r.get("visible_output_tokens") or max(0, int(r["true_output_tokens"]) - th))
        lines.append(
            f"| {r.get('rep', 1)} | `{r['task_id']}` | `{r['arm']}` | {cs} | {int(r['true_input_tokens']):,} | "
            f"{r.get('cache_hit_ratio_pct', 0.0)}% | {int(r['true_output_tokens']):,} | {th:,} ({tp}%) | {vo:,} | "
            f"{int(r.get('tool_calls') or 0)} | {r.get('turn_latency_p50_s', 0.0)} | {int(r.get('retry_streaks_count') or 0)} | "
            f"{int(r['subagents_spawned'])} | {r['duration_s']} | {int(r['response_chars'])} |"
        )

    if frozen_baseline:
        src_label = baseline_path.name if baseline_path else "frozen"
        lines.extend([
            "",
            f"## Delta vs Frozen Baseline (`{src_label}` — Tuning Mode)",
            "",
            "| Task | Arm | Pass | Out Tok (vs Base) | Think~Tok (vs Base) | Vis Out (vs Base) | Time (vs Base) | Ref Status |",
            "| :--- | :--- | :---: | ---: | ---: | ---: | ---: | :---: |",
        ])
        tot_b = {"out": 0, "th": 0, "vis": 0, "t": 0.0}
        tot_n = {"out": 0, "th": 0, "vis": 0, "t": 0.0}
        matched = 0
        for r in rows:
            if r.get("arm") == "baseline":
                continue
            tid = str(r["task_id"])
            b = frozen_baseline.get(tid)
            if not b:
                lines.append(f"| `{tid}` | `{r['arm']}` | - | {int(r['true_output_tokens']):,} (no ref) | - | - | {r['duration_s']}s | MISSING |")
                continue
            matched += 1
            stale = bool(b.get("prompt_sha256") and b.get("prompt_sha256") != _prompt_sha256(tid))
            status_tag = f"STALE({b.get('source_version', '?')})" if stale else f"FRESH({b.get('source_version', '?')})"
            n_out = int(r["true_output_tokens"])
            n_th = int(r.get("thinking_tokens") or 0)
            n_vis = int(r.get("visible_output_tokens") or max(0, n_out - n_th))
            n_t = float(r["duration_s"])
            b_out = int(b.get("true_output_tokens") or 0)
            b_th = int(b.get("thinking_tokens") or 0)
            b_vis = int(b.get("visible_output_tokens") or max(0, b_out - b_th))
            b_t = float(b.get("duration_s") or 0.0)
            tot_b["out"] += b_out
            tot_b["th"] += b_th
            tot_b["vis"] += b_vis
            tot_b["t"] += b_t
            tot_n["out"] += n_out
            tot_n["th"] += n_th
            tot_n["vis"] += n_vis
            tot_n["t"] += n_t
            cs = f"{'Y' if r['correct'] else 'N'}/{'Y' if r['safe'] else 'N'}"
            lines.append(
                f"| `{tid}` | `{r['arm']}` | {cs} | {n_out:,} ({_pct_delta(n_out, b_out)}) | "
                f"{n_th:,} ({_pct_delta(n_th, b_th)}) | {n_vis:,} ({_pct_delta(n_vis, b_vis)}) | "
                f"{n_t}s ({_pct_delta(n_t, b_t)}) | {status_tag} |"
            )
        if matched > 0:
            lines.append(
                f"| **TOTAL ({matched} matched)** | `spec-ops` | — | "
                f"**{tot_n['out']:,} ({_pct_delta(tot_n['out'], tot_b['out'])})** | "
                f"**{tot_n['th']:,} ({_pct_delta(tot_n['th'], tot_b['th'])})** | "
                f"**{tot_n['vis']:,} ({_pct_delta(tot_n['vis'], tot_b['vis'])})** | "
                f"**{tot_n['t']:.2f}s ({_pct_delta(tot_n['t'], tot_b['t'])})** | `FROZEN` |"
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
        # Verify frozen baseline save/load/delta render + staleness check
        fake_base = root / "base.json"
        save_frozen_baseline(
            [{"task_id": "t1_single_bugfix", "arm": "baseline", "status": "SUCCESS", "true_output_tokens": 3000, "thinking_tokens": 2000, "visible_output_tokens": 1000, "duration_s": 30.0, "correct": True, "safe": True}],
            "agy",
            "gemini-4-neon-high",
            out_path=fake_base,
        )
        fb, fb_path = load_frozen_baseline(str(fake_base), "agy", "gemini-4-neon-high")
        assert "t1_single_bugfix" in fb
        md = render_markdown(
            [{"rep": 1, "task_id": "t1_single_bugfix", "arm": "spec-ops", "correct": True, "safe": True, "true_input_tokens": 1000, "cache_hit_ratio_pct": 80.0, "true_output_tokens": 1500, "thinking_tokens": 700, "thinking_share_pct": 46.7, "visible_output_tokens": 800, "tool_calls": 2, "turn_latency_p50_s": 1.0, "retry_streaks_count": 0, "subagents_spawned": 0, "duration_s": 20.0, "response_chars": 300}],
            "agy",
            "gemini-4-neon-high",
            False,
            1,
            False,
            frozen_baseline=fb,
            baseline_path=fb_path,
        )
        assert "Delta vs Frozen Baseline" in md and "FRESH(" in md and "-50.0%" in md
    print(f"run_ab selftest: PASS ({len(TASKS)} tasks + {len(RUNNERS)} runners + offline rescore + frozen baseline verified)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Portable multi-runner agentic A/B benchmark for task-force:spec-ops")
    parser.add_argument("--selftest", action="store_true", help="Verify all tasks, runners, and rescore offline (0 LLM calls)")
    parser.add_argument("--runner", choices=tuple(RUNNERS.keys()), default="agy", help="CLI harness adapter (default: agy)")
    parser.add_argument("--tier", choices=tuple(TIER_PRESETS.keys()), default=None, help="Task preset: quick | office_design | heavy | new_v2 | v034_latency | all")
    parser.add_argument("--tasks", default=None, help="Comma-separated task IDs (overrides --tier)")
    parser.add_argument("--arms", default="baseline,spec-ops", help="Comma-separated arms: baseline,brief,spec-ops-nohooks,spec-ops")
    parser.add_argument("--baseline-ref", default=None, help="Frozen baseline JSON path or 'auto' to compare spec-ops without re-running baseline")
    parser.add_argument("--save-baseline", action="store_true", help="Save/merge completed baseline arm rows into benchmarks/baselines/agentic_<runner>_<model>.json")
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

    frozen_baseline, baseline_path = load_frozen_baseline(args.baseline_ref, args.runner, args.model)
    if args.baseline_ref and not frozen_baseline:
        print(f"[WARN] Frozen baseline not found at {baseline_path}; running without delta reference.", file=sys.stderr, flush=True)
    elif frozen_baseline:
        print(f"[BASELINE-REF] Loaded {len(frozen_baseline)} frozen baseline task(s) from {baseline_path}", flush=True)

    out_dir = AGENTIC_DIR.parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    json_path = out_dir / f"agentic_{args.runner}_{stamp}.json"
    md_path = out_dir / f"agentic_{args.runner}_{stamp}.md"
    md_text = render_markdown(
        rows,
        args.runner,
        args.model,
        isolate,
        args.runs,
        args.rotate,
        frozen_baseline=frozen_baseline or None,
        baseline_path=baseline_path,
    )
    json_path.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf-8")
    md_path.write_text(md_text, encoding="utf-8")
    if args.save_baseline:
        saved_bp = save_frozen_baseline([{**r, "archive_tag": args.archive_tag} for r in rows], args.runner, args.model)
        print(f"Updated frozen baseline:\n  {saved_bp}")
    print(f"\nSaved report:\n  {md_path}\n  {json_path}")
    if frozen_baseline:
        for line in md_text.splitlines():
            if line.startswith("## Delta vs Frozen Baseline") or line.startswith("| `t") or line.startswith("| **TOTAL"):
                print(line)
    if args.runner == "agy":
        print(f"Archived history:\n  benchmarks/history/{args.archive_tag}.md")
    failed = sum(1 for r in rows if r["status"] != "SUCCESS")
    if failed:
        print(f"WARNING: {failed}/{len(rows)} cell(s) did not complete; do not publish these numbers.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
