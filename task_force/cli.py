#!/usr/bin/env python3
"""Zero-dependency Python CLI entry point for task-force-c2."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from . import __version__, build_ipb_map, check_roe, sanitize_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="task-force-c2",
        description="Zero-dependency CLI for task-force (spec-ops C2 guardrails & IPB utilities)",
    )
    parser.add_argument("--version", action="version", version=f"task-force-c2 {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_roe = sub.add_parser("check-roe", help="Evaluate a shell command against hooks/roe_gate.py")
    p_roe.add_argument("command", help="Shell command line string to evaluate")

    p_ipb = sub.add_parser("ipb", help="Generate zero-LLM IPB scope map for a directory")
    p_ipb.add_argument("path", nargs="?", default=".", help="Workspace directory (default: .)")
    p_ipb.add_argument("--compact", action="store_true", help="Force 2-line compact scope header")
    p_ipb.add_argument("--full", action="store_true", help="Force full terrain map")

    p_san = sub.add_parser("sanitize", help="Inspect or strip zero-width tracking chars from a text file")
    p_san.add_argument("file", help="Path to UTF-8 text or Markdown file")
    p_san.add_argument("--in-place", action="store_true", help="Write sanitized text back to file")

    sub.add_parser("status", help="Show bundled plugin version and SDK health")

    args = parser.parse_args(argv)

    if args.cmd == "status":
        print(json.dumps({"package": "task-force-c2", "version": __version__, "dependencies": 0}, indent=2))
        return 0

    if args.cmd == "check-roe":
        res = check_roe(args.command)
        print(json.dumps(res, indent=2))
        return 2 if res.get("decision") == "force_ask" else 0

    if args.cmd == "ipb":
        compact_arg: bool | None = True if args.compact else (False if args.full else None)
        out = build_ipb_map(Path(args.path).resolve(), compact=compact_arg)
        print(out or "(smart-gated: <=3 small files and <15 KB; HQ direct)")
        return 0

    if args.cmd == "sanitize":
        p = Path(args.file)
        cleaned, counts = sanitize_text(p.read_text(encoding="utf-8"))
        if args.in_place:
            p.write_text(cleaned, encoding="utf-8")
        print(json.dumps({"file": str(p), "modified": bool(args.in_place), "counts": counts}, indent=2))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
