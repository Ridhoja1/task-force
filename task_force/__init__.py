"""Zero-dependency Python SDK for task-force (spec-ops C2 guardrails & utilities).

Exposes deterministic stdlib helpers without duplicating hook implementations:
- check_roe(command): evaluate a shell command against hooks/roe_gate.py
- build_ipb_map(root, compact=None): generate a zero-LLM workspace IPB scope map
- sanitize_text(text): purge zero-width tracking characters & normalize text hygiene
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType

sys.dont_write_bytecode = True

__version__ = "0.3.5"
__all__ = ["__version__", "check_roe", "build_ipb_map", "sanitize_text"]

_REPO_ROOT = Path(__file__).resolve().parent.parent
_MOD_CACHE: dict[str, ModuleType] = {}


def _load_module(cache_key: str, rel_path: str) -> ModuleType:
    if cache_key in _MOD_CACHE:
        return _MOD_CACHE[cache_key]
    target = _REPO_ROOT / rel_path
    if not target.is_file():
        raise FileNotFoundError(f"task-force module not found at {target}")
    spec = importlib.util.spec_from_file_location(cache_key, target)
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load spec for {target}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _MOD_CACHE[cache_key] = mod
    return mod


def check_roe(command: str) -> dict[str, object]:
    """Check a shell command against the fail-closed Rules of Engagement gate.

    Returns {} when allowed or {'decision': 'force_ask', ...} when gated.
    """
    roe = _load_module("_tf_roe_gate", "hooks/roe_gate.py")
    return dict(roe.handle({"toolCall": {"name": "run_command", "args": {"CommandLine": command}}}))


def build_ipb_map(root: str | Path, *, compact: bool | None = None) -> str:
    """Build a zero-LLM IPB workspace terrain scope map for `root`."""
    ipb = _load_module("_tf_ipb_map", "hooks/ipb_map.py")
    return str(ipb.build_ipb_map(Path(root), compact=compact))


def sanitize_text(text: str) -> tuple[str, dict[str, int]]:
    """Strip zero-width characters and normalize punctuation via text_hygiene.py."""
    th = _load_module("_tf_text_hygiene", "skills/spec-ops/scripts/text_hygiene.py")
    cleaned, counts = th.sanitize_text(text)
    return str(cleaned), dict(counts)
