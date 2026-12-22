"""Registry and offline parser self-tests for multi-harness benchmark runners."""

from __future__ import annotations

import json

from runners.agy_runner import AgyRunner
from runners.base import BaseRunner, RunnerResult
from runners.claude_runner import ClaudeRunner, parse_claude_json
from runners.codex_runner import CodexRunner, parse_codex_jsonl
from runners.opencode_runner import OpenCodeRunner, parse_opencode_jsonl

RUNNERS: dict[str, type[BaseRunner]] = {
    "agy": AgyRunner,
    "claude": ClaudeRunner,
    "codex": CodexRunner,
    "opencode": OpenCodeRunner,
}


def get_runner(name: str) -> BaseRunner:
    cls = RUNNERS.get(name)
    if cls is None:
        raise ValueError(f"Unknown runner: {name!r}. Valid: {', '.join(RUNNERS)}")
    return cls()


def selftest_runners() -> None:
    """Verify offline JSON/JSONL parsers across claude, codex, and opencode runners."""
    c_raw = json.dumps({
        "result": "BLUF: SHACK",
        "is_error": False,
        "duration_ms": 12450,
        "num_turns": 3,
        "session_id": "sess-1",
        "total_cost_usd": 0.04,
        "usage": {"input_tokens": 1200, "cache_read_input_tokens": 4800, "output_tokens": 350},
    })
    cr = parse_claude_json(c_raw, 0, 12.5)
    assert cr.status == "SUCCESS" and cr.output_tokens == 350 and cr.cache_hit_ratio_pct == 80.0

    x_raw = "\n".join([
        json.dumps({"type": "thread.started", "thread_id": "thr-1"}),
        json.dumps({"type": "item.completed", "item": {"type": "command_execution"}}),
        json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "BLUF: Done"}}),
        json.dumps({"type": "turn.completed", "usage": {"input_tokens": 1000, "cached_input_tokens": 3000, "output_tokens": 220}}),
    ])
    xr = parse_codex_jsonl(x_raw, 0, 9.2)
    assert xr.status == "SUCCESS" and xr.tool_calls == 1 and xr.output_tokens == 220 and xr.cache_hit_ratio_pct == 75.0

    o_raw = "\n".join([
        json.dumps({"type": "tool_use", "sessionID": "oc-1", "part": {"tool": "read"}}),
        json.dumps({"type": "text", "sessionID": "oc-1", "part": {"text": "BLUF: OK"}}),
        json.dumps({"type": "step_finish", "sessionID": "oc-1", "part": {"tokens": {"input": 500, "output": 150, "cache": {"read": 1500}}}}),
    ])
    orr = parse_opencode_jsonl(o_raw, 0, 5.1)
    assert orr.status == "SUCCESS" and orr.tool_calls == 1 and orr.output_tokens == 150 and orr.cache_hit_ratio_pct == 75.0
    assert isinstance(get_runner("agy"), AgyRunner)


__all__ = ["BaseRunner", "RunnerResult", "RUNNERS", "get_runner", "selftest_runners"]
