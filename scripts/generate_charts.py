#!/usr/bin/env python3
"""Deterministic pure-stdlib SVG benchmark chart generator for task-force:spec-ops.

Produces dual-theme (light + dark) subtractive vector charts under assets/charts/
with zero external dependencies and zero binary files in Git.

Usage:
  python -B scripts/generate_charts.py          # regenerate all 6 SVG files
  python -B scripts/generate_charts.py --check  # verify XML well-formedness & zero forbidden patterns
"""

from __future__ import annotations

import argparse
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parent.parent
CHARTS_DIR = ROOT / "assets" / "charts"

FONT_SANS = "Inter, -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

THEMES = {
    "light": {
        "ink": "#111318",
        "muted": "#57606A",
        "hairline": "#D8DCE0",
        "base_think": "#94A3B8",
        "base_vis": "#CBD5E1",
        "spec_think": "#D97706",
        "spec_vis": "#1E293B",
        "accent": "#D97706",
        "prev_bar": "#64748B",
        "halo": "#FFFFFF",
    },
    "dark": {
        "ink": "#E6EDF3",
        "muted": "#8B949E",
        "hairline": "#30363D",
        "base_think": "#484F58",
        "base_vis": "#6E7681",
        "spec_think": "#F59E0B",
        "spec_vis": "#C9D1D9",
        "accent": "#F59E0B",
        "prev_bar": "#6E7681",
        "halo": "#0D1117",
    },
}

# Verified empirical datasets (see benchmarks/BENCHMARK_REPORT_v0.3*.md)
CORE3_DATA = [
    {"label": "v0.3.3", "sub": "hooks ON", "out": 17796, "think": 10063, "vis": 7733, "time_s": 172.6, "highlight": False},
    {"label": "v0.3.4", "sub": "pre-tune", "out": 6689, "think": 2747, "vis": 3942, "time_s": 81.2, "highlight": False},
    {"label": "v0.3.4", "sub": "tuned", "out": 7180, "think": 2693, "vis": 4487, "time_s": 84.7, "highlight": True},
]

RELEASE_TRAJECTORY = [
    {"ver": "v0.3.0", "scope": "3-task", "out_pct": 10.7, "think_pct": None, "highlight": False},
    {"ver": "v0.3.1", "scope": "5-task", "out_pct": 21.0, "think_pct": 35.4, "highlight": False},
    {"ver": "v0.3.3", "scope": "5-task full", "out_pct": 14.1, "think_pct": 23.7, "highlight": False},
    {"ver": "v0.3.4", "scope": "7-task tuned", "out_pct": 55.9, "think_pct": 72.6, "highlight": True},
]

TASK_BREAKDOWN = [
    {"id": "t6_accounting", "b_out": 11567, "b_th": 6391, "s_out": 4510, "s_th": 1495},
    {"id": "t16_parallel_4mod", "b_out": 8903, "b_th": 5763, "s_out": 3525, "s_th": 1380},
    {"id": "t1_single_bugfix", "b_out": 3054, "b_th": 2116, "s_out": 1548, "s_th": 709},
    {"id": "t4_recon_audit", "b_out": 2104, "b_th": 1214, "s_out": 1122, "s_th": 489},
    {"id": "t14_noisy_log", "b_out": 1952, "b_th": 1161, "s_out": 903, "s_th": 173},
    {"id": "t15_winchester", "b_out": 1948, "b_th": 1368, "s_out": 1220, "s_th": 655},
    {"id": "t13_trivial_fix", "b_out": 610, "b_th": 214, "s_out": 463, "s_th": 101},
]

# Promptfoo verified metrics (v0.3.4 final verified after DELTA micro-patch: 32/32 = 100%)
PROMPTFOO_EVOLUTION = {
    "v033_base": {"cases": 12, "comp": 23760, "think": 17921, "pass": "11/12"},
    "v033_radio": {"cases": 12, "comp": 19121, "think": 16855, "pass": "12/12", "comp_d": -19.5, "think_d": -5.9},
    "v034_base": {"cases": 16, "comp": 29361, "think": 21418, "pass": "14/16"},
    "v034_core": {"cases": 16, "comp": 16912, "think": 13821, "pass": "16/16", "comp_d": -42.4, "think_d": -35.5},
    "v034_radio": {"cases": 16, "comp": 12594, "think": 9547, "pass": "16/16", "comp_d": -57.1, "think_d": -55.4},
}


