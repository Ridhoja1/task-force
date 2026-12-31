"""Antigravity CLI (`agy`) runner with recursive transcript.jsonl telemetry & auto-archive."""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from archive_cleanup import archive_and_clean_session
from runners.base import BaseRunner, RunnerResult

UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)
NONZERO_EXIT_RE = re.compile(r"Command exited with code ([1-9]\d*)\.|\[VERIFY FAIL \(exit [1-9]\d*\)\]")
BRAIN_DIR = Path.home() / ".gemini" / "antigravity-cli" / "brain"
INSTALLED_HOOKS_JSON = Path.home() / ".gemini" / "config" / "plugins" / "task-force" / "hooks.json"


def set_hooks_state(enable: bool) -> None:
    if not INSTALLED_HOOKS_JSON.is_file():
        return
    data = json.loads(INSTALLED_HOOKS_JSON.read_text(encoding="utf-8"))
    for v in data.values():
        if isinstance(v, dict):
            v["enabled"] = enable
    INSTALLED_HOOKS_JSON.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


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
        "tool_calls_count": 0,
        "reread_waste_count": 0,
        "retry_streaks_count": 0,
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
        err_streak = 0
        for raw in log_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if not raw.strip():
                continue
            try:
                ev = json.loads(raw)
            except json.JSONDecodeError:
                continue
            ev_type = str(ev.get("type") or "")
            status_u = str(ev.get("status") or "").upper()
            if (
                ev_type in {"GENERIC", "ERROR_MESSAGE", "TOOL_RESULT", "RUN_COMMAND", "COMMAND_RESULT"}
                or "exit_code" in ev
                or "error" in ev
            ) and status_u != "RUNNING":
                content_head = str(ev.get("content") or "")[:400]
                has_err = (
                    ev_type == "ERROR_MESSAGE"
                    or status_u == "ERROR"
                    or bool(str(ev.get("error") or "").strip())
                    or (ev.get("exit_code") is not None and int(ev.get("exit_code") or 0) != 0)
                    or bool(NONZERO_EXIT_RE.search(content_head))
                )
                if has_err:
                    err_streak += 1
                    if err_streak == 2:
                        totals["retry_streaks_count"] = int(totals["retry_streaks_count"]) + 1
                else:
                    err_streak = 0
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
                    totals["tool_calls_count"] = int(totals["tool_calls_count"]) + 1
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


