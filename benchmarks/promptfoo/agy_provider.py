"""Promptfoo custom Python provider backed by Antigravity CLI (`agy`).

Requires zero external API keys: invokes `agy --output-format json` using the
user's active Antigravity login and returns Promptfoo-compatible output and
tokenUsage telemetry.

By default (`auto_archive_clean: true`), each completed test session is
auto-archived into 1 consolidated Markdown file (`benchmarks/history/<tag>.md`)
and auto-deleted from `agy` CLI history to keep CLI sessions clutter-free.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from archive_cleanup import BRAIN_DIR, archive_and_clean_session, default_archive_tag


def _est_thinking_tokens(cid: str) -> int:
    if not cid:
        return 0
    logp = BRAIN_DIR / cid / ".system_generated" / "logs" / "transcript.jsonl"
    if not logp.is_file():
        return 0
    chars = 0
    for raw in logp.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "PLANNER_RESPONSE" not in raw:
            continue
        try:
            ev = json.loads(raw)
        except json.JSONDecodeError:
            continue
        th = ev.get("thinking")
        if isinstance(th, str):
            chars += len(th)
    return chars // 4


def call_api(prompt: str, options: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    cfg = options.get("config") or {}
    model = cfg.get("model")
    timeout_s = int(cfg.get("timeout_seconds", 90))
    auto_archive_clean = bool(cfg.get("auto_archive_clean", True))
    archive_tag = str(cfg.get("archive_tag") or default_archive_tag())

    cmd = [
        "agy",
        "--output-format",
        "json",
        "--disable-slash-commands",
        "--print-timeout",
        f"{timeout_s}s",
    ]
    if model:
        cmd.extend(["--model", str(model)])
    cmd.append(f"--print={prompt}")

    run_env = os.environ.copy()
    run_env["AGY_FAST_SWARM_RULES"] = "0"
    run_env["AGY_FAST_AUTO_UPDATE"] = "off"

    with tempfile.TemporaryDirectory(prefix="pf_agy_", ignore_cleanup_errors=True) as tmp:
        try:
            proc = subprocess.run(
                cmd,
                cwd=tmp,
                env=run_env,
                capture_output=True,
                text=True,
                timeout=timeout_s + 20,
                encoding="utf-8",
                errors="replace",
            )
        except subprocess.TimeoutExpired:
            return {"error": f"agy timed out after {timeout_s}s"}

    payload: dict[str, Any] = {}
    for line in reversed(proc.stdout.splitlines()):
        line = line.strip()
        if line.startswith("{") and line.endswith("}"):
            try:
                payload = json.loads(line)
                break
            except json.JSONDecodeError:
                continue

    if proc.returncode != 0 and not payload.get("response"):
        return {"error": (proc.stderr or proc.stdout or f"exit {proc.returncode}")[:500]}

    usage = payload.get("usage") if isinstance(payload.get("usage"), dict) else {}
    output = str(payload.get("response") or "").strip()
    conv_id = str(payload.get("conversation_id") or "")
    in_tok = int(usage.get("input_tokens") or 0)
    cache_tok = int(usage.get("cache_read_tokens") or 0)
    out_tok = int(usage.get("output_tokens") or 0)
    think_tok = int(usage.get("thinking_tokens") or 0) or _est_thinking_tokens(conv_id)
    cache_pct = round(cache_tok / (in_tok + cache_tok) * 100.0, 1) if (in_tok + cache_tok) > 0 else 0.0

    archive_info: dict[str, Any] = {}
    if auto_archive_clean and conv_id:
        ctx_vars = (context.get("vars") or {}) if isinstance(context, dict) else {}
        ctx_prompt = (context.get("prompt") or {}) if isinstance(context, dict) else {}
        arm_label = str(ctx_prompt.get("label") or "promptfoo")
        task_label = str(ctx_vars.get("check") or ctx_vars.get("task") or "case")[:40]
        try:
            archive_info = archive_and_clean_session(
                conv_id,
                archive_tag,
                {
                    "suite": "option2_promptfoo",
                    "task": task_label,
                    "arm": arm_label,
                    "verdict": "recorded",
                    "duration_s": payload.get("duration_seconds", "n/a"),
                    "input_tokens": in_tok,
                    "cache_read_tokens": cache_tok,
                    "output_tokens": out_tok,
                    "thinking_tokens": think_tok,
                    "cache_hit_pct": cache_pct,
                    "prompt": prompt,
                    "response": output,
                },
                auto_clean=True,
            )
        except Exception as exc:
            archive_info = {"archive_error": str(exc)[:200]}

    return {
        "output": output,
        "tokenUsage": {
            "prompt": in_tok,
            "completion": out_tok,
            "total": int(usage.get("total_tokens") or (in_tok + out_tok)),
            "cached": cache_tok,
        },
        "metadata": {
            "conversation_id": conv_id,
            "duration_seconds": payload.get("duration_seconds"),
            "thinking_tokens": think_tok,
            "cache_hit_ratio_pct": cache_pct,
            "auto_cleaned": bool(archive_info.get("cleaned_cids")),
        },
    }


if __name__ == "__main__":
    assert callable(call_api)
    print(f"agy_provider selftest: PASS (default tag: {default_archive_tag()})")