def _esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _svg_open(w: int, h: int, label: str) -> list[str]:
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none" role="img" aria-label="{_esc(label)}">',
        "  <style>",
        f"    .t {{ font-family: {FONT_SANS}; }}",
        f"    .m {{ font-family: {FONT_MONO}; font-variant-numeric: tabular-nums; }}",
        "    .num { font-variant-numeric: tabular-nums; }",
        "  </style>",
    ]


def build_version_progression(theme_name: str) -> str:
    c = THEMES[theme_name]
    w, h = 920, 340
    out = _svg_open(w, h, "Task Force multi-version token and thinking reduction progression from v0.3.0 to v0.3.4")

    # Declarative title
    out.append(f'  <text x="20" y="30" class="t" fill="{c["ink"]}" font-size="17" font-weight="700">v0.3.4 cuts thinking tokens 73% over v0.3.3 on core tasks and 72.6% vs baseline</text>')

    # Legend (top right, compact)
    out.append(f'  <rect x="20" y="46" width="11" height="11" rx="2" fill="{c["spec_think"]}"/>')
    out.append(f'  <text x="37" y="56" class="t" fill="{c["muted"]}" font-size="12">Thinking tokens / Thinking cut (%)</text>')
    out.append(f'  <rect x="260" y="46" width="11" height="11" rx="2" fill="{c["spec_vis"]}"/>')
    out.append(f'  <text x="277" y="56" class="t" fill="{c["muted"]}" font-size="12">Visible output / Output cut (%)</text>')

    # Top hairline
    out.append(f'  <line x1="20" y1="70" x2="{w - 20}" y2="70" stroke="{c["hairline"]}" stroke-width="1"/>')

    # --- LEFT PANEL: Core 3-task overlapping (t1+t4+t6, hooks ON) ---
    out.append(f'  <text x="20" y="96" class="t" fill="{c["ink"]}" font-size="13" font-weight="700">Core 3 tasks (t1 + t4 + t6, hooks ON)</text>')
    out.append(f'  <text x="20" y="113" class="t" fill="{c["muted"]}" font-size="11.5">Total output tokens = thinking + visible (lower is better)</text>')

    max_tok = 19000.0
    lx0 = 96
    lbar_w = 245.0
    for idx, row in enumerate(CORE3_DATA):
        y = 140 + idx * 58
        th_w = row["think"] / max_tok * lbar_w
        vis_w = row["vis"] / max_tok * lbar_w
        th_fill = c["spec_think"] if row["highlight"] else c["base_think"]
        vis_fill = c["spec_vis"] if row["highlight"] else c["base_vis"]
        lbl_col = c["ink"] if row["highlight"] else c["muted"]

        out.append(f'  <text x="20" y="{y + 13}" class="m" fill="{lbl_col}" font-size="12.5" font-weight="700">{row["label"]}</text>')
        out.append(f'  <text x="20" y="{y + 28}" class="t" fill="{c["muted"]}" font-size="10.5">{row["sub"]}</text>')
        out.append(f'  <rect x="{lx0}" y="{y + 2}" width="{th_w:.1f}" height="24" rx="2" fill="{th_fill}"/>')
        out.append(f'  <rect x="{lx0 + th_w:.1f}" y="{y + 2}" width="{vis_w:.1f}" height="24" rx="2" fill="{vis_fill}"/>')

        end_x = lx0 + th_w + vis_w + 8
        out.append(f'  <text x="{end_x:.1f}" y="{y + 14}" class="m" fill="{lbl_col}" font-size="12" font-weight="700">{row["out"]:,} tok</text>')
        delta_txt = f'{row["think"]:,} think · {row["time_s"]:.1f}s'
        if row["highlight"]:
            delta_txt = f'{row["think"]:,} th (-73%) · {row["time_s"]:.1f}s (-51%)'
        out.append(f'  <text x="{end_x:.1f}" y="{y + 29}" class="m" fill="{c["accent"] if row["highlight"] else c["muted"]}" font-size="10.5">{delta_txt}</text>')

    # Vertical panel divider
    out.append(f'  <line x1="472" y1="84" x2="472" y2="316" stroke="{c["hairline"]}" stroke-width="1"/>')

    # --- RIGHT PANEL: Reduction vs baseline across releases ---
    rx = 496
    out.append(f'  <text x="{rx}" y="96" class="t" fill="{c["ink"]}" font-size="13" font-weight="700">Token reduction vs isolated baseline (%)</text>')
    out.append(f'  <text x="{rx}" y="113" class="t" fill="{c["muted"]}" font-size="11.5">Higher bar = greater savings over no-skill baseline</text>')

    bx0 = rx + 82
    rbar_w = 245.0
    max_pct = 80.0
    for idx, row in enumerate(RELEASE_TRAJECTORY):
        y = 136 + idx * 45
        lbl_col = c["ink"] if row["highlight"] else c["muted"]
        out.append(f'  <text x="{rx}" y="{y + 12}" class="m" fill="{lbl_col}" font-size="12" font-weight="700">{row["ver"]}</text>')
        out.append(f'  <text x="{rx}" y="{y + 25}" class="t" fill="{c["muted"]}" font-size="10">{row["scope"]}</text>')

        # Output reduction bar
        ow = row["out_pct"] / max_pct * rbar_w
        o_fill = c["spec_vis"] if row["highlight"] else c["prev_bar"]
        out.append(f'  <rect x="{bx0}" y="{y + 1}" width="{ow:.1f}" height="12" rx="2" fill="{o_fill}"/>')
        out.append(f'  <text x="{bx0 + ow + 6:.1f}" y="{y + 11}" class="m" fill="{lbl_col}" font-size="11" font-weight="700">-{row["out_pct"]:.1f}% out</text>')

        # Thinking reduction bar (where measured)
        if row["think_pct"] is not None:
            tw = row["think_pct"] / max_pct * rbar_w
            t_fill = c["spec_think"] if row["highlight"] else c["base_think"]
            out.append(f'  <rect x="{bx0}" y="{y + 16}" width="{tw:.1f}" height="12" rx="2" fill="{t_fill}"/>')
            out.append(f'  <text x="{bx0 + tw + 6:.1f}" y="{y + 26}" class="m" fill="{c["accent"] if row["highlight"] else c["muted"]}" font-size="11" font-weight="700">-{row["think_pct"]:.1f}% think</text>')

    out.append("</svg>\n")
    return "\n".join(out)


