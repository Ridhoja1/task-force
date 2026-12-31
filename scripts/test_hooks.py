#!/usr/bin/env python3
"""Comprehensive regression suite for bundled hooks (kept outside hooks/ so static scanners audit only runtime hook code)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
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


def test_v034_hook_extensions() -> None:
    # 1. ipb_map sibling agy-fast auto-compact detection + TF_IPB_MODE override
    with tempfile.TemporaryDirectory(prefix="tf_sib_") as tmp:
        root = Path(tmp)
        assert ipb_map._is_compact_mode(plugins_parent=root) is False
        (root / "agy-fast").mkdir()
        (root / "agy-fast" / "plugin.json").write_text('{"name":"agy-fast"}', encoding="utf-8")
        assert ipb_map._is_compact_mode(plugins_parent=root) is True
        os.environ["TF_IPB_MODE"] = "full"
        try:
            assert ipb_map._is_compact_mode(plugins_parent=root) is False
        finally:
            os.environ.pop("TF_IPB_MODE", None)

    # 2. bingo_watchdog cold-cache TTL guard (>= 240s idle at >= 40k tokens) + per-gap re-fire
    with tempfile.TemporaryDirectory(prefix="tf_ttl_") as tmp:
        ws = Path(tmp)
        tr = ws / "transcript.jsonl"
        old1 = (datetime.now(timezone.utc) - timedelta(seconds=620)).isoformat()
        tr.write_text(
            json.dumps({"type": "PLANNER_RESPONSE", "created_at": old1, "input_tokens": 10000, "cache_read_tokens": 45000}) + "\n",
            encoding="utf-8",
        )
        req = {"conversationId": "cid-ttl", "invocationNum": 0, "transcriptPath": str(tr), "artifactDirectoryPath": str(ws)}
        out = bingo_watchdog.handle(req)
        msg = out["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert "CACHE-TTL" in msg and "180" in msg
        assert bingo_watchdog.handle(req) == {}, "CACHE-TTL notice must debounce on same idle gap"
        # A later turn followed by a NEW >=240s idle gap must fire again
        old2 = (datetime.now(timezone.utc) - timedelta(seconds=300)).isoformat()
        with tr.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "PLANNER_RESPONSE", "created_at": old2, "input_tokens": 12000, "cache_read_tokens": 46000}) + "\n")
        out2 = bingo_watchdog.handle(req)
        assert "CACHE-TTL" in out2["injectSteps"][0]["systemMessage"]["systemMessage"], "CACHE-TTL must re-fire on new idle gap"

    # 3. Real Antigravity transcript schema for WINCHESTER (GENERIC Command exited with code N + status ERROR + ERROR_MESSAGE)
    with tempfile.TemporaryDirectory(prefix="tf_win_real_") as tmp:
        ws = Path(tmp)
        tr = ws / "transcript.jsonl"
        lines = [
            json.dumps({"type": "USER_INPUT", "step_index": 1, "content": "fix bug"}),
            json.dumps({"type": "GENERIC", "step_index": 2, "status": "DONE", "content": "Command exited with code 1.\nAssertionError"}),
            json.dumps({"type": "GENERIC", "step_index": 3, "status": "RUNNING", "content": "Tool is running as a background task"}),
            json.dumps({"type": "GENERIC", "step_index": 4, "status": "ERROR", "content": "Encountered error in step execution"}),
            json.dumps({"type": "ERROR_MESSAGE", "step_index": 5, "status": "DONE", "error": "apply_edits verify failed"}),
        ]
        tr.write_text("\n".join(lines) + "\n", encoding="utf-8")
        req = {"conversationId": "cid-real-win", "invocationNum": 3, "transcriptPath": str(tr), "artifactDirectoryPath": str(ws)}
        w_out = bingo_watchdog.handle(req)
        assert "WINCHESTER WATCHDOG" in w_out["injectSteps"][0]["systemMessage"]["systemMessage"]
        # Successful exit code 0 resets the streak
        with tr.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "GENERIC", "step_index": 6, "status": "DONE", "content": "Command exited with code 0.\nOK"}) + "\n")
        assert bingo_watchdog.handle({**req, "invocationNum": 4}) == {}


def main() -> int:
    assert ipb_map._selftest() == 0
    assert bingo_watchdog._selftest() == 0
    assert roe_gate._selftest() == 0
    test_roe_gate_matrix()
    test_v034_hook_extensions()
    print("test_hooks: PASS (27-blocked / 11-allowed ROE + ReDoS + fail-closed + ipb compact + JOKER/BINGO/WINCHESTER/TTL)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