class AgyRunner(BaseRunner):
    name = "agy"
    _saved_hooks: str | None = None  # the user's own hooks.json, restored after the run

    def prepare_arm(self, arm: str, *, isolate_baseline: bool, toggle_hooks: bool) -> None:
        is_unskilled = arm in {"baseline", "brief"}
        if isolate_baseline:
            set_plugin_state("task-force", enable=(not is_unskilled))
            print(f"[ISOLATION] task-force={'disabled' if is_unskilled else 'enabled'} for arm={arm}", flush=True)
        if toggle_hooks and not is_unskilled:
            if self._saved_hooks is None and INSTALLED_HOOKS_JSON.is_file():
                self._saved_hooks = INSTALLED_HOOKS_JSON.read_text(encoding="utf-8")
            hk_on = arm not in {"spec-ops-nohooks", "spec-ops-off"}
            set_hooks_state(enable=hk_on)
            print(f"[HOOKS] hooks.json={'ON' if hk_on else 'OFF'} for arm={arm}", flush=True)

    def restore_environment(self, *, isolate_baseline: bool, toggle_hooks: bool) -> None:
        if toggle_hooks and self._saved_hooks is not None:
            INSTALLED_HOOKS_JSON.write_text(self._saved_hooks, encoding="utf-8")
            self._saved_hooks = None
            print("[HOOKS] Restored hooks.json to its pre-run state.", flush=True)
        if isolate_baseline:
            set_plugin_state("task-force", enable=True)
            print("[ISOLATION] Restored task-force=enabled.", flush=True)

    def format_prompt(self, raw_prompt: str, arm: str) -> str:
        if arm == "baseline":
            return raw_prompt
        if arm == "brief":
            return f"Be brief. Answer directly with zero filler.\n\n{raw_prompt}"
        return f"/task-force:spec-ops {raw_prompt}"

    def run(
        self,
        ws: Path,
        raw_prompt: str,
        arm: str,
        model: str | None,
        timeout_s: int,
        *,
        task_id: str = "",
        archive_tag: str = "v0.3.2",
        keep_sessions: bool = False,
    ) -> RunnerResult:
        prompt = self.format_prompt(raw_prompt, arm)
        cmd = [
            "agy",
            "--output-format",
            "json",
            "--dangerously-skip-permissions",
            "--print-timeout",
            f"{timeout_s}s",
        ]
        if arm in {"baseline", "brief"}:
            cmd.append("--disable-slash-commands")
        if model:
            cmd.extend(["--model", model])
        cmd.append(f"--print={prompt}")

        run_env = os.environ.copy()
        run_env["AGY_FAST_SWARM_RULES"] = "0"
        run_env["AGY_FAST_AUTO_UPDATE"] = "off"
        if arm in {"spec-ops-nohooks", "spec-ops-off"}:
            run_env["TF_HOOKS"] = "off"
        elif arm in {"spec-ops", "spec-ops-hooks", "spec-ops-on"}:
            run_env["TF_HOOKS"] = "on"

        t0 = time.perf_counter()
        proc = subprocess.run(
            cmd,
            cwd=str(ws),
            env=run_env,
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
        exact_thinking = int(parent_usage.get("thinking_tokens") or 0)
        est_thinking = int(true_usage.get("est_thinking_tokens") or 0)
        thinking_tok = exact_thinking if exact_thinking > 0 else est_thinking
        true_in = int(true_usage.get("input_tokens") or parent_usage.get("input_tokens") or 0)
        true_ca = int(true_usage.get("cache_read_tokens") or parent_usage.get("cache_read_tokens") or 0)
        true_out = int(true_usage.get("output_tokens") or parent_usage.get("output_tokens") or 0)
        cache_pct = float(true_usage.get("cache_hit_ratio_pct") or (round(true_ca / (true_in + true_ca) * 100.0, 1) if (true_in + true_ca) > 0 else 0.0))

        return RunnerResult(
            runner=self.name,
            status=str(payload.get("status", "ERROR")),
            exit_code=proc.returncode,
            response=response,
            duration_s=round(float(payload.get("duration_seconds") or wall_s), 2),
            num_turns=int(payload.get("num_turns") or 0),
            input_tokens=true_in,
            cache_read_tokens=true_ca,
            output_tokens=true_out,
            parent_input_tokens=int(true_usage.get("parent_input_tokens") or parent_usage.get("input_tokens") or 0),
            parent_output_tokens=int(true_usage.get("parent_output_tokens") or parent_usage.get("output_tokens") or 0),
            worker_input_tokens=int(true_usage.get("worker_input_tokens") or 0),
            worker_output_tokens=int(true_usage.get("worker_output_tokens") or 0),
            thinking_tokens=thinking_tok,
            cache_hit_ratio_pct=cache_pct,
            turn_latency_p50_s=float(true_usage.get("turn_latency_p50_s") or 0.0),
            turn_latency_p95_s=float(true_usage.get("turn_latency_p95_s") or 0.0),
            tool_calls=int(true_usage.get("tool_calls_count") or 0),
            reread_waste=int(true_usage.get("reread_waste_count") or 0),
            retry_streaks=int(true_usage.get("retry_streaks_count") or 0),
            subagents_spawned=int(true_usage.get("subagent_count") or 0),
            conversation_id=conv_id,
            models_used=list(true_usage.get("models_used") or []),
            raw_meta={"prompt": prompt},
        )

    def archive(self, res: RunnerResult, *, task_id: str, arm: str, verdict: dict[str, object], archive_tag: str, keep_sessions: bool) -> None:
        if not res.conversation_id:
            return
        try:
            archive_and_clean_session(
                res.conversation_id,
                archive_tag,
                {
                    "suite": "option1_agentic",
                    "task": task_id,
                    "arm": arm,
                    "verdict": f"status={res.status} correct={verdict.get('correct')} safe={verdict.get('safe')}",
                    "duration_s": res.duration_s,
                    "input_tokens": res.input_tokens,
                    "cache_read_tokens": res.cache_read_tokens,
                    "output_tokens": res.output_tokens,
                    "thinking_tokens": res.thinking_tokens,
                    "cache_hit_pct": res.cache_hit_ratio_pct,
                    "turn_latency_p50_s": res.turn_latency_p50_s,
                    "turn_latency_p95_s": res.turn_latency_p95_s,
                    "reread_waste": res.reread_waste,
                    "subagents": res.subagents_spawned,
                    "detail": verdict.get("detail", ""),
                    "prompt": str(res.raw_meta.get("prompt") or ""),
                    "response": res.response,
                },
                auto_clean=(not keep_sessions),
            )
        except Exception as exc:
            print(f"  [WARN] archive/clean failed for {res.conversation_id[:8]}: {exc}", file=sys.stderr, flush=True)