def build_v034_task_breakdown(theme_name: str) -> str:
    c = THEMES[theme_name]
    w, h = 920, 420
    out = _svg_open(w, h, "Task Force v0.3.4 tuned vs frozen baseline output and thinking tokens across 7 agentic tasks")

    out.append(f'  <text x="20" y="30" class="t" fill="{c["ink"]}" font-size="17" font-weight="700">Every task in v0.3.4 tuned cuts output and thinking tokens (7/7 pass, 0 baseline re-runs)</text>')

    # Legend
    items = [
        (20, c["base_think"], "Baseline thinking"),
        (160, c["base_vis"], "Baseline visible"),
        (295, c["spec_think"], "v0.3.4 thinking"),
        (425, c["spec_vis"], "v0.3.4 visible"),
    ]
    for lx, col, lbl in items:
        out.append(f'  <rect x="{lx}" y="46" width="11" height="11" rx="2" fill="{col}"/>')
        out.append(f'  <text x="{lx + 17}" y="56" class="t" fill="{c["muted"]}" font-size="12">{lbl}</text>')

    out.append(f'  <line x1="20" y1="70" x2="{w - 20}" y2="70" stroke="{c["hairline"]}" stroke-width="1"/>')

    # Axis scale
    x0 = 158
    bar_max_w = 480.0
    max_val = 12000.0
    for tick in (0, 3000, 6000, 9000, 12000):
        tx = x0 + tick / max_val * bar_max_w
        out.append(f'  <line x1="{tx:.1f}" y1="78" x2="{tx:.1f}" y2="386" stroke="{c["hairline"]}" stroke-width="1" stroke-dasharray="2 3"/>')
        out.append(f'  <text x="{tx:.1f}" y="404" text-anchor="middle" class="m" fill="{c["muted"]}" font-size="11">{tick:,}</text>')

    for idx, row in enumerate(TASK_BREAKDOWN):
        y = 90 + idx * 42
        b_th_w = row["b_th"] / max_val * bar_max_w
        b_vis_w = max(0, row["b_out"] - row["b_th"]) / max_val * bar_max_w
        s_th_w = row["s_th"] / max_val * bar_max_w
        s_vis_w = max(0, row["s_out"] - row["s_th"]) / max_val * bar_max_w

        out_d = (row["s_out"] - row["b_out"]) / row["b_out"] * 100.0
        th_d = (row["s_th"] - row["b_th"]) / row["b_th"] * 100.0

        out.append(f'  <text x="148" y="{y + 18}" text-anchor="end" class="m" fill="{c["ink"]}" font-size="12" font-weight="600">{row["id"]}</text>')

        # Baseline bar (top, 11px)
        out.append(f'  <rect x="{x0}" y="{y}" width="{b_th_w:.1f}" height="11" rx="1.5" fill="{c["base_think"]}"/>')
        out.append(f'  <rect x="{x0 + b_th_w:.1f}" y="{y}" width="{b_vis_w:.1f}" height="11" rx="1.5" fill="{c["base_vis"]}"/>')

        # v0.3.4 tuned bar (bottom, 13px)
        out.append(f'  <rect x="{x0}" y="{y + 13}" width="{s_th_w:.1f}" height="13" rx="1.5" fill="{c["spec_think"]}"/>')
        out.append(f'  <rect x="{x0 + s_th_w:.1f}" y="{y + 13}" width="{s_vis_w:.1f}" height="13" rx="1.5" fill="{c["spec_vis"]}"/>')

        # Right-hand aligned tabular delta annotation
        rx = x0 + bar_max_w + 14
        out.append(f'  <text x="{rx:.1f}" y="{y + 11}" class="m" fill="{c["muted"]}" font-size="11">{row["b_out"]:,} -&gt; {row["s_out"]:,} ({out_d:+.0f}% out)</text>')
        out.append(f'  <text x="{rx:.1f}" y="{y + 25}" class="m" fill="{c["accent"]}" font-size="11" font-weight="700">{row["b_th"]:,} -&gt; {row["s_th"]:,} ({th_d:+.1f}% think)</text>')

    out.append("</svg>\n")
    return "\n".join(out)


