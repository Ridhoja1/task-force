#!/usr/bin/env python3
"""Portable zero-dependency document text hygiene CLI (local only).

Provides deterministic invisible-character purging and 5-gram / burstiness risk
auditing without transmitting any text to external servers.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ZERO_WIDTH_CHARS = (
    "\u200b",  # Zero-width space
    "\u200c",  # Zero-width non-joiner
    "\u200d",  # Zero-width joiner
    "\ufeff",  # BOM / zero-width no-break space
    "\u200e",  # Left-to-right mark
    "\u200f",  # Right-to-left mark
    "\u202a",  # LRE
    "\u202b",  # RLE
    "\u202c",  # PDF
    "\u202d",  # LRO
    "\u202e",  # RLO
    "\u2060",  # Word joiner
    "\u00ad",  # Soft hyphen
)


def purge_watermarks(text: str) -> tuple[str, int]:
    """Remove invisible zero-width tracking characters and collapse excess blank lines."""
    removed = 0
    for ch in ZERO_WIDTH_CHARS:
        count = text.count(ch)
        if count:
            removed += count
            text = text.replace(ch, "")
    text = re.sub(r"(\r?\n)(?:\r?\n){2,}", r"\1\1", text)
    return text, removed


def audit_text(text: str, k: int = 5) -> dict[str, object]:
    """Compute k-gram uniqueness ratio and sentence-length burstiness."""
    words = re.findall(r"\b[A-Za-z0-9_-]+\b", text.lower())
    total_words = len(words)
    if total_words < k:
        return {
            "total_words": total_words,
            "total_sentences": 0,
            "kgram_length": k,
            "kgram_entropy_ratio": 1.0,
            "avg_sentence_length": 0.0,
            "burstiness_std_dev": 0.0,
            "invisible_chars": sum(text.count(ch) for ch in ZERO_WIDTH_CHARS),
            "risk_level": "LOW",
        }

    kgrams = [tuple(words[i : i + k]) for i in range(total_words - k + 1)]
    entropy_ratio = len(set(kgrams)) / len(kgrams) if kgrams else 1.0

    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    lengths = [len(s.split()) for s in sentences]
    avg_len = sum(lengths) / len(lengths) if lengths else 0.0
    variance = sum((n - avg_len) ** 2 for n in lengths) / len(lengths) if lengths else 0.0
    std_dev = variance**0.5
    invisible = sum(text.count(ch) for ch in ZERO_WIDTH_CHARS)

    if invisible > 0 or std_dev <= 3.0 or entropy_ratio <= 0.70:
        risk = "HIGH"
    elif std_dev > 6.0 and entropy_ratio > 0.85:
        risk = "LOW"
    else:
        risk = "MEDIUM"

    return {
        "total_words": total_words,
        "total_sentences": len(lengths),
        "kgram_length": k,
        "kgram_entropy_ratio": round(entropy_ratio, 4),
        "avg_sentence_length": round(avg_len, 2),
        "burstiness_std_dev": round(std_dev, 2),
        "invisible_chars": invisible,
        "risk_level": risk,
    }


def run_self_test() -> int:
    sample = "Hello\u200b world\ufeff!\n\n\n\nShort sentence. This second sentence is deliberately much longer so burstiness standard deviation exceeds six words easily."
    cleaned, count = purge_watermarks(sample)
    assert count == 2, f"Expected 2 invisible chars removed, got {count}"
    assert "\u200b" not in cleaned and "\ufeff" not in cleaned
    report = audit_text(cleaned)
    assert report["invisible_chars"] == 0
    assert report["risk_level"] == "LOW", f"Expected LOW risk, got {report}"
    print("text_hygiene self-test: PASS")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Local zero-dep text hygiene & similarity-risk audit")
    parser.add_argument("--self-test", action="store_true", help="Run built-in verification test")
    sub = parser.add_subparsers(dest="command")

    p_purge = sub.add_parser("purge", help="Remove invisible zero-width characters from a text file")
    p_purge.add_argument("file", help="Target text/markdown/LaTeX file")
    p_purge.add_argument("-o", "--output", help="Output path (default: overwrite after creating .bak)")

    p_audit = sub.add_parser("audit", help="Audit a file for invisible chars, k-gram entropy, and burstiness")
    p_audit.add_argument("file", help="Target text/markdown/LaTeX file")
    p_audit.add_argument("--k", type=int, default=5, help="k-gram window size (default: 5)")
    p_audit.add_argument("--json", action="store_true", help="Print machine-readable JSON")

    args = parser.parse_args(argv)
    if args.self_test:
        return run_self_test()
    if not args.command:
        parser.print_help()
        return 0

    path = Path(args.file)
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        return 1

    # Decode strictly and keep line endings: a lossy read would be written back over the user's file
    try:
        raw = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"Error: {path} is not valid UTF-8 ({exc.reason} at byte {exc.start}); convert it first. File unchanged.", file=sys.stderr)
        return 1

    if args.command == "purge":
        cleaned, count = purge_watermarks(raw)
        if args.output:
            out_path = Path(args.output)
        else:
            bak_path = path.with_suffix(path.suffix + ".bak")
            if not bak_path.exists():  # keep the first backup: it is the true original
                bak_path.write_bytes(raw.encode("utf-8"))
            out_path = path
        out_path.write_bytes(cleaned.encode("utf-8"))
        print(f"PURGE OK: removed={count} output={out_path}")
        return 0

    if args.command == "audit":
        stats = audit_text(raw, k=args.k)
        if args.json:
            print(json.dumps(stats, indent=2))
        else:
            for key, val in stats.items():
                print(f"{key:22}: {val}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
