#!/usr/bin/env python3
"""PreInvocation hook: deterministic debounced BINGO context watchdog (< 40 ms).

Fast-exits `{}` unless `invocationNum == 0`. Reads only the tail of
`transcriptPath` to inspect latest context usage (`input_tokens + cache_read_tokens`).
Fires at most once per threshold bucket (default >= 120,000 tokens, step 60,000),
recording state in `artifactDirectoryPath/scratch/.tf_bingo_state.json`.

Toggle off via TF_HOOKS=off or TF_HOOK_BINGO=0.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True

DEFAULT_THRESHOLD = 120_000
BUCKET_STEP = 60_000
TAIL_BYTES = 65_536
MAX_TAIL_BYTES = 8_388_608


def _is_disabled() -> bool:
    if os.environ.get("TF_HOOKS", "on").strip().lower() in {"0", "off", "false", "no"}:
        return True
    if os.environ.get("TF_HOOK_BINGO", "1").strip().lower() in {"0", "off", "false", "no"}:
        return True
    return False


def _latest_context_tokens(transcript_path: Path) -> int:
    if not transcript_path.is_file():
        return 0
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
                    return int(ev.get("input_tokens") or 0) + int(ev.get("cache_read_tokens") or 0)
            # One large tool output or response can fill the tail: widen it, up to a cap
            if tail >= size or tail >= MAX_TAIL_BYTES:
                return 0
            tail *= 8
    except OSError:
        return 0


def _threshold() -> int:
    try:
        return int(os.environ.get("TF_BINGO_TOKENS") or DEFAULT_THRESHOLD)
    except ValueError:
        return DEFAULT_THRESHOLD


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
        # Keep only strict int-valued dict entries (sanitized JSON)
        clean = {str(k)[:64]: int(v) for k, v in list(state.items())[-32:]}
        state_path.write_text(json.dumps(clean), encoding="utf-8")
    except OSError:
        pass


def handle(payload: dict[str, object]) -> dict[str, object]:
    if _is_disabled():
        return {}
    # Gate strictly on start of user turn to avoid firing between tool calls
    if int(payload.get("invocationNum") or 0) != 0:
        return {}
    tr_raw = payload.get("transcriptPath")
    cid = str(payload.get("conversationId") or "default")
    art_raw = payload.get("artifactDirectoryPath")
    if not isinstance(tr_raw, str) or not tr_raw.strip():
        return {}

    threshold = _threshold()
    ctx_tok = _latest_context_tokens(Path(tr_raw))
    if ctx_tok < threshold:
        return {}

    bucket = (ctx_tok - threshold) // BUCKET_STEP + 1
    state_path = Path(art_raw) / "scratch" / ".tf_bingo_state.json" if isinstance(art_raw, str) and art_raw.strip() else None
    if state_path is not None:
        state = _read_state(state_path)
        if state.get(cid, 0) >= bucket:
            return {}
        state[cid] = bucket
        _write_state(state_path, state)

    msg = (
        f"BINGO WATCHDOG (auto): context at ~{ctx_tok:,} tok (>= {threshold:,}). "
        "Flush verified deltas & conflicts to findings_ledger.md (juliet) and recommend /compact before next wave."
    )
    return {"injectSteps": [{"systemMessage": {"systemMessage": msg}}]}


def _selftest() -> int:
    with tempfile.TemporaryDirectory(prefix="tf_bingo_test_") as tmp:
        ws = Path(tmp)
        tr = ws / "transcript.jsonl"
        tr.write_text(
            json.dumps({"type": "PLANNER_RESPONSE", "input_tokens": 35000, "cache_read_tokens": 95000}) + "\n",
            encoding="utf-8",
        )
        req = {
            "conversationId": "cid-selftest",
            "invocationNum": 0,
            "transcriptPath": str(tr),
            "artifactDirectoryPath": str(ws),
        }
        t0 = time.perf_counter()
        first = handle(req)
        ms = round((time.perf_counter() - t0) * 1000, 1)
        assert "BINGO WATCHDOG" in first["injectSteps"][0]["systemMessage"]["systemMessage"]
        # Debounce check: second call at same bucket returns {}
        assert handle(req) == {}
        # Non-zero invocationNum fast-exits {}
        assert handle({**req, "invocationNum": 1}) == {}
        # Usage event buried under a tool output larger than the initial tail is still found
        with tr.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"type": "TOOL_RESULT", "content": "z" * (TAIL_BYTES * 2)}) + "\n")
        assert handle({**req, "conversationId": "cid-long-tail"}) != {}
        os.environ["TF_HOOKS"] = "off"
        try:
            assert handle({**req, "conversationId": "cid-off"}) == {}
        finally:
            os.environ.pop("TF_HOOKS", None)
    print(f"bingo_watchdog selftest: PASS ({ms} ms, debounce + toggle ON/OFF ok)")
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
