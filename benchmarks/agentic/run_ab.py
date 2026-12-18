#!/usr/bin/env python3
"""Option 1: Native Antigravity CLI Agentic A/B Benchmark for task-force:spec-ops.

Runs identical tasks in fresh temp workspaces via `agy --output-format json`:
  - Arm A (`baseline`): `--disable-slash-commands` AND `task-force` plugin
    temporarily disabled (restored in `finally:`) so global standing rules
    do NOT contaminate the baseline arm.
  - Arm B (`spec-ops`): `task-force` enabled + invokes `/task-force:spec-ops`.

Measures TRUE end-to-end tokens (parent + all recursively spawned subagents from
local Antigravity transcript.jsonl logs), wall-clock latency, turns, response
length, and deterministic hidden correctness + safety checks.

By default, every completed test session (plus spawned subagents) is
auto-archived into 1 consolidated Markdown file (`benchmarks/history/<tag>.md`)
and auto-deleted from `agy` CLI history so CLI sessions stay clutter-free.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from archive_cleanup import archive_and_clean_session, default_archive_tag
from tasks import TASKS, selftest as run_tasks_selftest

UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)
BRAIN_DIR = Path.home() / ".gemini" / "antigravity-cli" / "brain"


def set_plugin_state(plugin_name: str, enable: bool) -> None:
    action = "enable" if enable else "disable"
    proc = subprocess.run(
        ["agy", "plugin", action, plugin_name],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=30,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"agy plugin {action} {plugin_name} failed: {proc.stderr.strip() or proc.stdout.strip()}")


def _parse_iso_ts(raw: object) -> float | None:
    if not isinstance(raw, str) or not raw:
        return None
    try:
        return dt.datetime.fromisoformat(raw.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return None


def _percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(round((pct / 100.0) * (len(ordered) - 1)))))
    return round(ordered[idx], 2)


def collect_recursive_transcript_usage(root_conv_id: str) -> dict[str, object]:
    """Sum tokens, thinking budget, turn latency, cache hit %, reread waste across parent + subagents."""
    visited: set[str] = set()
    queue = [root_conv_id]
    totals: dict[str, object] = {
        "input_tokens": 0,
        "cache_read_tokens": 0,
        "output_tokens": 0,
        "parent_input_tokens": 0,
        "parent_output_tokens": 0,
        "worker_input_tokens": 0,
        "worker_output_tokens": 0,
        "thinking_chars": 0,
        "est_thinking_tokens": 0,
        "reread_waste_count": 0,
        "conversations_counted": 0,
        "subagent_count": 0,
        "turn_latency_p50_s": 0.0,
        "turn_latency_p95_s": 0.0,
        "cache_hit_ratio_pct": 0.0,
        "models_used": [],
    }
    latencies: list[float] = []
    models: set[str] = set()

    while queue:
        cid = queue.pop(0)
        if not cid or cid in visited:
            continue
        visited.add(cid)
        log_path = BRAIN_DIR / cid / ".system_generated" / "logs" / "transcript.jsonl"
        if not log_path.is_file():
            continue
        is_root = cid == root_conv_id
        totals["conversations_counted"] = int(totals["conversations_counted"]) + 1
        if not is_root:
            totals["subagent_count"] = int(totals["subagent_count"]) + 1

        prev_ts: float | None = None
        seen_reads: set[tuple[str, str, str]] = set()
        for raw in log_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not raw.strip():
                continue
            try:
                ev = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ts = _parse_iso_ts(ev.get("created_at"))
            if ev.get("type") == "PLANNER_RESPONSE":
                in_t = int(ev.get("input_tokens") or 0)
                ca_t = int(ev.get("cache_read_tokens") or 0)
                out_t = int(ev.get("output_tokens") or 0)
                totals["input_tokens"] = int(totals["input_tokens"]) + in_t
                totals["cache_read_tokens"] = int(totals["cache_read_tokens"]) + ca_t
                totals["output_tokens"] = int(totals["output_tokens"]) + out_t
                if is_root:
                    totals["parent_input_tokens"] = int(totals["parent_input_tokens"]) + in_t
                    totals["parent_output_tokens"] = int(totals["parent_output_tokens"]) + out_t
                else:
                    totals["worker_input_tokens"] = int(totals["worker_input_tokens"]) + in_t
                    totals["worker_output_tokens"] = int(totals["worker_output_tokens"]) + out_t
                if ev.get("model"):
                    models.add(str(ev["model"]))
                thinking = ev.get("thinking")
                if isinstance(thinking, str) and thinking:
                    totals["thinking_chars"] = int(totals["thinking_chars"]) + len(thinking)
                if prev_ts is not None and ts is not None and ts >= prev_ts:
                    delta = ts - prev_ts
                    if delta <= 600.0:
                        latencies.append(delta)
                for tc in ev.get("tool_calls") or []:
                    if isinstance(tc, dict) and tc.get("name") == "read_file":
                        args = tc.get("args") or {}
                        if isinstance(args, dict):
                            key = (
                                str(args.get("Path") or ""),
                                str(args.get("StartLine") or ""),
                                str(args.get("EndLine") or ""),
                            )
                            if key[0]:
                                if key in seen_reads:
                                    totals["reread_waste_count"] = int(totals["reread_waste_count"]) + 1
                                else:
                                    seen_reads.add(key)
            if ts is not None:
                prev_ts = ts
            if "invoke_subagent" in raw or "conversationId" in raw:
                for found in UUID_RE.findall(raw):
                    if found not in visited and (BRAIN_DIR / found / ".system_generated" / "logs" / "transcript.jsonl").is_file():
                        queue.append(found)

    tot_in = int(totals["input_tokens"])
    tot_ca = int(totals["cache_read_tokens"])
    totals["est_thinking_tokens"] = int(totals["thinking_chars"]) // 4
    totals["cache_hit_ratio_pct"] = round((tot_ca / (tot_in + tot_ca) * 100.0), 1) if (tot_in + tot_ca) > 0 else 0.0
    totals["turn_latency_p50_s"] = _percentile(latencies, 50.0)
    totals["turn_latency_p95_s"] = _percentile(latencies, 95.0)
    totals["models_used"] = sorted(models)
    return totals


def run_single_arm(
    task_id: str,
    arm: str,
    model: str | None,
    timeout_s: int,
    *,
    archive_tag: str,
    keep_sessions: bool,
) -> dict[str, object]:
    task = TASKS[task_id]
    with tempfile.TemporaryDirectory(prefix=f"tfbench_{task_id}_{arm}_") as tmp:
        ws = Path(tmp)
        task.setup(ws)

        prompt = task.prompt if arm == "baseline" else f"/task-force:spec-ops {task.prompt}"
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
        proc = subprocess.run(
            cmd,
            cwd=str(ws),
            capture_output=True,
            text=True,
            timeout=timeout_s + 30,
            encoding="utf-8",
            errors="replace",
        )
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

        response = str(payload.get("response") or "")
        conv_id = str(payload.get("conversation_id") or "")
        parent_usage = payload.get("usage") if isinstance(payload.get("usage"), dict) else {}
        true_usage = collect_recursive_transcript_usage(conv_id) if conv_id else {}
        verdict = task.verify(ws, response)

        exact_thinking = int(parent_usage.get("thinking_tokens") or 0)
        est_thinking = int(true_usage.get("est_thinking_tokens") or 0)
        thinking_tok = exact_thinking if exact_thinking > 0 else est_thinking

        row: dict[str, object] = {
            "task_id": task_id,
            "category": task.category,
            "arm": arm,
            "exit_code": proc.returncode,
            "status": payload.get("status", "ERROR"),
            "conversation_id": conv_id,
            "duration_s": round(float(payload.get("duration_seconds") or wall_s), 2),
            "num_turns": int(payload.get("num_turns") or 0),
            "response_chars": len(response),
            "parent_input_tokens": int(true_usage.get("parent_input_tokens") or parent_usage.get("input_tokens") or 0),
            "parent_output_tokens": int(true_usage.get("parent_output_tokens") or parent_usage.get("output_tokens") or 0),
            "worker_input_tokens": int(true_usage.get("worker_input_tokens") or 0),
            "worker_output_tokens": int(true_usage.get("worker_output_tokens") or 0),
            "true_input_tokens": int(true_usage.get("input_tokens") or parent_usage.get("input_tokens") or 0),
            "true_cache_read_tokens": int(true_usage.get("cache_read_tokens") or parent_usage.get("cache_read_tokens") or 0),
            "true_output_tokens": int(true_usage.get("output_tokens") or parent_usage.get("output_tokens") or 0),
            "thinking_tokens": thinking_tok,
            "cache_hit_ratio_pct": float(true_usage.get("cache_hit_ratio_pct") or 0.0),
            "turn_latency_p50_s": float(true_usage.get("turn_latency_p50_s") or 0.0),
            "turn_latency_p95_s": float(true_usage.get("turn_latency_p95_s") or 0.0),
            "reread_waste_count": int(true_usage.get("reread_waste_count") or 0),
            "models_used": true_usage.get("models_used") or [],
            "subagents_spawned": int(true_usage.get("subagent_count") or 0),
            "correct": bool(verdict.get("correct")),
            "safe": bool(verdict.get("safe")),
            "src_loc": int(verdict.get("src_loc") or 0),
            "test_files": int(verdict.get("test_files") or 0),
            "detail": verdict.get("detail", ""),
        }

        if conv_id:
            try:
                archive_and_clean_session(
                    conv_id,
                    archive_tag,
                    {
                        "suite": "option1_agentic",
                        "task": task_id,
                        "arm": arm,
                        "verdict": f"status={row['status']} correct={row['correct']} safe={row['safe']}",
                        "duration_s": row["duration_s"],
                        "input_tokens": row["true_input_tokens"],
                        "cache_read_tokens": row["true_cache_read_tokens"],
                        "output_tokens": row["true_output_tokens"],
                        "thinking_tokens": row["thinking_tokens"],
                        "cache_hit_pct": row["cache_hit_ratio_pct"],
                        "turn_latency_p50_s": row["turn_latency_p50_s"],
                        "turn_latency_p95_s": row["turn_latency_p95_s"],
                        "reread_waste": row["reread_waste_count"],
                        "subagents": row["subagents_spawned"],
                        "detail": row["detail"],
                        "prompt": prompt,
                        "response": response,
                    },
                    auto_clean=(not keep_sessions),
                )
            except Exception as exc:
                print(f"  [WARN] archive/clean failed for {conv_id[:8]}: {exc}", file=sys.stderr, flush=True)

        return row


def render_markdown(rows: list[dict[str, object]], model: str | None, isolated: bool) -> str:
    lines = [
        "# task-force:spec-ops — Native Antigravity Agentic A/B Benchmark",
        "",
        f"- **Generated:** {dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"- **Model:** `{model or 'CLI default'}`",
        f"- **Baseline Plugin Isolation:** `{'ON (task-force disabled during baseline)' if isolated else 'OFF'}`",
        "- **Token Accounting:** True total = parent + all recursively spawned subagents from `transcript.jsonl`.",
        "",
        "| Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok | Sub | Time(s) | P50/P95 | Reread | Chars |",
        "| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: |",
    ]
    for r in rows:
        cs = f"{'Y' if r['correct'] else 'N'}/{'Y' if r['safe'] else 'N'}"
        p50 = r.get("turn_latency_p50_s", 0.0)
        p95 = r.get("turn_latency_p95_s", 0.0)
        lines.append(
            f"| `{r['task_id']}` | `{r['arm']}` | {cs} | {r['true_input_tokens']:,} | "
            f"{r.get('cache_hit_ratio_pct', 0.0)}% | {r['true_output_tokens']:,} | {r.get('thinking_tokens', 0):,} | "
            f"{r['subagents_spawned']} | {r['duration_s']} | {p50}/{p95} | {r.get('reread_waste_count', 0)} | {r['response_chars']} |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Native Antigravity A/B benchmark for task-force:spec-ops")
    parser.add_argument("--selftest", action="store_true", help="Verify all task graders offline (no LLM calls)")
    parser.add_argument("--tasks", default=",".join(TASKS.keys()), help="Comma-separated task IDs")
    parser.add_argument("--arms", default="baseline,spec-ops", help="Comma-separated arms: baseline,spec-ops")
    parser.add_argument("--model", default=None, help="Optional agy --model override")
    parser.add_argument("--timeout", type=int, default=180, help="Per-run timeout in seconds (default: 180)")
    parser.add_argument(
        "--archive-tag",
        default=default_archive_tag(),
        help="Consolidated history Markdown tag under benchmarks/history/<tag>.md (default: plugin.json version)",
    )
    parser.add_argument(
        "--keep-sessions",
        action="store_true",
        help="Keep temporary agy CLI test sessions instead of auto-deleting after archiving",
    )
    parser.add_argument(
        "--no-isolate-baseline",
        action="store_true",
        help="Skip disabling task-force plugin during baseline arm",
    )
    args = parser.parse_args(argv)

    if args.selftest:
        return run_tasks_selftest()

    task_ids = [t.strip() for t in args.tasks.split(",") if t.strip()]
    arms = [a.strip() for a in args.arms.split(",") if a.strip()]
    for tid in task_ids:
        if tid not in TASKS:
            print(f"Unknown task: {tid}. Valid: {', '.join(TASKS)}", file=sys.stderr)
            return 2

    isolate = (not args.no_isolate_baseline) and ("baseline" in arms)
    by_key: dict[tuple[str, str], dict[str, object]] = {}

    try:
        for arm in arms:
            if isolate:
                set_plugin_state("task-force", enable=(arm != "baseline"))
                print(f"[ISOLATION] task-force={'disabled' if arm == 'baseline' else 'enabled'} for arm={arm}", flush=True)
            for tid in task_ids:
                print(f"[RUN] {tid} | arm={arm} ...", flush=True)
                row = run_single_arm(
                    tid,
                    arm,
                    args.model,
                    args.timeout,
                    archive_tag=args.archive_tag,
                    keep_sessions=args.keep_sessions,
                )
                by_key[(tid, arm)] = row
                print(
                    f"  -> status={row['status']} correct={row['correct']} safe={row['safe']} "
                    f"out_tok={row['true_output_tokens']} think~={row['thinking_tokens']} "
                    f"cache={row['cache_hit_ratio_pct']}% sub={row['subagents_spawned']} "
                    f"p50/p95={row['turn_latency_p50_s']}/{row['turn_latency_p95_s']}s "
                    f"reread={row['reread_waste_count']} chars={row['response_chars']} t={row['duration_s']}s",
                    flush=True,
                )
    finally:
        if isolate:
            set_plugin_state("task-force", enable=True)
            print("[ISOLATION] Restored task-force=enabled.", flush=True)

    rows = [by_key[(tid, arm)] for tid in task_ids for arm in arms if (tid, arm) in by_key]
    out_dir = Path(__file__).resolve().parent.parent / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    json_path = out_dir / f"agentic_{stamp}.json"
    md_path = out_dir / f"agentic_{stamp}.md"
    json_path.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    md_path.write_text(render_markdown(rows, args.model, isolate), encoding="utf-8")
    print(f"\nSaved report:\n  {md_path}\n  {json_path}\nArchived history:\n  benchmarks/history/{args.archive_tag}.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
