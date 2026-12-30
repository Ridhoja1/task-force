#!/usr/bin/env python3
"""SessionStart hook: smart-gated zero-LLM IPB workspace terrain map (< 80 ms).

Injects a compact, static workspace inventory once at session startup ONLY when
the workspace benefits from pre-staging (`>= 4` code/data files — matching the
Spawn Gate threshold, `>= 15 KB` total, or existing `graphify-out`/`findings_ledger.md`).
Includes exact file count & byte size (`SCOPE:`) so Spawn Gate never false-spawns
on tiny multi-file workspaces (`< 15 KB`).

Auto-compacts to a 2-line SCOPE+FLAGS header when a sibling `agy-fast` plugin
is co-installed (or `TF_IPB_MODE=compact`) to prevent duplicate SessionStart
directory trees; force full tree via `TF_IPB_MODE=full`.

Toggle off via TF_HOOKS=off or TF_HOOK_IPB=0.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True

BUDGET_CHARS = 1400
MIN_FILES = 4
MIN_BYTES = 15_360
MAX_DEPTH = 3
MAX_FILES = 300
SKIP_DIRS = {
    ".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build",
    "out", "target", ".next", "coverage", ".pytest_cache", "results",
}
CODE_EXTS = {
    ".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".cs",
    ".c", ".h", ".cpp", ".hpp", ".ino", ".v", ".sv", ".vhd", ".vhdl", ".m",
}
DATA_EXTS = {
    ".md", ".csv", ".json", ".yaml", ".yml", ".toml", ".sql",
    ".xlsx", ".docx", ".pptx", ".pdf", ".tex", ".bib", ".step", ".stp", ".dxf",
}
SYM_PATTERNS = {
    ".py": re.compile(r"^(?:async\s+)?(?:def|class)\s+([A-Za-z]\w*)", re.M),
    ".js": re.compile(r"^(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function\*?|class|const)\s+([A-Za-z_$][\w$]*)", re.M),
    ".ts": re.compile(r"^(?:export\s+)?(?:default\s+)?(?:async\s+)?(?:function\*?|class|interface|type|const)\s+([A-Za-z_$][\w$]*)", re.M),
    ".go": re.compile(r"^(?:func\s+(?:\([^)]*\)\s*)?|type\s+)([A-Z]\w*)", re.M),
    ".rs": re.compile(r"^pub\s+(?:async\s+)?(?:fn|struct|enum|trait)\s+(\w+)", re.M),
}


def _is_disabled() -> bool:
    if os.environ.get("TF_HOOKS", "on").strip().lower() in {"0", "off", "false", "no"}:
        return True
    if os.environ.get("TF_HOOK_IPB", "1").strip().lower() in {"0", "off", "false", "no"}:
        return True
    return False


def _is_compact_mode(plugins_parent: Path | None = None) -> bool:
    """Return True when only the 2-line SCOPE+FLAGS header should be emitted.

    Prevents duplicate directory tree injection when a sibling `agy-fast` plugin
    already injects a SessionStart workspace snapshot.
    """
    mode = os.environ.get("TF_IPB_MODE", "auto").strip().lower()
    if mode == "compact":
        return True
    if mode == "full":
        return False
    # Auto-detect sibling plugin without referencing any host config directory literal
    parent = plugins_parent if plugins_parent is not None else Path(__file__).resolve().parents[2]
    sibling_manifest = parent / "agy-fast" / "plugin.json"
    return sibling_manifest.is_file()


def _extract_symbols(path: Path) -> list[str]:
    ext = path.suffix.lower()
    if ext in {".mjs", ".cjs", ".jsx"}:
        ext = ".js"
    elif ext == ".tsx":
        ext = ".ts"
    pat = SYM_PATTERNS.get(ext)
    if pat is None:
        return []
    try:
        with path.open("r", encoding="utf-8", errors="ignore") as f:
            head = f.read(16384)
    except OSError:
        return []
    seen: list[str] = []
    for m in pat.finditer(head):
        name = m.group(1)
        if not name.startswith("_") and name not in seen:
            seen.append(name)
            if len(seen) >= 5:
                break
    return seen


def build_ipb_map(root: Path, *, compact: bool | None = None) -> str:
    if not root.is_dir():
        return ""
    use_compact = _is_compact_mode() if compact is None else compact
    flags: list[str] = []
    if (root / "graphify-out" / "graph.json").is_file():
        flags.append("GRAPHIFY:READY(query_graph first)")
    ledger = root / "findings_ledger.md"
    if ledger.is_file():
        flags.append(f"BINGO_LEDGER:PRESENT({ledger.stat().st_size}B)")

    by_dir: dict[str, list[str]] = {}
    scanned = 0
    matched_files = 0
    total_bytes = 0
    truncated = False
    stack: list[tuple[Path, int]] = [(root, 0)]
    while stack and scanned < MAX_FILES:
        cur, depth = stack.pop()
        try:
            entries = sorted(os.scandir(cur), key=lambda e: e.name)
        except OSError:
            continue
        for ent in entries:
            if ent.name.startswith(".") and ent.name not in {".gitignore"}:
                continue
            if ent.is_dir(follow_symlinks=False):
                if ent.name not in SKIP_DIRS and depth < MAX_DEPTH:
                    stack.append((Path(ent.path), depth + 1))
            elif ent.is_file(follow_symlinks=False):
                scanned += 1
                if scanned > MAX_FILES:
                    truncated = True
                    break
                p = Path(ent.path)
                ext = p.suffix.lower()
                if ext not in CODE_EXTS and ext not in DATA_EXTS:
                    continue
                matched_files += 1
                try:
                    total_bytes += ent.stat(follow_symlinks=False).st_size
                except OSError:
                    pass
                if not use_compact:
                    rel_dir = "." if cur == root else cur.relative_to(root).as_posix()
                    syms = _extract_symbols(p) if ext in CODE_EXTS else []
                    # File names are untrusted: keep them to one short line in the injected system message
                    name = re.sub(r"[^\w.@+\- ]", "?", ent.name)[:60]
                    token = f"{name}({','.join(syms)})" if syms else name
                    by_dir.setdefault(rel_dir, []).append(token)

    truncated = truncated or bool(stack)
    should_inject = bool(flags) or matched_files >= MIN_FILES or total_bytes >= MIN_BYTES
    if not should_inject or (not matched_files and not flags):
        return ""

    size_kb = round(total_bytes / 1024.0, 1)
    size_hint = (
        "small -> HQ direct (0 subagents)"
        if (not truncated) and total_bytes < MIN_BYTES
        else "substantial -> parallel eligible"
    )
    more = "+" if truncated else ""
    if use_compact:
        header = f"IPB SCOPE (compact | {matched_files}{more} files, {size_kb}{more} KB, {size_hint})"
        return f"{header}\nFLAGS: {' | '.join(flags)}" if flags else header

    header = f"IPB TERRAIN MAP (0-LLM SessionStart | SCOPE: {matched_files}{more} files, {size_kb}{more} KB, {size_hint}):"
    lines = [header]
    if flags:
        lines.append("FLAGS: " + " | ".join(flags))
    used = sum(len(x) + 1 for x in lines)
    omitted = 0
    for d in sorted(by_dir):
        row = f"{d}/: " + ", ".join(by_dir[d][:12])
        if len(by_dir[d]) > 12:
            row += f", +{len(by_dir[d]) - 12}"
        if used + len(row) + 1 > BUDGET_CHARS:
            omitted += 1
            continue
        lines.append(row)
        used += len(row) + 1
    if omitted:
        lines.append(f"(+{omitted} dirs omitted)")
    return "\n".join(lines)


def handle(payload: dict[str, object]) -> dict[str, object]:
    if _is_disabled():
        return {}
    cwd_raw = payload.get("cwd")
    if not isinstance(cwd_raw, str) or not cwd_raw.strip():
        ws_list = payload.get("workspacePaths")
        if isinstance(ws_list, list) and ws_list and isinstance(ws_list[0], str):
            cwd_raw = ws_list[0]
        else:
            return {}
    text = build_ipb_map(Path(cwd_raw))
    if not text:
        return {}
    return {"injectSteps": [{"systemMessage": {"systemMessage": text}}]}


def _selftest() -> int:
    prev_mode = os.environ.get("TF_IPB_MODE")
    os.environ["TF_IPB_MODE"] = "full"
    try:
        # 1. Tiny 1-3 file workspace (< 4 files & < 15 KB, no flags) -> skipped ({})
        with tempfile.TemporaryDirectory(prefix="tf_ipb_small_") as tmp:
            ws = Path(tmp)
            for i in range(3):
                (ws / f"f{i}.csv").write_text("a,b\n1,2\n", encoding="utf-8")
            assert handle({"cwd": str(ws)}) == {}, "Expected smart gate to skip <=3 small files"

        # 2. >=4 tiny files -> injected with SCOPE + HQ direct hint (prevents Spawn Gate false fan-out!)
        with tempfile.TemporaryDirectory(prefix="tf_ipb_6small_") as tmp:
            ws = Path(tmp)
            for i in range(6):
                (ws / f"exp_{i}.csv").write_text("a,b\n1,2\n", encoding="utf-8")
            out6 = handle({"cwd": str(ws)})
            msg6 = out6["injectSteps"][0]["systemMessage"]["systemMessage"]
            assert "6 files" in msg6 and "HQ direct (0 subagents)" in msg6

        # 2b. Hardware workspace is mapped, and a capped scan is reported as a lower bound
        with tempfile.TemporaryDirectory(prefix="tf_ipb_hw_") as tmp:
            ws = Path(tmp)
            for i in range(MAX_FILES + 1):
                (ws / f"core_{i}.v").write_text("module m; endmodule\n", encoding="utf-8")
            msg_hw = handle({"cwd": str(ws)})["injectSteps"][0]["systemMessage"]["systemMessage"]
            assert f"SCOPE: {MAX_FILES}+ files" in msg_hw and "substantial -> parallel eligible" in msg_hw

        # 3. Nested + flagged workspace -> full mode + compact co-existence mode + toggle OFF ok
        with tempfile.TemporaryDirectory(prefix="tf_ipb_nested_") as tmp:
            ws = Path(tmp)
            sub = ws / "corpus"
            sub.mkdir()
            for i in range(4):
                (sub / f"w{i}.md").write_text(f"# Wave {i}\n", encoding="utf-8")
            (ws / "upload.py").write_text("def safe_upload_path(base, name):\n    return base\n", encoding="utf-8")
            (ws / "findings_ledger.md").write_text("# Ledger\n", encoding="utf-8")
            t0 = time.perf_counter()
            out = handle({"cwd": str(ws)})
            ms = round((time.perf_counter() - t0) * 1000, 1)
            msg = out["injectSteps"][0]["systemMessage"]["systemMessage"]
            assert "SCOPE:" in msg and "HQ direct" in msg and "safe_upload_path" in msg and "BINGO_LEDGER:PRESENT" in msg
            assert len(msg) <= BUDGET_CHARS + 80
            # Compact mode (agy-fast co-existence): emits <= 2 lines, no duplicate file tree
            compact_msg = build_ipb_map(ws, compact=True)
            assert compact_msg.startswith("IPB SCOPE (compact") and "BINGO_LEDGER:PRESENT" in compact_msg
            assert "safe_upload_path" not in compact_msg and len(compact_msg.splitlines()) <= 2
            os.environ["TF_HOOKS"] = "off"
            try:
                assert handle({"cwd": str(ws)}) == {}
            finally:
                os.environ.pop("TF_HOOKS", None)
    finally:
        if prev_mode is None:
            os.environ.pop("TF_IPB_MODE", None)
        else:
            os.environ["TF_IPB_MODE"] = prev_mode
    print(f"ipb_map selftest: PASS ({ms} ms, smart-gate skip+inject+compact+toggle ok)")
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
