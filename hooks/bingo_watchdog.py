#!/usr/bin/env python3
"""PreInvocation hook: unified zero-LLM C2 watchdog (< 40 ms, 0 extra hook processes).

Consolidates three deterministic protections in one fast PreInvocation check:
1. 2-Stage Fuel Gate (`invocationNum == 0`):
   - JOKER (default >= 85,000 tok): amber warning to finish current atomic step & stop new branches.
   - BINGO (default >= 120,000 tok, step 60,000): flush findings_ledger.md & /compact.
2. Automatic WINCHESTER Loop Breaker (`invocationNum >= 3`):
   - Scans tail of transcriptPath; if >= 3 consecutive tool results since the last user turn
     failed (non-zero exit_code or non-empty error), injects a debounced WINCHESTER abort/pivot alert.
3. Cold-Cache TTL Awareness (`invocationNum == 0`, >= 40,000 tok & idle >= 240s):
   - Emits a 1-time cache-keepalive reminder (`NotificationTimeoutSeconds: 180`).

Toggle off via TF_HOOKS=off or TF_HOOK_BINGO=0 (disable loop breaker via TF_HOOK_WINCHESTER=0).
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True

NONZERO_EXIT_RE = re.compile(r"Command exited with code ([1-9]\d*)\.|\[VERIFY FAIL \(exit [1-9]\d*\)\]")

DEFAULT_JOKER = 85_000
DEFAULT_THRESHOLD = 120_000
BUCKET_STEP = 60_000
DEFAULT_WINCHESTER_STREAK = 3
COLD_CACHE_SECONDS = 240
COLD_CACHE_MIN_TOKENS = 40_000
TAIL_BYTES = 65_536
MAX_TAIL_BYTES = 8_388_608


def _is_disabled() -> bool:
    if os.environ.get("TF_HOOKS", "on").strip().lower() in {"0", "off", "false", "no"}:
        return True
    if os.environ.get("TF_HOOK_BINGO", "1").strip().lower() in {"0", "off", "false", "no"}:
        return True
    return False


def _winchester_enabled() -> bool:
    return os.environ.get("TF_HOOK_WINCHESTER", "1").strip().lower() not in {"0", "off", "false", "no"}


def _int_env(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name) or default)
    except ValueError:
        return default


def _parse_iso_ts(raw: object) -> float | None:
    if not isinstance(raw, str) or not raw.strip():
        return None
    try:
        dt = datetime.fromisoformat(raw.strip().replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.timestamp()
    except ValueError:
        return None


def _latest_planner_usage(transcript_path: Path) -> tuple[int, float | None]:
    """Return (context_tokens, created_at_epoch) from the latest PLANNER_RESPONSE."""
    if not transcript_path.is_file():
        return 0, None
    try:
        size = transcript_path.stat().st_size
        tail = TAIL_BYTES
        while True:
            with transcript_path.open("rb") as f:
                f.seek(max(0, size - tail))
                chunk = f.read().decode("utf-8", errors="ignore")
            for line in reversed(chunk.split("\n")):
                if "PLANNER_RESPONSE" not in line:
                    continue
                try:
                    ev = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if ev.get("type") == "PLANNER_RESPONSE":
                    tok = int(ev.get("input_tokens") or 0) + int(ev.get("cache_read_tokens") or 0)
                    return tok, _parse_iso_ts(ev.get("created_at"))
            if tail >= size or tail >= MAX_TAIL_BYTES:
                return 0, None
            tail *= 8
    except OSError:
        return 0, None


def _trailing_tool_error_streak(transcript_path: Path) -> tuple[int, int]:
    """Count consecutive failing tool steps since the last user turn or successful tool call.

    Returns (consecutive_error_count, latest_step_marker).
    """
    if not transcript_path.is_file():
        return 0, 0
    try:
        size = transcript_path.stat().st_size
        with transcript_path.open("rb") as f:
            f.seek(max(0, size - TAIL_BYTES))
            chunk = f.read().decode("utf-8", errors="ignore")
    except OSError:
        return 0, 0

    streak = 0
    latest_marker = 0
    for idx, line in enumerate(reversed(chunk.split("\n"))):
        s = line.strip()
        if not s or not s.startswith("{"):
            continue
        try:
            ev = json.loads(s)
        except json.JSONDecodeError:
            continue
        if not isinstance(ev, dict):
            continue
        ev_type = str(ev.get("type") or "")
        if ev_type in {"USER_INPUT", "CHECKPOINT"} or ev.get("source") == "USER_EXPLICIT":
            break
        if ev_type in {"PLANNER_RESPONSE", "SYSTEM_MESSAGE"}:
            continue
        status_u = str(ev.get("status") or "").upper()
        if status_u == "RUNNING":
            continue
        has_exit = "exit_code" in ev and ev.get("exit_code") is not None
        has_err_field = "error" in ev and bool(str(ev.get("error") or "").strip())
        is_tool_event = (
            ev_type in {"GENERIC", "ERROR_MESSAGE", "TOOL_RESULT", "RUN_COMMAND", "COMMAND_RESULT"}
            or has_exit
            or has_err_field
        )
        if not is_tool_event:
            continue
        content_head = str(ev.get("content") or "")[:400]
        failed = (
            ev_type == "ERROR_MESSAGE"
            or status_u == "ERROR"
            or has_err_field
            or (has_exit and int(ev.get("exit_code") or 0) != 0)
            or bool(NONZERO_EXIT_RE.search(content_head))
        )
        if failed:
            if streak == 0:
                latest_marker = int(ev.get("step_index") or size or (idx + 1))
            streak += 1
        else:
            break
    return streak, latest_marker


def _read_state(state_path: Path) -> dict[str, int]:
    if not state_path.is_file():
        return {}
    try:
        raw = json.loads(state_path.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            return {str(k): int(v) for k, v in raw.items() if isinstance(v, (int, float))}
    except (OSError, ValueError, json.JSONDecodeError):
        pass
    return {}


def _write_state(state_path: Path, state: dict[str, int]) -> None:
    try:
        state_path.parent.mkdir(parents=True, exist_ok=True)
        clean = {str(k)[:64]: int(v) for k, v in list(state.items())[-48:]}
        state_path.write_text(json.dumps(clean), encoding="utf-8")
    except OSError:
        pass


def handle(payload: dict[str, object]) -> dict[str, object]:
    if _is_disabled():
        return {}
    tr_raw = payload.get("transcriptPath")
    if not isinstance(tr_raw, str) or not tr_raw.strip():
        return {}
    tr_path = Path(tr_raw)
    cid = str(payload.get("conversationId") or "default")
    art_raw = payload.get("artifactDirectoryPath")
    state_path = Path(art_raw) / "scratch" / ".tf_bingo_state.json" if isinstance(art_raw, str) and art_raw.strip() else None
    inv_num = int(payload.get("invocationNum") or 0)

    # Path A: Mid-turn WINCHESTER 3-consecutive-error circuit breaker (inv_num >= 3)
    if inv_num != 0:
        min_streak = max(2, _int_env("TF_WINCHESTER_STREAK", DEFAULT_WINCHESTER_STREAK))
        if inv_num < min_streak or not _winchester_enabled():
            return {}
        streak, marker = _trailing_tool_error_streak(tr_path)
        if streak < min_streak:
            return {}
        win_key = f"{cid}:win"
        if state_path is not None:
            state = _read_state(state_path)
            if state.get(win_key, 0) >= marker:
                return {}
            state[win_key] = marker
            _write_state(state_path, state)
        msg = (
            f"WINCHESTER WATCHDOG (auto): {streak} consecutive tool errors detected. "
            "ABORT current retry approach, emit BRAA root cause (FILE:LINE | SYMBOL | FAULT | FIX), and pivot or escalate FFIR."
        )
        return {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}

    # Path B: Start-of-turn 2-stage JOKER -> BINGO fuel gate + cold-cache TTL guard
    threshold = _int_env("TF_BINGO_TOKENS", DEFAULT_THRESHOLD)
    joker = min(_int_env("TF_JOKER_TOKENS", DEFAULT_JOKER), max(1, threshold - 1))
    ctx_tok, last_ts = _latest_planner_usage(tr_path)
    state = _read_state(state_path) if state_path is not None else {}
    state_dirty = False
    notices: list[str] = []

    if ctx_tok >= threshold:
        bucket = (ctx_tok - threshold) // BUCKET_STEP + 1
        if state.get(cid, 0) < bucket:
            state[cid] = bucket
            state[f"{cid}:joker"] = 1
            state_dirty = True
            notices.append(
                f"BINGO WATCHDOG (auto): context at ~{ctx_tok:,} tok (>= {threshold:,}). "
                "Flush verified deltas & conflicts to findings_ledger.md (juliet) and recommend /compact before next wave."
            )
    elif ctx_tok >= joker:
        joker_key = f"{cid}:joker"
        if state.get(joker_key, 0) < 1:
            state[joker_key] = 1
            state_dirty = True
            notices.append(
                f"JOKER WATCHDOG (auto): context at ~{ctx_tok:,} tok (>= {joker:,}, BINGO at {threshold:,}). "
                "Finish current atomic step, stop opening new exploration branches, and prepare findings_ledger.md delta."
            )

    if ctx_tok >= COLD_CACHE_MIN_TOKENS and last_ts is not None:
        idle_s = time.time() - last_ts
        ttl_key = f"{cid}:ttl"
        last_ts_int = int(last_ts)
        if idle_s >= COLD_CACHE_SECONDS and state.get(ttl_key, 0) < last_ts_int:
            state[ttl_key] = last_ts_int
            state_dirty = True
            notices.append(
                f"CACHE-TTL ({int(idle_s)}s idle): prompt cache likely cold; set NotificationTimeoutSeconds: 180 on finite >2-3m commands."
            )

    if state_dirty and state_path is not None:
        _write_state(state_path, state)
    if not notices:
        return {}
    return {"injectSteps": [{"systemMessage": {"systemMessage": "\n".join(notices)}}]}


def _selftest() -> int:
    with tempfile.TemporaryDirectory(prefix="tf_bingo_test_") as tmp:
        ws = Path(tmp)
        tr = ws / "transcript.jsonl"
        now_iso = datetime.now(timezone.utc).isoformat()
        # 1. JOKER fires once at 90k (< 120k), then debounces
        tr.write_text(
            json.dumps({"type": "PLANNER_RESPONSE", "created_at": now_iso, "input_tokens": 20000, "cache_read_tokens": 70000}) + "\n",
            encoding="utf-8",
        )
        req = {
            "conversationId": "cid-selftest",
            "invocationNum": 0,
            "transcriptPath": str(tr),
            "artifactDirectoryPath": str(ws),
        }
        t0 = time.perf_counter()
        joker_res = handle(req)
        ms = round((time.perf_counter() - t0) * 1000, 1)
        assert "JOKER WATCHDOG" in joker_res["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert handle(req) == {}, "JOKER must debounce"

        # 2. BINGO escalates cleanly at 130k, then debounces
        with tr.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "PLANNER_RESPONSE", "created_at": now_iso, "input_tokens": 35000, "cache_read_tokens": 95000}) + "\n")
        bingo_res = handle(req)
        assert "BINGO WATCHDOG" in bingo_res["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert handle(req) == {}, "BINGO must debounce"

        # 3. Non-zero invocationNum without 3-error streak fast-exits {}
        assert handle({**req, "invocationNum": 1}) == {}
        assert handle({**req, "invocationNum": 3}) == {}

        # 4. WINCHESTER fires at 3 consecutive tool errors, debounces, and resets after a success
        with tr.open("a", encoding="utf-8") as f:
            for s in (101, 102, 103):
                f.write(json.dumps({"type": "GENERIC", "step_index": s, "exit_code": 1, "error": "exit status 1"}) + "\n")
        win_res = handle({**req, "invocationNum": 3})
        assert "WINCHESTER WATCHDOG" in win_res["injectSteps"][0]["systemMessage"]["systemMessage"]
        assert handle({**req, "invocationNum": 4}) == {}, "WINCHESTER must debounce on same streak"
        with tr.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "GENERIC", "step_index": 104, "exit_code": 0}) + "\n")
        assert handle({**req, "invocationNum": 5}) == {}, "WINCHESTER must reset after exit_code=0"

        # 5. Usage event buried under a large tool output is still found + toggle OFF ok
        with tr.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "TOOL_RESULT", "content": "z" * (TAIL_BYTES * 2)}) + "\n")
        assert handle({**req, "conversationId": "cid-long-tail"}) != {}
        os.environ["TF_HOOKS"] = "off"
        try:
            assert handle({**req, "conversationId": "cid-off"}) == {}
        finally:
            os.environ.pop("TF_HOOKS", None)
    print(f"bingo_watchdog selftest: PASS ({ms} ms, JOKER->BINGO + WINCHESTER + debounce + toggle ok)")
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
