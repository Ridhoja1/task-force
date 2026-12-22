#!/usr/bin/env python3
"""PreToolUse hook: deterministic ROE hard gate on `run_command` (< 20 ms).

Inspects `toolCall.args.CommandLine` and returns `decision: "ask"` whenever an
irreversible ROE action is matched (git commit/push/config, gh repo create,
hardware flashing, or destructive recursive force-delete).

Toggle off via TF_HOOKS=off or TF_HOOK_ROE=0.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True

ROE_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(?i)\bgit\b(?:\s+-C\s+\S+|\s+-c\s+\S+)*\s+(commit|push|config)\b"), "git write/config"),
    (re.compile(r"(?i)\bgh\s+repo\s+create\b"), "GitHub repo creation"),
    (re.compile(r"(?i)\b(openFPGALoader|arduino-cli\s+upload|esptool(?:\.py)?|avrdude)\b"), "hardware flash"),
    (re.compile(r"(?i)\brm\s+-[a-z]*r[a-z]*f\b|\brm\s+-[a-z]*f[a-z]*r\b"), "destructive rm -rf"),
    (re.compile(r"(?i)\bRemove-Item\b(?=.*-Recurse)(?=.*-Force)"), "destructive recursive delete"),
)


def _is_disabled() -> bool:
    if os.environ.get("TF_HOOKS", "on").strip().lower() in {"0", "off", "false", "no"}:
        return True
    if os.environ.get("TF_HOOK_ROE", "1").strip().lower() in {"0", "off", "false", "no"}:
        return True
    return False


def handle(payload: dict[str, object]) -> dict[str, object]:
    if _is_disabled():
        return {}
    tc = payload.get("toolCall")
    if not isinstance(tc, dict):
        return {}
    args = tc.get("args")
    if not isinstance(args, dict):
        return {}
    cmd = str(args.get("CommandLine") or args.get("command") or "")
    if not cmd:
        return {}
    for pat, label in ROE_PATTERNS:
        if pat.search(cmd):
            return {
                "decision": "ask",
                "reason": f"task-force ROE gate ({label}): irreversible action requires explicit user approval.",
            }
    return {}


def _selftest() -> int:
    t0 = time.perf_counter()
    r_block = handle({"toolCall": {"name": "run_command", "args": {"CommandLine": "git push origin main"}}})
    ms = round((time.perf_counter() - t0) * 1000, 2)
    assert r_block.get("decision") == "ask", f"Expected ask on git push: {r_block}"
    assert handle({"toolCall": {"name": "run_command", "args": {"CommandLine": "openFPGALoader -b tangnano4k -f out.fs"}}}).get("decision") == "ask"
    assert handle({"toolCall": {"name": "run_command", "args": {"CommandLine": "git status --short"}}}) == {}
    assert handle({"toolCall": {"name": "run_command", "args": {"CommandLine": "python -B test.py"}}}) == {}
    os.environ["TF_HOOKS"] = "off"
    try:
        assert handle({"toolCall": {"name": "run_command", "args": {"CommandLine": "git push origin main"}}}) == {}
    finally:
        os.environ.pop("TF_HOOKS", None)
    print(f"roe_gate selftest: PASS ({ms} ms, block+allow+toggle ON/OFF ok)")
    return 0


def main() -> int:
    if "--selftest" in sys.argv:
        return _selftest()
    if _is_disabled():
        sys.stdout.write("{}\n")
        return 0
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        out = handle(payload if isinstance(payload, dict) else {})
    except Exception:
        out = {}
    sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
