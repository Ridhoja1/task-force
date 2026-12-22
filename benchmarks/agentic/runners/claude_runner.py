"""Claude Code CLI (`claude -p --output-format json`) portable runner."""

from __future__ import annotations

import json
import os
import subprocess
import time
from pathlib import Path

from runners.base import BaseRunner, RunnerResult

REPO_ROOT = Path(__file__).resolve().parents[3]


def parse_claude_json(stdout: str, exit_code: int, wall_s: float) -> RunnerResult:
    """Parse `claude -p --output-format json` payload into RunnerResult."""
    payload: dict[str, object] = {}
    for line in reversed(stdout.splitlines()):
        s = line.strip()
        if s.startswith("{") and s.endswith("}"):
            try:
                payload = json.loads(s)
                break
            except json.JSONDecodeError:
                continue
    usage = payload.get("usage") if isinstance(payload.get("usage"), dict) else {}
    in_tok = int(usage.get("input_tokens") or 0) + int(usage.get("cache_creation_input_tokens") or 0)
    ca_tok = int(usage.get("cache_read_input_tokens") or 0)
    out_tok = int(usage.get("output_tokens") or 0)
    cache_pct = round(ca_tok / (in_tok + ca_tok) * 100.0, 1) if (in_tok + ca_tok) > 0 else 0.0
    is_err = bool(payload.get("is_error")) or exit_code != 0
    return RunnerResult(
        runner="claude",
        status="ERROR" if is_err else "SUCCESS",
        exit_code=exit_code,
        response=str(payload.get("result") or payload.get("response") or ""),
        duration_s=round(float(payload.get("duration_ms") or (wall_s * 1000.0)) / 1000.0, 2),
        num_turns=int(payload.get("num_turns") or 0),
        input_tokens=in_tok,
        cache_read_tokens=ca_tok,
        output_tokens=out_tok,
        parent_input_tokens=in_tok,
        parent_output_tokens=out_tok,
        cache_hit_ratio_pct=cache_pct,
        conversation_id=str(payload.get("session_id") or ""),
        raw_meta={"cost_usd": payload.get("total_cost_usd")},
    )


class ClaudeRunner(BaseRunner):
    name = "claude"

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
            "claude",
            "-p",
            prompt,
            "--output-format",
            "json",
            "--dangerously-skip-permissions",
            "--setting-sources",
            "project,local",
        ]
        if model:
            cmd.extend(["--model", model])
        if arm not in {"baseline", "brief"}:
            rules = (REPO_ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8")
            skill = (REPO_ROOT / "skills" / "spec-ops" / "SKILL.md").read_text(encoding="utf-8")
            cmd.extend(["--append-system-prompt", rules + "\n\n" + skill])

        env = os.environ.copy()
        env["CLAUDE_CODE_DISABLE_CLAUDE_MDS"] = "1"
        env["CLAUDE_CODE_DISABLE_AUTO_MEMORY"] = "1"

        t0 = time.perf_counter()
        proc = subprocess.run(
            cmd,
            cwd=str(ws),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout_s + 30,
            encoding="utf-8",
            errors="replace",
        )
        wall_s = round(time.perf_counter() - t0, 2)
        return parse_claude_json(proc.stdout, proc.returncode, wall_s)
