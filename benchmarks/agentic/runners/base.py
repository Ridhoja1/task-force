"""Base contract for pluggable multi-harness agentic benchmark runners."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class RunnerResult:
    runner: str
    status: str
    exit_code: int
    response: str
    duration_s: float
    num_turns: int = 0
    input_tokens: int = 0
    cache_read_tokens: int = 0
    output_tokens: int = 0
    parent_input_tokens: int = 0
    parent_output_tokens: int = 0
    worker_input_tokens: int = 0
    worker_output_tokens: int = 0
    thinking_tokens: int = 0
    cache_hit_ratio_pct: float = 0.0
    turn_latency_p50_s: float = 0.0
    turn_latency_p95_s: float = 0.0
    tool_calls: int = 0
    reread_waste: int = 0
    retry_streaks: int = 0
    subagents_spawned: int = 0
    conversation_id: str = ""
    models_used: list[str] = field(default_factory=list)
    raw_meta: dict[str, object] = field(default_factory=dict)


class BaseRunner:
    """Abstract interface implemented by agy, claude, codex, and opencode runners."""

    name: str = "base"

    def prepare_arm(self, arm: str, *, isolate_baseline: bool, toggle_hooks: bool) -> None:
        """Optionally configure plugin/hook state before running an arm."""

    def restore_environment(self, *, isolate_baseline: bool, toggle_hooks: bool) -> None:
        """Restore any global CLI state modified by prepare_arm (called in finally:)."""

    def format_prompt(self, raw_prompt: str, arm: str) -> str:
        """Attach arm-specific prefix/control prompt cleanly."""
        if arm == "brief":
            return f"Be brief. Answer directly with zero filler.\n\n{raw_prompt}"
        return raw_prompt

    def run(
        self,
        ws: Path,
        raw_prompt: str,
        arm: str,
        model: str | None,
        timeout_s: int,
        *,
        task_id: str = "",
        archive_tag: str = "v0.3.4",
        keep_sessions: bool = False,
    ) -> RunnerResult:
        raise NotImplementedError
