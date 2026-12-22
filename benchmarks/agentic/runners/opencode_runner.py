"""OpenCode CLI (`opencode run --format json`) portable runner."""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

from runners.base import BaseRunner, RunnerResult

REPO_ROOT = Path(__file__).resolve().parents[3]


def parse_opencode_jsonl(stdout: str, exit_code: int, wall_s: float) -> RunnerResult:
    """Parse `opencode run --format json` JSON/JSONL events into RunnerResult."""
    in_tok = ca_tok = out_tok = tool_calls = 0
    parts: list[str] = []
    session_id = ""
    for line in stdout.splitlines():
        s = line.strip()
        if not s.startswith("{"):
            continue
        try:
            ev = json.loads(s)
        except json.JSONDecodeError:
            continue
        if ev.get("sessionID") and not session_id:
            session_id = str(ev["sessionID"])
        part = ev.get("part") if isinstance(ev.get("part"), dict) else {}
        et = str(ev.get("type") or "")
        if et == "text" and part.get("text"):
            parts.append(str(part["text"]))
        elif et == "tool_use":
            tool_calls += 1
        elif et == "step_finish":
            toks = part.get("tokens") if isinstance(part.get("tokens"), dict) else {}
            in_tok += int(toks.get("input") or 0)
            out_tok += int(toks.get("output") or 0)
            cache = toks.get("cache") if isinstance(toks.get("cache"), dict) else {}
            ca_tok += int(cache.get("read") or 0)
    cache_pct = round(ca_tok / (in_tok + ca_tok) * 100.0, 1) if (in_tok + ca_tok) > 0 else 0.0
    return RunnerResult(
        runner="opencode",
        status="SUCCESS" if exit_code == 0 else "ERROR",
        exit_code=exit_code,
        response="\n".join(parts).strip(),
        duration_s=wall_s,
        input_tokens=in_tok,
        cache_read_tokens=ca_tok,
        output_tokens=out_tok,
        parent_input_tokens=in_tok,
        parent_output_tokens=out_tok,
        cache_hit_ratio_pct=cache_pct,
        tool_calls=tool_calls,
        conversation_id=session_id,
    )


class OpenCodeRunner(BaseRunner):
    name = "opencode"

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
        if arm not in {"baseline", "brief"}:
            rules = (REPO_ROOT / "rules" / "AGENTS.md").read_text(encoding="utf-8")
            skill = (REPO_ROOT / "skills" / "spec-ops" / "SKILL.md").read_text(encoding="utf-8")
            prompt = f"{rules}\n\n{skill}\n\nUSER TASK:\n{raw_prompt}"
        cmd = ["opencode", "run", "--format", "json"]
        if model:
            cmd.extend(["--model", model])
        cmd.append(prompt)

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
        return parse_opencode_jsonl(proc.stdout, proc.returncode, wall_s)
