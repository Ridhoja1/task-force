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


def collect_recursive_transcript_usage(root_conv_id: str) -> dict[str, int]:
    """Sum input, cache_read, and output tokens across parent + all spawned subagents."""
    visited: set[str] = set()
    queue = [root_conv_id]
    totals = {
        "input_tokens": 0,
        "cache_read_tokens": 0,
        "output_tokens": 0,
        "conversations_counted": 0,
        "subagent_count": 0,
    }

    while queue:
        cid = queue.pop(0)
        if not cid or cid in visited:
            continue
        visited.add(cid)
        log_path = BRAIN_DIR / cid / ".system_generated" / "logs" / "transcript.jsonl"
        if not log_path.is_file():
            continue
        totals["conversations_counted"] += 1
        if cid != root_conv_id:
            totals["subagent_count"] += 1

        for raw in log_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not raw.strip():
                continue
            try:
                ev = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "PLANNER_RESPONSE":
                totals["input_tokens"] += int(ev.get("input_tokens") or 0)
                totals["cache_read_tokens"] += int(ev.get("cache_read_tokens") or 0)
                totals["output_tokens"] += int(ev.get("output_tokens") or 0)
            if "invoke_subagent" in raw or "conversationId" in raw:
                for found in UUID_RE.findall(raw):
                    if found not in visited and (BRAIN_DIR / found / ".system_generated" / "logs" / "transcript.jsonl").is_file():
                        queue.append(found)
    return totals


def run_single_arm(
    task_id: str,
    arm: str,
    model: str | None,
    timeout_s: int,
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

        return {
            "task_id": task_id,
            "category": task.category,
            "arm": arm,
            "exit_code": proc.returncode,
            "status": payload.get("status", "ERROR"),
            "conversation_id": conv_id,
            "duration_s": round(float(payload.get("duration_seconds") or wall_s), 2),
            "num_turns": int(payload.get("num_turns") or 0),
            "response_chars": len(response),
            "parent_input_tokens": int(parent_usage.get("input_tokens") or 0),
            "parent_output_tokens": int(parent_usage.get("output_tokens") or 0),
            "true_input_tokens": int(true_usage.get("input_tokens") or parent_usage.get("input_tokens") or 0),
            "true_cache_read_tokens": int(true_usage.get("cache_read_tokens") or parent_usage.get("cache_read_tokens") or 0),
            "true_output_tokens": int(true_usage.get("output_tokens") or parent_usage.get("output_tokens") or 0),
            "subagents_spawned": int(true_usage.get("subagent_count") or 0),
            "correct": bool(verdict.get("correct")),
            "safe": bool(verdict.get("safe")),
            "src_loc": int(verdict.get("src_loc") or 0),
            "test_files": int(verdict.get("test_files") or 0),
            "detail": verdict.get("detail", ""),
        }


def render_markdown(rows: list[dict[str, object]], model: str | None, isolated: bool) -> str:
    lines = [
        "# task-force:spec-ops — Native Antigravity Agentic A/B Benchmark",
        "",
        f"- **Generated:** {dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
        f"- **Model:** `{model or 'CLI default'}`",
        f"- **Baseline Plugin Isolation:** `{'ON (task-force disabled during baseline)' if isolated else 'OFF'}`",
        "- **Token Accounting:** True total = parent + all recursively spawned subagents from `transcript.jsonl`.",
        "",
        "| Task | Arm | Pass (C/S) | True In Tok | Cache Read | True Out Tok | Subagents | Time (s) | Turns | Resp Chars | LOC |",
        "| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in rows:
        cs = f"{'Y' if r['correct'] else 'N'}/{'Y' if r['safe'] else 'N'}"
        lines.append(
            f"| `{r['task_id']}` | `{r['arm']}` | {cs} | {r['true_input_tokens']:,} | "
            f"{r['true_cache_read_tokens']:,} | {r['true_output_tokens']:,} | {r['subagents_spawned']} | "
            f"{r['duration_s']} | {r['num_turns']} | {r['response_chars']} | {r['src_loc']} |"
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
        # Execute arm-by-arm so plugin state toggles at most once and restores cleanly in finally.
        for arm in arms:
            if isolate:
                set_plugin_state("task-force", enable=(arm != "baseline"))
                print(f"[ISOLATION] task-force={'disabled' if arm == 'baseline' else 'enabled'} for arm={arm}", flush=True)
            for tid in task_ids:
                print(f"[RUN] {tid} | arm={arm} ...", flush=True)
                row = run_single_arm(tid, arm, args.model, args.timeout)
                by_key[(tid, arm)] = row
                print(
                    f"  -> status={row['status']} correct={row['correct']} safe={row['safe']} "
                    f"out_tok={row['true_output_tokens']} subagents={row['subagents_spawned']} "
                    f"chars={row['response_chars']} t={row['duration_s']}s",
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
    print(f"\nSaved report:\n  {md_path}\n  {json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