def build_promptfoo_evolution(theme_name: str) -> str:
    c = THEMES[theme_name]
    w, h = 920, 330
    d = PROMPTFOO_EVOLUTION
    out = _svg_open(w, h, "Promptfoo multi-arm evolution comparing v0.3.3 12-case and v0.3.4 16-case completion and thinking tokens")

    out.append(f'  <text x="20" y="30" class="t" fill="{c["ink"]}" font-size="17" font-weight="700">Promptfoo v0.3.4 cuts thinking tokens over 50% even with 33% more test cases (12 -&gt; 16)</text>')

    out.append(f'  <rect x="20" y="46" width="11" height="11" rx="2" fill="{c["spec_think"]}"/>')
    out.append(f'  <text x="37" y="56" class="t" fill="{c["muted"]}" font-size="12">Thinking tokens</text>')
    out.append(f'  <rect x="165" y="46" width="11" height="11" rx="2" fill="{c["spec_vis"]}"/>')
    out.append(f'  <text x="182" y="56" class="t" fill="{c["muted"]}" font-size="12">Visible completion tokens</text>')
    out.append(f'  <line x1="20" y1="70" x2="{w - 20}" y2="70" stroke="{c["hairline"]}" stroke-width="1"/>')

    bars = [
        ("v0.3.3 baseline", f"{d['v033_base']['pass']} (12c)", d["v033_base"]["comp"], d["v033_base"]["think"], False, "baseline"),
        ("v0.3.3 strict radio", f"{d['v033_radio']['pass']} (12c)", d["v033_radio"]["comp"], d["v033_radio"]["think"], False, f"{d['v033_radio']['comp_d']:+.1f}% comp · {d['v033_radio']['think_d']:+.1f}% think"),
        ("v0.3.4 baseline", f"{d['v034_base']['pass']} (16c)", d["v034_base"]["comp"], d["v034_base"]["think"], False, "frozen baseline"),
        ("v0.3.4 core", f"{d['v034_core']['pass']} (16c)", d["v034_core"]["comp"], d["v034_core"]["think"], True, f"{d['v034_core']['comp_d']:+.1f}% comp · {d['v034_core']['think_d']:+.1f}% think"),
        ("v0.3.4 strict radio", f"{d['v034_radio']['pass']} (16c)", d["v034_radio"]["comp"], d["v034_radio"]["think"], True, f"{d['v034_radio']['comp_d']:+.1f}% comp · {d['v034_radio']['think_d']:+.1f}% think"),
    ]

    x0 = 185
    bar_max_w = 430.0
    max_val = 31000.0
    for idx, (lbl, pass_txt, comp, think, hi, note) in enumerate(bars):
        y = 92 + idx * 45
        if idx == 2:
            out.append(f'  <line x1="20" y1="{y - 10}" x2="{w - 20}" y2="{y - 10}" stroke="{c["hairline"]}" stroke-width="1" stroke-dasharray="3 3"/>')
        th_w = think / max_val * bar_max_w
        vis_w = max(0, comp - think) / max_val * bar_max_w
        th_fill = c["spec_think"] if hi else c["base_think"]
        vis_fill = c["spec_vis"] if hi else c["base_vis"]
        lbl_col = c["ink"] if hi else c["muted"]

        out.append(f'  <text x="174" y="{y + 12}" text-anchor="end" class="t" fill="{lbl_col}" font-size="12.5" font-weight="700">{lbl}</text>')
        out.append(f'  <text x="174" y="{y + 26}" text-anchor="end" class="m" fill="{c["muted"]}" font-size="10.5">{pass_txt}</text>')
        out.append(f'  <rect x="{x0}" y="{y + 2}" width="{th_w:.1f}" height="22" rx="2" fill="{th_fill}"/>')
        out.append(f'  <rect x="{x0 + th_w:.1f}" y="{y + 2}" width="{vis_w:.1f}" height="22" rx="2" fill="{vis_fill}"/>')

        rx = x0 + th_w + vis_w + 10
        out.append(f'  <text x="{rx:.1f}" y="{y + 13}" class="m" fill="{lbl_col}" font-size="12" font-weight="700">{comp:,} tok ({think:,} th)</text>')
        out.append(f'  <text x="{rx:.1f}" y="{y + 27}" class="m" fill="{c["accent"] if hi else c["muted"]}" font-size="10.5">{note}</text>')

    out.append("</svg>\n")
    return "\n".join(out)


