"""Promptfoo custom Python provider backed by Antigravity CLI (`agy`).

Requires zero external API keys: invokes `agy --output-format json` using the
user's active Antigravity login and returns Promptfoo-compatible output and
tokenUsage telemetry.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True


def call_api(prompt: str, options: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    cfg = options.get("config") or {}
    model = cfg.get("model")
    timeout_s = int(cfg.get("timeout_seconds", 90))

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

    with tempfile.TemporaryDirectory(prefix="pf_agy_") as tmp:
        try:
            proc = subprocess.run(
                cmd,
                cwd=tmp,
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
    return {
        "output": str(payload.get("response") or "").strip(),
        "tokenUsage": {
            "prompt": int(usage.get("input_tokens") or 0),
            "completion": int(usage.get("output_tokens") or 0),
            "total": int(usage.get("total_tokens") or 0),
            "cached": int(usage.get("cache_read_tokens") or 0),
        },
        "metadata": {
            "conversation_id": payload.get("conversation_id"),
            "duration_seconds": payload.get("duration_seconds"),
            "thinking_tokens": usage.get("thinking_tokens", 0),
        },
    }


if __name__ == "__main__":
    assert callable(call_api)
    print("agy_provider selftest: PASS")
