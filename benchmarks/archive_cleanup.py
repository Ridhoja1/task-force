#!/usr/bin/env python3
"""Shared auto-archive + auto-delete helper for task-force benchmark suites.

Appends each completed headless `agy` test session into a single consolidated
Markdown log per version/test-group (`benchmarks/history/<tag>.md`) using a
cross-process lock file, then deletes the temporary `agy` CLI conversation
(plus any recursively spawned subagents) so the CLI history stays clutter-free.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_HISTORY_DIR = REPO_ROOT / "benchmarks" / "history"
BRAIN_DIR = Path.home() / ".gemini" / "antigravity-cli" / "brain"
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
UUID_FIND_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)


def default_archive_tag() -> str:
    """Derive version tag (e.g. 'v0.3' for 0.3.0, 'v0.3.1' for 0.3.1) from plugin.json."""
    env_tag = (os.environ.get("TF_ARCHIVE_TAG") or "").strip()
    if env_tag:
        return re.sub(r"[^a-zA-Z0-9._-]+", "_", env_tag)
    pj = REPO_ROOT / "plugin.json"
    if pj.is_file():
        try:
            ver = str(json.loads(pj.read_text(encoding="utf-8")).get("version") or "").strip()
            parts = ver.split(".")
            if len(parts) >= 3 and parts[2] != "0":
                return f"v{ver}"
            if len(parts) >= 2:
                return f"v{parts[0]}.{parts[1]}"
            if ver:
                return f"v{ver}"
        except (OSError, json.JSONDecodeError):
            pass
    return "latest"


def sanitize_text(text: str) -> str:
    """Strip local user profile / workspace paths (including JSON-escaped backslashes)."""
    home = str(Path.home())
    if home:
        esc_home = re.escape(home).replace(r"\\", r"[\\/]+").replace("/", r"[\\/]+")
        text = re.sub(rf"(?i){esc_home}", "<HOME>", text)
    text = re.sub(r"(?i)[A-Z]:[\\/]+Users[\\/]+[^\\/\s\"'`]+", "<HOME>", text)
    return text


def compact_prompt(raw: str) -> str:
    """Keep the user task prompt while dropping repeated injected SKILL/AGENTS walls."""
    m = re.search(r"<USER_REQUEST>\s*(.*?)\s*</USER_REQUEST>", raw, re.DOTALL)
    if m:
        return m.group(1).strip()
    m2 = re.search(r"\nUSER TASK:\s*\n(.*)", raw, re.DOTALL)
    if m2:
        header = raw.splitlines()[0].strip() if raw.splitlines() else ""
        return f"[{header}]\n{m2.group(1).strip()}"
    return raw.strip()


def collect_recursive_cids(root_cid: str) -> list[str]:
    """Return [root_cid, ...child_subagent_cids] discovered via transcript.jsonl."""
    if not root_cid or not UUID_RE.match(root_cid):
        return []
    visited: set[str] = set()
    ordered: list[str] = []
    queue = [root_cid]
    while queue:
        cid = queue.pop(0)
        if cid in visited or not UUID_RE.match(cid):
            continue
        visited.add(cid)
        ordered.append(cid)
        logp = BRAIN_DIR / cid / ".system_generated" / "logs" / "transcript.jsonl"
        if not logp.is_file():
            continue
        raw = logp.read_text(encoding="utf-8", errors="ignore")
        if "invoke_subagent" in raw or "conversationId" in raw:
            for found in UUID_FIND_RE.findall(raw):
                if found not in visited and (BRAIN_DIR / found / ".system_generated" / "logs" / "transcript.jsonl").is_file():
                    queue.append(found)
    return ordered


def extract_transcript_summary(cid: str) -> dict[str, Any]:
    """Read prompt, tool calls, response, model, and tokens from transcript.jsonl."""
    logp = BRAIN_DIR / cid / ".system_generated" / "logs" / "transcript.jsonl"
    result: dict[str, Any] = {
        "model": "",
        "prompt": "",
        "response": "",
        "tools": [],
        "in_tok": 0,
        "cache_tok": 0,
        "out_tok": 0,
    }
    if not logp.is_file():
        return result
    prompts: list[str] = []
    responses: list[str] = []
    tools: list[str] = []
    for line in logp.read_text(encoding="utf-8", errors="ignore").splitlines():
        if not line.strip():
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        et = ev.get("type", "")
        if et == "USER_INPUT":
            txt = ev.get("content") or ev.get("text") or ""
            if txt:
                prompts.append(str(txt))
        elif et == "PLANNER_RESPONSE":
            if ev.get("model") and not result["model"]:
                result["model"] = str(ev.get("model"))
            result["in_tok"] += int(ev.get("input_tokens") or 0)
            result["cache_tok"] += int(ev.get("cache_read_tokens") or 0)
            result["out_tok"] += int(ev.get("output_tokens") or 0)
            txt = ev.get("content") or ev.get("response") or ""
            if txt:
                responses.append(str(txt))
            for tc in ev.get("tool_calls") or []:
                if isinstance(tc, dict):
                    name = tc.get("name") or tc.get("tool") or "?"
                    args_str = json.dumps(tc.get("args", tc.get("arguments", "")), ensure_ascii=False)
                    tools.append(f"{name}({args_str[:160]})")
                else:
                    tools.append(str(tc)[:160])
    result["prompt"] = "\n\n---\n\n".join(prompts)
    result["response"] = "\n\n---\n\n".join(responses)
    result["tools"] = tools
    return result


class _FileLock:
    """Minimal cross-process lock file (zero third-party deps)."""

    def __init__(self, lock_path: Path, timeout_s: float = 15.0) -> None:
        self.lock_path = lock_path
        self.timeout_s = timeout_s
        self.fd: int | None = None

    def __enter__(self) -> "_FileLock":
        deadline = time.monotonic() + self.timeout_s
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        while True:
            try:
                self.fd = os.open(str(self.lock_path), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(self.fd, str(os.getpid()).encode("ascii"))
                return self
            except FileExistsError:
                # Clear stale lock older than 60s
                try:
                    if time.time() - self.lock_path.stat().st_mtime > 60:
                        self.lock_path.unlink(missing_ok=True)
                        continue
                except OSError:
                    pass
                if time.monotonic() >= deadline:
                    raise TimeoutError(f"Timed out waiting for lock: {self.lock_path}")
                time.sleep(0.05)

    def __exit__(self, *_: object) -> None:
        if self.fd is not None:
            try:
                os.close(self.fd)
            except OSError:
                pass
            self.fd = None
        try:
            self.lock_path.unlink(missing_ok=True)
        except OSError:
            pass


def _update_index(history_dir: Path, tag: str) -> None:
    idx_path = history_dir / "INDEX.md"
    target_path = history_dir / f"{tag}.md"
    if not target_path.is_file():
        return
    link_token = f"[{tag}.md](./{tag}.md)"
    if not idx_path.is_file():
        idx_path.write_text(
            "# `task-force:spec-ops` Benchmark History Index\n\n"
            "Consolidated archive: **1 Markdown file per version/test-group** "
            "(temp `agy` CLI test sessions are auto-deleted after archiving).\n\n"
            "| Tag | Description | Sessions | Time Range | Size | File |\n"
            "| :--- | :--- | ---: | :--- | ---: | :--- |\n",
            encoding="utf-8",
        )
    content = idx_path.read_text(encoding="utf-8")
    if link_token not in content:
        ts = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
        row = f"| `{tag}` | Automated benchmark archive (`{tag}`) | `auto` | `{ts}` | `{target_path.stat().st_size:,} B` | {link_token} |\n"
        idx_path.write_text(content.rstrip("\n") + "\n" + row, encoding="utf-8")


def append_consolidated_archive(
    tag: str,
    entry: dict[str, Any],
    history_dir: Path = DEFAULT_HISTORY_DIR,
) -> Path:
    """Append a single test run block to `benchmarks/history/<tag>.md` safely."""
    safe_tag = re.sub(r"[^a-zA-Z0-9._-]+", "_", tag).strip("_") or "latest"
    history_dir.mkdir(parents=True, exist_ok=True)
    target = history_dir / f"{safe_tag}.md"
    lock_path = history_dir / f".{safe_tag}.lock"

    cid = str(entry.get("conversation_id") or "")
    ts = str(entry.get("timestamp") or dt.datetime.now().strftime("%Y-%m-%d %H:%M"))
    suite = str(entry.get("suite") or "benchmark")
    task = sanitize_text(str(entry.get("task") or "task"))
    arm = sanitize_text(str(entry.get("arm") or "arm"))
    verdict = sanitize_text(str(entry.get("verdict") or "recorded"))
    model = str(entry.get("model") or "CLI default")
    latency_s = entry.get("duration_s", "n/a")
    in_tok = int(entry.get("input_tokens") or 0)
    cache_tok = int(entry.get("cache_read_tokens") or 0)
    out_tok = int(entry.get("output_tokens") or 0)
    prompt_txt = sanitize_text(compact_prompt(str(entry.get("prompt") or "")))
    resp_txt = sanitize_text(str(entry.get("response") or "")).strip()
    tools = [sanitize_text(str(t)) for t in (entry.get("tools") or [])]

    short_id = cid[:8] if cid else "no-cid"
    summary_hdr = f"[{suite}] {task} | {arm} | {verdict[:50]} ({short_id})"
    block_lines = [
        "<details>",
        f"<summary><strong>{summary_hdr}</strong></summary>",
        "",
        f"- **ID:** `{cid or 'n/a'}` | **Time:** `{ts}` | **Model:** `{model}`",
        f"- **Verdict:** `{verdict}` | **Latency:** `{latency_s}s` | **Tokens (in/cache/out):** `{in_tok} / {cache_tok} / {out_tok}`",
    ]
    if entry.get("parent_cid"):
        block_lines.append(f"- **Parent ID:** `{entry['parent_cid']}`")
    if entry.get("subagents"):
        block_lines.append(f"- **Subagents Spawned:** `{entry['subagents']}`")
    if entry.get("thinking_tokens") is not None or entry.get("cache_hit_pct") is not None:
        tk = entry.get("thinking_tokens", 0)
        ch = entry.get("cache_hit_pct", "n/a")
        p50 = entry.get("turn_latency_p50_s", "n/a")
        p95 = entry.get("turn_latency_p95_s", "n/a")
        rr = entry.get("reread_waste", 0)
        block_lines.append(
            f"- **Telemetry:** `think~={tk} tok` | `cache_hit={ch}%` | `turn_p50/p95={p50}s/{p95}s` | `reread_waste={rr}`"
        )
    if entry.get("detail"):
        block_lines.append(f"- **Grader Detail:** `{sanitize_text(str(entry['detail']))}`")
    block_lines.extend([
        "",
        "**Task Prompt:**",
        "```text",
        prompt_txt or "(empty)",
        "```",
    ])
    if tools:
        block_lines.append("")
        block_lines.append("**Tool Calls:**")
        for t in tools:
            block_lines.append(f"- `{t}`")
    block_lines.extend([
        "",
        "**Assistant Response:**",
        "",
        resp_txt or "(no final text response)",
        "",
        "</details>",
        "",
    ])
    block = "\n".join(block_lines)

    with _FileLock(lock_path):
        if not target.is_file():
            header = (
                f"# `task-force:spec-ops` Test History — `{safe_tag}`\n\n"
                f"- **Group:** Consolidated automated test archive (`{safe_tag}`)\n"
                "- **Policy:** 1 consolidated Markdown file per version/test-group; temporary `agy` CLI test conversations auto-deleted after archiving.\n\n"
                "## Session Transcripts\n\n"
            )
            target.write_text(header + block, encoding="utf-8")
        else:
            existing = target.read_text(encoding="utf-8")
            target.write_text(existing.rstrip("\n") + "\n\n" + block, encoding="utf-8")
        _update_index(history_dir, safe_tag)
    return target


def clean_test_conversations(cids: list[str], *, dry_run: bool = False) -> list[str]:
    """Safely delete recorded test conversation IDs (+ spawned subagents) from agy CLI."""
    active_cid = (os.environ.get("ANTIGRAVITY_CONVERSATION_ID") or "").strip().lower()
    expanded: list[str] = []
    seen: set[str] = set()
    for raw_cid in cids:
        cleaned_raw = str(raw_cid or "").strip()
        if not cleaned_raw or cleaned_raw.lower() == active_cid:
            continue
        for cid in collect_recursive_cids(cleaned_raw):
            low = cid.lower()
            if low == active_cid or low in seen:
                continue
            seen.add(low)
            expanded.append(cid)

    if not expanded:
        return []

    cmd = ["agy", "conversations", "clean", "--dry-run" if dry_run else "--yes", *expanded]
    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"agy conversations clean failed: {(proc.stderr or proc.stdout).strip()[:300]}")
    return expanded


def archive_and_clean_session(
    cid: str,
    tag: str,
    entry: dict[str, Any],
    *,
    history_dir: Path = DEFAULT_HISTORY_DIR,
    auto_clean: bool = True,
) -> dict[str, Any]:
    """Archive root session (+ any spawned subagents) into `<tag>.md`, then delete from agy CLI."""
    all_cids = collect_recursive_cids(cid) if cid else []
    tr = extract_transcript_summary(cid) if cid else {}

    merged = dict(entry)
    merged["conversation_id"] = cid
    if not merged.get("model") and tr.get("model"):
        merged["model"] = tr["model"]
    if not merged.get("prompt") and tr.get("prompt"):
        merged["prompt"] = tr["prompt"]
    if not merged.get("response") and tr.get("response"):
        merged["response"] = tr["response"]
    if not merged.get("tools") and tr.get("tools"):
        merged["tools"] = tr["tools"]
    if merged.get("input_tokens") is None:
        merged["input_tokens"] = tr.get("in_tok", 0)
    if merged.get("cache_read_tokens") is None:
        merged["cache_read_tokens"] = tr.get("cache_tok", 0)
    if merged.get("output_tokens") is None:
        merged["output_tokens"] = tr.get("out_tok", 0)

    out_path = append_consolidated_archive(tag, merged, history_dir=history_dir)

    # Archive any spawned child subagents into the same consolidated file
    for idx, child_cid in enumerate(all_cids[1:], 1):
        ctr = extract_transcript_summary(child_cid)
        append_consolidated_archive(
            tag,
            {
                "conversation_id": child_cid,
                "parent_cid": cid,
                "suite": f"{entry.get('suite', 'benchmark')}_subagent",
                "task": f"{entry.get('task', 'task')}_sub{idx}",
                "arm": f"{entry.get('arm', 'arm')}_subagent",
                "verdict": f"spawned by {cid[:8]}",
                "model": ctr.get("model") or "CLI default",
                "input_tokens": ctr.get("in_tok", 0),
                "cache_read_tokens": ctr.get("cache_tok", 0),
                "output_tokens": ctr.get("out_tok", 0),
                "prompt": ctr.get("prompt", ""),
                "tools": ctr.get("tools", []),
                "response": ctr.get("response", ""),
            },
            history_dir=history_dir,
        )

    cleaned: list[str] = []
    if auto_clean and all_cids:
        cleaned = clean_test_conversations(all_cids)
    return {"archive_path": str(out_path), "cleaned_cids": cleaned}


def _selftest() -> int:
    # 1. Sanitization check
    s = sanitize_text(r'Path: C:\Users\alice\secret and "C:\\Users\\bob\\file.py"')
    assert "alice" not in s and "bob" not in s and "<HOME>" in s, f"sanitize failed: {s}"

    # 2. Compact prompt check
    cp = compact_prompt("<USER_REQUEST>\nFix bug X\n</USER_REQUEST>\n<SKILL>huge wall</SKILL>")
    assert cp == "Fix bug X", f"compact_prompt failed: {cp!r}"

    # 3. Consolidated archive write + index update in temp dir
    with tempfile.TemporaryDirectory(prefix="tf_archive_test_") as tmp:
        hdir = Path(tmp)
        p1 = append_consolidated_archive(
            "v0.9",
            {
                "conversation_id": "11111111-2222-3333-4444-555555555555",
                "suite": "option1_agentic",
                "task": "t1_demo",
                "arm": "spec-ops",
                "verdict": "PASS",
                "duration_s": 12.3,
                "input_tokens": 1000,
                "cache_read_tokens": 500,
                "output_tokens": 200,
                "prompt": "Test prompt",
                "response": "BLUF: GREEN",
            },
            history_dir=hdir,
        )
        p2 = append_consolidated_archive(
            "v0.9",
            {
                "conversation_id": "22222222-2222-3333-4444-555555555555",
                "suite": "option2_promptfoo",
                "task": "t2_demo",
                "arm": "baseline",
                "verdict": "PASS",
                "prompt": "Test prompt 2",
                "response": "Done",
            },
            history_dir=hdir,
        )
        assert p1 == p2 and p1.name == "v0.9.md"
        txt = p1.read_text(encoding="utf-8")
        assert txt.count("<details>") == 2
        assert (hdir / "INDEX.md").is_file() and "[v0.9.md](./v0.9.md)" in (hdir / "INDEX.md").read_text(encoding="utf-8")

    # 4. Active-session deletion guard check
    active = os.environ.get("ANTIGRAVITY_CONVERSATION_ID") or "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
    old_env = os.environ.get("ANTIGRAVITY_CONVERSATION_ID")
    try:
        os.environ["ANTIGRAVITY_CONVERSATION_ID"] = active
        deleted = clean_test_conversations([active], dry_run=True)
        assert deleted == [], f"Active CID guard failed: {deleted}"
    finally:
        if old_env is None:
            os.environ.pop("ANTIGRAVITY_CONVERSATION_ID", None)
        else:
            os.environ["ANTIGRAVITY_CONVERSATION_ID"] = old_env

    print("archive_cleanup selftest: PASS")
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        raise SystemExit(_selftest())
    print(f"archive_cleanup helper ready (default tag: {default_archive_tag()})")
