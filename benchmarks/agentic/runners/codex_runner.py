"""OpenAI Codex CLI (`codex exec --json`) portable runner."""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path

from runners.base import BaseRunner, RunnerResult

REPO_ROOT = Path(__file__).resolve().parents[3]


def parse_codex_jsonl(stdout: str, exit_code: int, wall_s: float) -> RunnerResult:
    """Parse `codex exec --json` JSONL event stream into RunnerResult."""
    in_tok = ca_tok = out_tok = turns = tool_calls = 0
    messages: list[str] = []
    thread_id = ""
    for line in stdout.splitlines():
        s = line.strip()
        if not s.startswith("{"):
            continue
        try:
            ev = json.loads(s)
        except json.JSONDecodeError:
            continue
        et = str(ev.get("type") or "")
        if et == "thread.started":
            thread_id = str(ev.get("thread_id") or "")
        elif et == "turn.completed":
            turns += 1
            u = ev.get("usage") if isinstance(ev.get("usage"), dict) else {}
            in_tok += int(u.get("input_tokens") or 0)
            ca_tok += int(u.get("cached_input_tokens") or 0)
            out_tok += int(u.get("output_tokens") or 0)
        elif et == "item.completed":
            item = ev.get("item") if isinstance(ev.get("item"), dict) else {}
            itype = str(item.get("type") or "")
            if itype == "agent_message" and item.get("text"):
                messages.append(str(item["text"]))
            elif itype in {"command_execution", "file_change", "mcp_tool_call"}:
                tool_calls += 1
    cache_pct = round(ca_tok / (in_tok + ca_tok) * 100.0, 1) if (in_tok + ca_tok) > 0 else 0.0
    return RunnerResult(
        runner="codex",
        status="SUCCESS" if exit_code == 0 else "ERROR",
        exit_code=exit_code,
        response="\n\n".join(messages).strip(),
        duration_s=wall_s,
        num_turns=turns,
        input_tokens=in_tok,
        cache_read_tokens=ca_tok,
        output_tokens=out_tok,
        parent_input_tokens=in_tok,
        parent_output_tokens=out_tok,
        cache_hit_ratio_pct=cache_pct,
        tool_calls=tool_calls,
        conversation_id=thread_id,
    )


class CodexRunner(BaseRunner):
    name = "codex"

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
        cmd = ["codex", "exec", "--json", "--sandbox", "workspace-write", "--skip-git-repo-check"]
        if model:
            cmd.extend(["-m", model])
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
        return parse_codex_jsonl(proc.stdout, proc.returncode, wall_s)
