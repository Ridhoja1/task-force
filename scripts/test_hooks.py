#!/usr/bin/env python3
"""Comprehensive regression suite for bundled hooks (kept outside hooks/ so static scanners audit only runtime hook code)."""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "hooks"))

import bingo_watchdog  # noqa: E402
import ipb_map  # noqa: E402
import roe_gate  # noqa: E402


def test_roe_gate_matrix() -> None:
    blocked_cmds = (
        "git commit -m x",
        'git -C "/my repo" push',
        "git --no-pager push",
        "git --git-dir /r/.git push",
        "git.exe push",
        "git config --global user.name x",
        "git config --list && git config user.name x",
        "git reset --hard HEAD~1",
        "git clean -fdx",
        "gh repo create x",
        "gh repo delete owner/repo",
        "openFPGALoader -b tangnano4k -f out.fs",
        "arduino-cli compile --upload -p COM3",
        "idf.py -p COM3 flash",
        "pio run -t upload",
        "st-flash write app.bin 0x8000000",
        "rm -rf x",
        "rm -Rf x",
        "rm -r -f x",
        "rm --recursive --force x",
        "rm x -Recurse -Force",
        "ri x -r -fo",
        "Remove-Item x `\n -Recurse `\n -Force",
        "del /s /q x",
        "rd /s /q x",
        "find . -name x -delete",
    )
    for cmd in blocked_cmds:
        res = roe_gate.handle({"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}})
        assert res.get("decision") == "force_ask", f"Not gated: {cmd!r} -> {res}"

    assert (
        roe_gate.handle({"toolCall": {"name": "manage_task", "args": {"Action": "send_input", "Input": "git push\n"}}}).get(
            "decision"
        )
        == "force_ask"
    )

    allowed_cmds = (
        "git status --short",
        "python -B test.py",
        "git config --get user.name",
        "git config --global --list",
        "git stash push",
        "git log --oneline",
        "git clean -n",
        "rm file.txt",
        "rm -f a.txt; ls -r",
        "openFPGALoader --version",
        "esptool.py --help",
    )
    for cmd in allowed_cmds:
        res = roe_gate.handle({"toolCall": {"name": "run_command", "args": {"CommandLine": cmd}}})
        assert res == {}, f"False positive: {cmd!r} -> {res}"

    # Anti-ReDoS latency bound (< 1.0 s on 2000 repetitions)
    for unit in ("git -C -c ", "git --a=b ", "rm -x ", "ri -r ", "del "):
        t0 = time.perf_counter()
        head, _, rest = unit.partition(" ")
        roe_gate.handle({"toolCall": {"name": "run_command", "args": {"CommandLine": f"{head} " + rest * 2000}}})
        assert time.perf_counter() - t0 < 1.0, f"Slow pattern on repeated {unit!r}"

    # Fail-closed check: malformed JSON on stdin must return force_ask, never {}
    proc = subprocess.run(
        [sys.executable, "-B", str(ROOT / "hooks" / "roe_gate.py")],
        input="{malformed-json",
        capture_output=True,
        text=True,
        timeout=5,
    )
    assert proc.returncode == 0
    out = json.loads(proc.stdout.strip())
    assert out.get("decision") == "force_ask", f"Expected fail-closed force_ask on malformed stdin, got: {out}"


def main() -> int:
    assert ipb_map._selftest() == 0
    assert bingo_watchdog._selftest() == 0
    assert roe_gate._selftest() == 0
    test_roe_gate_matrix()
    print("test_hooks: PASS (full 27-blocked / 11-allowed ROE matrix + ReDoS + fail-closed + ipb + bingo)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