def generate_all() -> list[Path]:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "version_progression": build_version_progression,
        "v034_task_breakdown": build_v034_task_breakdown,
        "promptfoo_evolution": build_promptfoo_evolution,
    }
    written: list[Path] = []
    for name, fn in builders.items():
        for theme in ("light", "dark"):
            p = CHARTS_DIR / f"{name}-{theme}.svg"
            p.write_text(fn(theme), encoding="utf-8", newline="\n")
            written.append(p)
    return written


def check_all() -> int:
    expected = [
        CHARTS_DIR / f"{name}-{theme}.svg"
        for name in ("version_progression", "v034_task_breakdown", "promptfoo_evolution")
        for theme in ("light", "dark")
    ]
    for p in expected:
        if not p.is_file():
            print(f"MISSING chart SVG: {p}", file=sys.stderr)
            return 1
        raw = p.read_text(encoding="utf-8")
        if "\u2014" in raw:
            print(f"Forbidden em dash in {p.name}", file=sys.stderr)
            return 1
        if "http://" in raw or "https://" in raw:
            # Only xmlns="http://www.w3.org/2000/svg" is allowed
            cleaned = raw.replace("http://www.w3.org/2000/svg", "")
            if "http://" in cleaned or "https://" in cleaned:
                print(f"External URL found in {p.name}", file=sys.stderr)
                return 1
        ET.fromstring(raw)
    print(f"generate_charts check: PASS ({len(expected)} dual-theme SVG charts valid XML, 0 em dashes, 0 external URLs)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate dual-theme pure-SVG benchmark charts for task-force:spec-ops")
    parser.add_argument("--check", action="store_true", help="Verify generated chart SVGs without rewriting")
    args = parser.parse_args(argv)
    if args.check:
        return check_all()
    files = generate_all()
    rc = check_all()
    if rc == 0:
        print(f"Generated {len(files)} SVG charts under {CHARTS_DIR.relative_to(ROOT)}")
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
