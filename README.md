# Task Force (`spec-ops` C2 Doctrine)

[![Version](https://img.shields.io/badge/version-v0.3.1-blue)](#release-history)
[![Platform](https://img.shields.io/badge/Antigravity-Plugin%20(CLI%20%26%20IDE)-indigo)](#installation)
[![Security](https://img.shields.io/badge/SkillSpector-15%2F100%20LOW%20SAFE-brightgreen)](#validation--security)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

**Task Force** is a general-purpose NATO phonetic Command & Control (**C2**) multi-agent plugin for Antigravity (`agy` CLI & IDE). Its operational doctrine (**`spec-ops`**) pairs an adaptive Subagent Spawn Gate, **F3EAD** execution waves, **ACP-125** wire-terse Radio Discipline, and strict **ROE** safety gates across **research, finance/accounting, scientific analysis, business strategy, software engineering, design, and hardware/CAD/FEA workflows**.

---

## Core Capabilities

- **10-Unit Modular Roster (`alpha`–`juliet`):** Domain-general specialist roles with dedicated **`india`** (J8 Finance, Accounting & Quantitative Analytics) and **`juliet`** (J2/J3 Deep Synthesis & Long-Horizon `BINGO` Ledger Steward), plus a strict read-only **`hotel`** adversarial auditor.
- **Default Neon / Helium Model PACE:** When invoked without an explicit `[model1/model2]` override, `/task-force:spec-ops` defaults to **`gemini-4-neon-high`** for the Parent/Coordinator and **`gemini-helium-xhigh`** for `/swarm` Workers (quota fallback: `gemini-helium-high -> gemini-4-hydrogen-xhigh`). On `invoke_subagent` and `/run-workflow` (4-tier harness enum), workers map to `flash` while keeping `hotel` on `inherit`.
- **Adaptive Subagent Spawn Gate:** Executes small, scoped tasks (`<= 3` small files, `< 150` LOC, or `<= 6` tool calls) directly in HQ with zero subagent overhead; fans out in parallel only for heavy disjoint streams (`>= 4` substantial files, deep multi-source recon, or slow simulations).
- **ACP-125 Radio Discipline + Auto-Clarity Break-Glass:** Leads with `BLUF:`, compresses plans/audits/SITREPs to `<= 8` lines / `<= 800` chars (`1,200` char hard cap) with zero ceremony, and automatically switches to clear prose for final deliverables (code, reports, manuscripts), user questions, security warnings, and ROE gates.
- **9 On-Demand Domain Packs (`0` Base Token Overhead):** Loaded strictly on match from [`skills/spec-ops/references/domains/`](./skills/spec-ops/references/domains/): `finance-accounting`, `science-research`, `business-strategy`, `long-horizon-ops`, `slr-academic`, `engineering-physics`, `mech-cad`, `fea-cfd`, and `hw-fpga`.
- **Long-Horizon `BINGO` Wave Protocol:** Offloads verified facts, cross-source contradictions, completed waves, and remaining queues into a persistent `findings_ledger.md` at `~65–75%` context utilization to prevent compaction drift and re-read waste.

---

## Unit Roster (`alpha`–`juliet`)

| Unit | Staff Role | Concurrency Lock | Primary Scope |
| :--- | :--- | :---: | :--- |
| **`alpha`** | J2 ISR & Discovery | Parallel | Codebase/document/web/filing/literature recon, SCOUT citations (`path:line`), MarkItDown, Graphify |
| **`bravo`** | J5 Strategy, Plans & Methodology | Parallel | Commander's Intent, compact OPORDs, experimental & business methodology, trade-off analysis |
| **`charlie`** | J4 Visual, Spatial & Creative Design | `GUI-CAD` *(CAD only)* | Presentations/decks, brand visuals (Canva/Figma), UI layouts, parametric 3D CAD (Fusion 360) |
| **`delta`** | J4 Simulation & Scientific Compute | `GUI-SIM` *(ANSYS)* | Multiphysics FEA/CFD (ANSYS Mechanical/Fluent), GPU/ML compute benchmarks, convergence studies |
| **`echo`** | J6 Hardware, Electronics & Lab Systems | `GUI-HW` / `COM` | Schematics/PCB/DRC (EasyEDA), FPGA RTL/synthesis, embedded firmware, lab serial diagnostics |
| **`foxtrot`** | J6 Code, Data Pipelines & Automation | Parallel | Minimal-diff engineering (Ponytail), ETL/CSV/Excel/SQL pipelines, publication plots, tests |
| **`golf`** | J3 Comms, Writing & Publishing | Parallel | Executive memos, financial/audit reports, IMRaD manuscripts, Notion sync, `text_hygiene.py` |
| **`hotel`** | IG / Red-Team Auditor | **READ-ONLY** | Murder Board stress tests, accounting tie-out verification, scientific peer review, SkillSpector |
| **`india`** | J8 Finance, Accounting & Quant | Parallel | Financial statements, PSAK/IFRS/GAAP tie-outs (`Decimal`), DCF/budgeting, econometric/statistical audits |
| **`juliet`** | J2/J3 Deep Synthesis & `BINGO` Steward | Parallel | Multi-source triangulation (`10–100+` docs), contradiction resolution, persistent wave ledgers |

---

## Benchmarks & Release Progression

All benchmarks run live headless Antigravity CLI (`agy --output-format json`) sessions with **isolated baseline execution** (`task-force` temporarily disabled during baseline arms and restored in `finally:`), **recursive `transcript.jsonl` token accounting** (parent + all spawned subagents), and automatic transcript archival into consolidated release logs.

### Release Summary (`v0.2.0` → `v0.3.0` → `v0.3.1`)

| Metric | `v0.2.0` (Alpha) | `v0.3.0` (Verified) | `v0.3.1` (Current) |
| :--- | :---: | :---: | :---: |
| **Roster / Domain Packs** | 8 units / 5 packs | 8 units / 5 packs | **10 units / 9 packs** |
| **Agentic A/B Pass Rate (C/S)** | `3/3` (over-spawned `4` subagents) | `3/3` (`0` over-spawn) | **`5/5` (`100%`, incl. Accounting, 6-file Science, `BINGO`)** |
| **Agentic Output Token Delta vs Baseline** | `+60.6%` (`t2` regression) | **`-10.7%`** | **`-21.0%`** (`-35.4%` thinking tokens; `-50.7%` on Accounting) |
| **Agentic Wall-Time Delta vs Baseline** | `-18.8%` | **`-27.3%`** | **`-13.0%`** (`-46.4%` on Accounting; `0` reread waste) |
| **Promptfoo Pass Rate (`core` / `strict radio`)** | `4/6` / `4/6` (`66.7%`) | `6/6` / `6/6` (`100%`) | **`10/10` / `10/10` (`100%`)** vs baseline `9/10` |
| **Promptfoo Output Compression vs Baseline** | `-14.2%` / `+20.3%` | `-66.6%` / `-67.2%` | **`-57.3%` / `-57.9%`** (`-25.4%` latency; `-10.1%` completion tok) |

### Full Reports & Archived Test History

- **Current Benchmark Report (`v0.3.1`):** [benchmarks/BENCHMARK_REPORT_v0.3.1.md](./benchmarks/BENCHMARK_REPORT_v0.3.1.md)
- **Previous Benchmark Report (`v0.3.0` vs `v0.2.0`):** [benchmarks/BENCHMARK_REPORT_v0.3.md](./benchmarks/BENCHMARK_REPORT_v0.3.md)
- **Consolidated Session Transcripts (`93` archived runs):** [benchmarks/history/INDEX.md](./benchmarks/history/INDEX.md) ([`v0.3.1.md`](./benchmarks/history/v0.3.1.md) · [`v0.3.md`](./benchmarks/history/v0.3.md) · [`v0.2.md`](./benchmarks/history/v0.2.md) · [`smoke.md`](./benchmarks/history/smoke.md))
- **Benchmark Suite Documentation:** [benchmarks/README.md](./benchmarks/README.md)

---

## Installation & Usage

### Install Plugin
```powershell
agy plugin install https://github.com/Ridhoja1/task-force.git
agy plugin list
```

### Invocation Examples
```text
# Default C2 invocation (Neon High parent + Helium XHigh /swarm workers)
/task-force:spec-ops Reconcile Q4 ledger CSVs against invoices and emit a tied-out audit memo.

# Multi-agent swarm with explicit model pair override
/task-force:spec-ops [gemini-4-neon-high/gemini-helium-xhigh] /swarm Conduct a 2020+ IEEE/ScienceDirect literature synthesis and produce a verified findings_ledger.md.

# Dynamic Python workflow orchestration
/task-force:spec-ops /run-workflow Fan out across 8 experiment logs, cross-check contradictions, and synthesize results.
```

---

## Validation, Security & Benchmarking

```powershell
# 1. Validate plugin manifests, byte budgets, and zero local-path/binary leaks
python -B scripts/validate_package.py
agy plugin validate .

# 2. Run offline deterministic benchmark selftests (0 LLM calls)
python -B benchmarks/agentic/tasks.py
python -B benchmarks/agentic/run_marathon.py --selftest
python -B benchmarks/archive_cleanup.py --selftest
python -B benchmarks/promptfoo/agy_provider.py

# 3. Run live Tier 1 + Tier 2 Agentic A/B benchmark (auto-archives & cleans CLI sessions)
python -B benchmarks/agentic/run_ab.py --model gemini-4-neon-high --tasks t1_single_bugfix,t4_recon_audit,t6_accounting_reconcile,t7_science_heavy_fanout,t8_long_horizon_bingo --timeout 240 --archive-tag v0.3.1

# 4. Run live Promptfoo 10-case 3-arm evaluation grid (isolated baseline)
$env:PYTHONDONTWRITEBYTECODE="1"
agy plugin disable task-force
try { npx -y promptfoo@latest eval -c benchmarks/promptfoo/promptfooconfig.yaml --no-cache -j 3 } finally { agy plugin enable task-force }
```

- **Security Audit (NVIDIA SkillSpector v2.13.7):** `skills/spec-ops` scores **`15/100 LOW (SAFE)`** with `0 CRITICAL`, `0 HIGH`, and `0 TP1–TP4` MCP tool-poisoning findings.
- **Rules of Engagement (ROE):** No unit may execute `git commit`, `git push`, `git config`, `gh repo create`, hardware flashing, or destructive file deletions without explicit user release.

---

## Repository Structure

```text
task-force/
├── .antigravity-plugin/marketplace.json   # Marketplace catalog metadata
├── plugin.json                            # Plugin manifest (v0.3.1)
├── rules/AGENTS.md                        # Compact standing C2 orders & Model PACE
├── agents/                                # 10 specialist definitions (alpha.md .. juliet.md)
├── skills/spec-ops/
│   ├── SKILL.md                           # F3EAD, Spawn Gate, Model PACE, ROE doctrine
│   ├── references/
│   │   ├── doctrine-comms.md              # ACP-125 radio lexicon & BINGO wire format
│   │   └── domains/                       # 9 on-demand domain packs
│   └── scripts/
│       ├── text_hygiene.py                # Deterministic zero-width & Unicode sanitizer
│       └── workflow_templates.py          # run-workflow parallel/serial/long-horizon templates
├── scripts/validate_package.py            # Byte-budget, schema, leak & hygiene validator
└── benchmarks/
    ├── agentic/                           # Option 1 A/B harness (tasks.py, run_ab.py, run_marathon.py)
    ├── promptfoo/                         # Option 2 10-case Promptfoo grid & agy provider
    ├── reports/                           # Curated release benchmark snapshots
    ├── history/                           # Consolidated per-release test archives (1 file/version)
    ├── archive_cleanup.py                 # Process-locked auto-archiver & CLI session cleaner
    ├── BENCHMARK_REPORT_v0.3.1.md         # v0.3.0 vs v0.3.1 benchmark report
    └── BENCHMARK_REPORT_v0.3.md           # v0.2.0 vs v0.3.0 benchmark report
```

---

## Release History

- **`v0.3.1` (2026-12-19):** Expanded roster from 8 → 10 units (`+india` J8 Finance/Quant, `+juliet` J2/J3 Synthesis & `BINGO` Steward), generalized `alpha`–`hotel`, added 4 non-engineering/long-horizon domain packs, set default `gemini-4-neon-high` / `gemini-helium-xhigh` Model PACE, expanded benchmarks to 8 agentic tasks + 10 Promptfoo cases + opt-in Tier 3 `run_marathon.py`, and added thinking/latency/cache/reread telemetry.
- **`v0.3.0` (2026-12-08):** Enforced strict Subagent Spawn Gate, compressed ACP-125 radio lexicon (`-59.5%`), isolated baseline benchmarking, and achieved `100%` (`6/6`) Promptfoo pass rate with `-67%` output compression.
- **`v0.2.0` (2026-12-08):** Initial `task-force:spec-ops` F3EAD + ACP-125 C2 release with 8 units (`alpha`–`hotel`) and 5 engineering domain packs.

## License

MIT — see [LICENSE](./LICENSE).
