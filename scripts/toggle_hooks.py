#!/usr/bin/env python3
"""Toggle task-force hooks.json enabled flags cleanly (all or per-hook).

Usage:
  python -B scripts/toggle_hooks.py status
  python -B scripts/toggle_hooks.py off
  python -B scripts/toggle_hooks.py on
  python -B scripts/toggle_hooks.py off --only roe-gate
  python -B scripts/toggle_hooks.py off --installed   # the copy `agy` actually loads
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

DEFAULT_HOOKS = Path(__file__).resolve().parent.parent / "hooks.json"
INSTALLED_HOOKS = Path.home() / ".gemini" / "config" / "plugins" / "task-force" / "hooks.json"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect or toggle task-force hooks.json")
    parser.add_argument("action", choices=("status", "on", "off"))
    parser.add_argument("--file", default=str(DEFAULT_HOOKS), help="Path to hooks.json")
    parser.add_argument("--installed", action="store_true", help="Use the copy installed by `agy plugin install`")
    parser.add_argument("--only", default="", help="Comma-separated hook names to toggle")
    args = parser.parse_args(argv)

    hp = INSTALLED_HOOKS if args.installed else Path(args.file)
    if not hp.is_file():
        print(f"Missing hooks.json: {hp}", file=sys.stderr)
        return 2
    data = json.loads(hp.read_text(encoding="utf-8"))
    targets = {x.strip() for x in args.only.split(",") if x.strip()} or set(data.keys())
    unknown = targets - set(data.keys())
    if unknown:
        print(f"Unknown hook(s): {', '.join(sorted(unknown))}. Valid: {', '.join(data)}", file=sys.stderr)
        return 2

    if args.action in ("on", "off"):
        val = args.action == "on"
        for k in targets:
            if k in data and isinstance(data[k], dict):
                data[k]["enabled"] = val
        hp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    summary = ", ".join(f"{k}={'ON' if v.get('enabled', True) else 'OFF'}" for k, v in data.items() if isinstance(v, dict))
    print(f"hooks ({hp}): {summary}")
    if args.action != "status" and hp.resolve() != INSTALLED_HOOKS.resolve() and INSTALLED_HOOKS.is_file():
        print("NOTE: agy loads the installed copy, which was not changed. Re-run with --installed.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
