#!/usr/bin/env python3
"""PreToolUse hook: deterministic ROE hard gate on `run_command` (< 20 ms).

Inspects `run_command` command lines and `manage_task` stdin (`send_input`) and
returns `decision: "force_ask"` whenever an irreversible ROE action is matched
(git commit/push/config, gh repo create, hardware flashing, or destructive
deletes). `force_ask` is used because plain `ask` honours a cached "Always
Allow", which would silently release every later push.

Pattern matching is a guard rail, not a sandbox: scripts, aliases and encoded
commands can still hide an action from it.

Toggle off via TF_HOOKS=off or TF_HOOK_ROE=0.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time

sys.dont_write_bytecode = True

_ARG = r"""(?:"[^"]*"|'[^']*'|[^\s"']\S*)"""
# One `-c` only: patterns are case-insensitive, and a duplicate alternative backtracks exponentially
_GIT_ARG_OPT = r"(?:-c|--git-dir|--work-tree|--namespace)"
# `git` plus any global options, e.g. `git -C "my repo" --no-pager`
_GIT = rf"\bgit(?:\.exe)?(?:\s+{_GIT_ARG_OPT}\s+{_ARG}|\s+(?!{_GIT_ARG_OPT}\s)-[\w-]+(?:={_ARG})?)*\s+"
_CONFIG_READ = r"(?:--(?:global|local|system|worktree)\s+)*(?:--get|--list|-l\b|get\b|list\b)"
_SEG = r"[^|;&\n]*"  # stay inside one shell command

ROE_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(rf"(?i){_GIT}(?:commit|push|config(?!\s+{_CONFIG_READ}))\b"), "git write/config"),
    (re.compile(rf"(?i){_GIT}(?:reset\s{_SEG}--hard\b|clean\s{_SEG}(?:-[a-z]*f|--force\b))"), "destructive git reset/clean"),
    (re.compile(r"(?i)\bgh\s+repo\s+(?:create|delete)\b"), "GitHub repo creation/deletion"),
    (
        re.compile(
            r"(?i)\b(?:openFPGALoader|esptool(?:\.py)?|avrdude|st-flash|iceprog|dfu-util|quartus_pgm)\b(?!(?:\.py)?\s+--?(?:help|version)\b)"
            rf"|\barduino-cli\b{_SEG}\s(?:upload|--upload|-u)\b|\bidf\.py\b{_SEG}\sflash\b|\bpio\b{_SEG}\supload\b"
        ),
        "hardware flash",
    ),
    (re.compile(rf"(?i)\brm\b(?={_SEG}\s(?:-[a-z]*r|--recursive\b))(?={_SEG}\s(?:-[a-z]*f|--force\b))"), "destructive rm -rf"),
    (re.compile(r"(?i)\b(?:Remove-Item|ri|rd|rmdir|del|erase)\b(?=[^|;&]*\s-r)(?=[^|;&]*\s-fo)"), "destructive recursive delete"),
    (re.compile(rf"(?i)\b(?:rd|rmdir|del|erase)\b(?={_SEG}/s\b)(?={_SEG}/q\b)"), "destructive recursive delete"),
    (re.compile(rf"(?i)\bfind\b{_SEG}\s-(?:delete\b|exec\s+rm\b)"), "destructive find delete"),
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
    cmd = str(args.get("CommandLine") or args.get("command") or args.get("Input") or "")
    if not cmd:
        return {}
    for pat, label in ROE_PATTERNS:
        if pat.search(cmd):
            return {
                "decision": "force_ask",
                "reason": f"task-force ROE gate ({label}): irreversible action requires explicit user approval.",
            }
    return {}


def _selftest() -> int:
    t0 = time.perf_counter()
    r_block = handle({"toolCall": {"name": "run_command", "args": {"CommandLine": "git push origin main"}}})
    ms = round((time.perf_counter() - t0) * 1000, 2)
    assert r_block.get("decision") == "force_ask", f"Expected force_ask on git push: {r_block}"
    for cmd in (
        "git commit -m x", 'git -C "/my repo" push', "git --no-pager push", "git --git-dir /r/.git push", "git.exe push",
        "git config --global user.name x", "git config --list && git config user.name x", "git reset --hard HEAD~1", "git clean -fdx",
        "gh repo create x", "openFPGALoader -b tangnano4k -f out.fs", "arduino-cli compile --upload -p COM3", "idf.py -p COM3 flash",
        "rm -rf x", "rm -Rf x", "rm -r -f x", "rm --recursive --force x", "rm x -Recurse -Force", "ri x -r -fo",
        "Remove-Item x `\n -Recurse `\n -Force", "del /s /q x", "rd /s /q x", "find . -name x -delete",
    ):
        assert handle({"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}}).get("decision") == "force_ask", f"Not gated: {cmd!r}"
    assert handle({"toolCall": {"name": "manage_task", "args": {"Action": "send_input", "Input": "git push\n"}}}).get("decision") == "force_ask"
    for cmd in (
        "git status --short", "python -B test.py", "git config --get user.name", "git config --global --list", "git stash push",
        "git log --oneline", "git clean -n", "rm file.txt", "rm -f a.txt; ls -r", "openFPGALoader --version", "esptool.py --help",
    ):
        assert handle({"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}}) == {}, f"False positive: {cmd!r}"
    # Long inputs must stay far below the 5 s hook timeout, because a timed-out hook fails open
    for unit in ("git -C -c ", "git --a=b ", "rm -x ", "ri -r ", "del "):
        t1 = time.perf_counter()
        head, _, rest = unit.partition(" ")
        handle({"toolCall": {"name": "run_command", "args": {"CommandLine": f"{head} " + rest * 2000}}})
        assert time.perf_counter() - t1 < 1.0, f"Slow pattern on repeated {unit!r}"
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
