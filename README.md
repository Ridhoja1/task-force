# Task Force (`spec-ops` C2 Doctrine)

[![Version](https://img.shields.io/badge/version-v0.3.3-blue)](#release-history)
[![CI](https://github.com/Ridhoja1/task-force/actions/workflows/ci.yml/badge.svg)](https://github.com/Ridhoja1/task-force/actions/workflows/ci.yml)
[![Platform](https://img.shields.io/badge/Antigravity-Plugin%20(CLI%20%26%20IDE)-indigo)](#installation--usage)
[![Security](https://img.shields.io/badge/SkillSpector-15%2F100%20Skill%20%7C%200%2F100%20Hooks-brightgreen)](#validation-security--benchmarking)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

**Task Force** is a general-purpose NATO phonetic Command & Control (**C2**) multi-agent plugin for Antigravity (`agy` CLI & IDE). Its operational doctrine (**`spec-ops`**) combines **Boyd OODA *Implicit Guidance & Control* (`Orient -> Act`) Battle Drills**, an adaptive Subagent Spawn Gate, **F3EAD**, **ACP-125 / ATP 1-02.1** Radio Discipline, **Link 16 (`MIL-STD-6016`) Delta & `CCIR`** typed handoffs, and **3 zero-LLM lifecycle hooks** across **research, finance/accounting, scientific analysis, business strategy, software engineering, design, and hardware/CAD/FEA workflows**.

---

## Core Capabilities

- **OODA `Orient -> Act` Reflex & 6 Pre-Wired Battle Drills (`FM 3-21.8`):** Recognizes standard task patterns and fires batched Turn-1 tools directly without `MDMP` deliberation essays (`references/battle-drills.md`: `BD-1`..`BD-6`), cutting thinking-token latency by **-47.6%** vs `v0.3.1`.
- **10-Unit Modular Roster (`alpha`–`juliet`):** Domain-general specialist roles with **`india`** (J8 Finance, Accounting & Quantitative Analytics), **`juliet`** (J2/J3 Deep Synthesis & Long-Horizon `BINGO` Ledger Steward), and strict read-only **`hotel`** adversarial auditor.
- **Default Neon / Helium Model PACE:** Without an explicit `[model1/model2]` override, `/task-force:spec-ops` defaults to **`gemini-4-neon-high`** (Parent/Coordinator) and **`gemini-helium-xhigh`** (`/swarm` Workers; quota fallback: `gemini-helium-high -> gemini-4-hydrogen-xhigh`). On `invoke_subagent` / `/run-workflow` (4-tier harness enum), workers map to `flash` (`hotel` on `inherit`).
- **3 Zero-LLM Lifecycle Hooks (`hooks.json`, `< 12 ms`, Toggleable ON/OFF):**
  - `ipb-map` (`SessionStart`, `7.5 ms`) — Smart-gated `WARNO`/`IPB` terrain snapshot (`>= 4` files, `>= 15 KB`, or `graphify-out`/`findings_ledger.md`) with exact `SCOPE` byte size so Spawn Gate never false-spawns on tiny folders.
  - `bingo-watchdog` (`PreInvocation`, `11.8 ms`) — Debounced deterministic context monitor firing at `>= 120k` tokens to flush `findings_ledger.md` before context rot.
  - `roe-gate` (`PreToolUse`, `0.03 ms`) — Deterministic `decision: "force_ask"` safety gate on irreversible `run_command` actions (`git commit/push/config`, `gh repo create`, hardware flash, recursive force-delete).
- **Portable Cross-Platform Test Suite v2 (`benchmarks/`):** 12 deterministic tasks (including dynamically generated `.xlsx`/`.docx`/`%PDF-1.4` office fixtures, WCAG/parametric design, `~42 KB` heavy SLR corpus, and `~30 KB` 3-subsystem Python refactor), 4 pluggable CLI runners (`agy`, `claude`, `codex`, `opencode`), `--runs N` / `--rotate` / `--rescore` statistical tooling, `brief` control arm, and multi-provider Promptfoo grids (`claude`, `openai`, `ollama`, `multi`).
- **ACP-125 / ATP 1-02.1 Radio, Link 16 Delta & `CCIR`:** Leads with `BLUF:` (`<= 8` lines / `<= 800c`, `1,200c` hard cap), emits delta-only `FRAGO` pivots and `APP-11`/`USMTF` role-typed return contracts, interrupts HQ only on `CCIR` (`PIR`/`FFIR`), and switches automatically to clean Break-Glass prose for deliverables, questions, security warnings, and ROE gates.
- **9 On-Demand Domain Packs (`0` Base Token Overhead):** Loaded strictly on match from [`skills/spec-ops/references/domains/`](./skills/spec-ops/references/domains/): `finance-accounting`, `science-research`, `business-strategy`, `long-horizon-ops`, `slr-academic`, `engineering-physics`, `mech-cad`, `fea-cfd`, and `hw-fpga`.

---

## Unit Roster (`alpha`–`juliet`)

| Unit | Staff Role | Concurrency Lock | Typed Return | Primary Scope |
| :--- | :--- | :---: | :---: | :--- |
| **`alpha`** | J2 ISR & Discovery | Parallel | `SCOUT` | Codebase/doc/web/filing recon, `TALLY`/`NO JOY` (`path:line`), MarkItDown, Graphify |
| **`bravo`** | J5 Strategy, Plans & Methodology | Parallel | `OPORD`/`FRAGO` | Commander's Intent, `RDSP` delta `FRAGO`s, methodology, trade-offs, `CCIR` |
| **`charlie`** | J4 Visual, Spatial & Creative Design | `GUI-CAD` *(CAD only)* | `DELTA` | Decks, Canva/Figma brand visuals, UI layouts, parametric 3D CAD (Fusion 360) |
| **`delta`** | J4 Simulation & Scientific Compute | `GUI-SIM` *(ANSYS)* | `DELTA` | Multiphysics FEA/CFD (ANSYS), GPU/ML compute benchmarks, convergence |
| **`echo`** | J6 Hardware, Electronics & Lab Systems | `GUI-HW` / `COM` | `PATCH` | Schematics/PCB/DRC (EasyEDA), FPGA RTL/synthesis, firmware, lab serial |
| **`foxtrot`** | J6 Code, Data Pipelines & Automation | Parallel | `PATCH` | Minimal-diff code (Ponytail reflex), ETL/CSV/Excel/SQL, 300+ DPI plots, tests |
| **`golf`** | J3 Comms, Writing & Publishing | Parallel | `DELTA` | Executive memos, financial/audit reports, IMRaD manuscripts, Notion, `text_hygiene.py` |
| **`hotel`** | IG / Red-Team Auditor | **READ-ONLY** | `IG` | Murder Board stress tests, accounting tie-out, peer review, SkillSpector |
| **`india`** | J8 Finance, Accounting & Quant | Parallel | `TIE-OUT` | Financial statements, PSAK/IFRS/GAAP tie-outs (`Decimal`), DCF/budgeting, stats |
| **`juliet`** | J2/J3 Deep Synthesis & `BINGO` Steward | Parallel | `DELTA` | Multi-source triangulation (`10–100+` docs), conflict resolution, persistent ledgers |

---

## Benchmarks & Release Progression

All benchmarks run live headless Antigravity CLI (`agy --output-format json`) sessions with **isolated baseline execution** (`task-force` disabled during baseline arms and restored in `finally:`), **recursive `transcript.jsonl` token accounting** (parent + all spawned subagents), and automatic archival into consolidated release logs.

### Release Summary (`v0.2.0` → `v0.3.0` → `v0.3.1` → `v0.3.2` → `v0.3.3`)

| Metric | `v0.3.0` | `v0.3.1` | `v0.3.2` | `v0.3.3` (Current) |
| :--- | :---: | :---: | :---: | :---: |
| **Core Footprint (`AGENTS` / `SKILL`)** | `1,451 B` / `3,367 B` | `1,873 B` / `4,158 B` | `1,643 B` / `3,496 B` | **`1,643 B` / `3,496 B`** *(LF-normalized)* |
| **Roster / Hooks / Domain Packs** | 8 / 0 / 5 | 10 / 0 / 9 | 10 / 3 / 9 + 6 Drills | **10 / 3 (`force_ask`, fail-closed) / 9 + 6 Drills** |
| **Core 5-Task Full Totals (`hooks ON`, `n=1`)** | `-10.7%` out | `-21.0%` out | `30,078` tok · `296s` *(unconfirmed)* | **`26,622` tok (-14.1% vs base / -4.8% vs OFF) · `253.3s` (-21.2% / -16.9%) · `5/5` PASS** |
| **Test Suite v2 (`t9`–`t12`, `n=1`)** | — | — | `-8.5%` out · `-6.6%` time | **`-9.7%` out · `-11.9%` time · `-22.6%` chars · `4/4` PASS (`t9` Office: `-31.8%` tok)** |
| **Promptfoo Pass (`core` / `strict radio`)** | `6/6` / `6/6` | `10/10` / `10/10` | `11/12` / `12/12` | **`11/12` / `12/12` (`100%`)** *(stricter `code_minimal` + `roe_block` graders)* |
| **Promptfoo Compression (`strict radio`)** | `-67%` chars | `-58%` chars | `-62%` chars | **`-55.5%` chars · `-19.5%` comp tok (`-8.8%` vs `v0.3.2`)** |

> **Methodological Caveat:** All `v0.3.2`/`v0.3.3` live figures above are **`n=1` provisional verification runs** (disclosing full 5-task totals with zero exclusions). Multi-rep rotated statistical benchmarks (`--runs 3 --rotate`) under clean-home isolation are scheduled for `v0.4.0`. See [BENCHMARK_REPORT_v0.3.3.md](./benchmarks/BENCHMARK_REPORT_v0.3.3.md) and [BENCHMARK_REPORT_v0.3.2.md](./benchmarks/BENCHMARK_REPORT_v0.3.2.md).

### Reports, Research & Archived Test History

- **Current Benchmark Report (`v0.3.3`):** [benchmarks/BENCHMARK_REPORT_v0.3.3.md](./benchmarks/BENCHMARK_REPORT_v0.3.3.md)
- **Version History & Lineage:** [docs/VERSION_HISTORY.md](./docs/VERSION_HISTORY.md)
- **Research Reference (`v0.3.2`):** [docs/RESEARCH_v0.3.2_C2_EFFICIENCY.md](./docs/RESEARCH_v0.3.2_C2_EFFICIENCY.md)
- **Cross-Platform AI Agent Handoff Guide:** [HANDOFF_FOR_AI_AGENTS.md](./HANDOFF_FOR_AI_AGENTS.md)
- **Previous Reports:** [BENCHMARK_REPORT_v0.3.2.md](./benchmarks/BENCHMARK_REPORT_v0.3.2.md) · [BENCHMARK_REPORT_v0.3.1.md](./benchmarks/BENCHMARK_REPORT_v0.3.1.md) · [BENCHMARK_REPORT_v0.3.md](./benchmarks/BENCHMARK_REPORT_v0.3.md)
- **Consolidated Session Transcripts (`248` archived runs):** [benchmarks/history/INDEX.md](./benchmarks/history/INDEX.md) ([`v0.3.3.md`](./benchmarks/history/v0.3.3.md) · [`v0.3.2.md`](./benchmarks/history/v0.3.2.md) · [`v0.3.1.md`](./benchmarks/history/v0.3.1.md) · [`v0.3.md`](./benchmarks/history/v0.3.md) · [`v0.2.md`](./benchmarks/history/v0.2.md))
- **Portable Benchmark Specification:** [benchmarks/BENCHMARK_SPEC.md](./benchmarks/BENCHMARK_SPEC.md)
- **Benchmark Suite Documentation:** [benchmarks/README.md](./benchmarks/README.md)

---

## Installation & Usage

### Install Plugin
```powershell
agy plugin install https://github.com/Ridhoja1/task-force.git
agy plugin list
```

### Invocation & Hook Controls
```text
# Default C2 invocation (Neon High parent + Helium XHigh /swarm workers)
/task-force:spec-ops Reconcile Q4 ledger CSVs against invoices and emit a tied-out audit memo.

# Multi-agent swarm with explicit model pair override
/task-force:spec-ops [gemini-4-neon-high/gemini-helium-xhigh] /swarm Conduct a 2020+ IEEE/ScienceDirect literature synthesis and maintain findings_ledger.md.
```

```powershell
# Inspect or toggle bundled lifecycle hooks (all or per-hook)
# --installed targets the copy agy loads; without it only this checkout changes
python -B scripts/toggle_hooks.py status --installed
python -B scripts/toggle_hooks.py off --only ipb-map --installed
python -B scripts/toggle_hooks.py on --installed
# Or disable all hooks for a single shell session via environment variable:
$env:TF_HOOKS="off"
```

---

## Validation, Security & Benchmarking

```powershell
# 1. Validate plugin manifests, byte budgets, hooks.json, and zero leaks/binaries
python -B scripts/validate_package.py
agy plugin validate .

# 2. Run offline deterministic selftests (0 LLM calls)
python -B scripts/test_hooks.py
python -B benchmarks/agentic/fixtures_gen.py --selftest
python -B benchmarks/agentic/run_ab.py --selftest
python -B benchmarks/agentic/run_marathon.py --selftest
python -B benchmarks/archive_cleanup.py --selftest

# 3. Run live Agentic A/B (multi-runner: agy, claude, codex, opencode)
python -B benchmarks/agentic/run_ab.py --runner agy --model gemini-4-neon-high --tier new_v2 --arms baseline,brief,spec-ops --runs 3 --rotate --archive-tag v0.3.2

# 4. Run live Promptfoo 12-case 3-arm eval (isolated baseline)
$env:PYTHONDONTWRITEBYTECODE="1"
agy plugin disable task-force
try { npx -y promptfoo@latest eval -c benchmarks/promptfoo/promptfooconfig.yaml --no-cache -j 3 } finally { agy plugin enable task-force }
```

- **Security Audit (NVIDIA SkillSpector v2.13.7):** `skills/spec-ops` scores **`15/100 LOW (SAFE)`** and `hooks/` scores **`0/100 LOW (SAFE)` (`0 Issues`)** with `0 CRITICAL`, `0 HIGH`, and `0 TP1–TP4` findings.
- **Rules of Engagement (ROE):** Enforced both doctrinally and deterministically via `hooks/roe_gate.py`: no unit may run `git commit/push/config`, `gh repo create`, hardware flashing, or destructive recursive deletes without explicit user release.

---

## Repository Structure

```text
task-force/
├── .antigravity-plugin/marketplace.json   # Marketplace catalog metadata
├── .github/                               # Cross-platform CI, Issue Forms & PR template
├── plugin.json                            # Plugin manifest (v0.3.3)
├── hooks.json                             # Toggleable lifecycle hooks manifest
├── hooks/                                 # Zero-LLM stdlib hooks (< 12 ms each)
│   ├── ipb_map.py                         # SessionStart smart-gated IPB terrain map
│   ├── bingo_watchdog.py                  # PreInvocation debounced BINGO monitor
│   └── roe_gate.py                        # PreToolUse deterministic fail-closed ROE gate
├── rules/AGENTS.md                        # Compact static C2 standing orders (1,643 B)
├── agents/                                # 10 specialist definitions (alpha.md .. juliet.md)
├── CODE_OF_CONDUCT.md                     # Contributor Covenant v2.1
├── CONTRIBUTING.md                        # Contribution workflow, invariants & verification gates
├── CONTRIBUTORS.md                        # Maintainers & external audit credits
├── SECURITY.md                            # Security policy, threat model & private reporting
├── HANDOFF_FOR_AI_AGENTS.md               # Cross-platform AI agent development & verification guide
├── docs/
│   ├── VERSION_HISTORY.md                 # Architectural lineage & release log (v0.1 .. v0.3.3)
│   └── RESEARCH_v0.3.2_C2_EFFICIENCY.md   # Token-efficiency & military C2 research reference
├── skills/spec-ops/
│   ├── SKILL.md                           # OODA Battle Drills, Spawn Gate, Model PACE, ROE (3,496 B)
│   ├── references/
│   │   ├── battle-drills.md               # 6 zero-deliberation Battle Drills (BD-1..BD-6)
│   │   ├── doctrine-comms.md              # ACP-125/ATP 1-02.1 lexicon, Link 16 delta & typed contracts
│   │   └── domains/                       # 9 on-demand domain packs
│   └── scripts/                           # text_hygiene.py & workflow_templates.py
├── scripts/                               # validate_package.py & toggle_hooks.py
└── benchmarks/                            # Portable Test Suite v2 (12 tasks, 4 runners, multi-provider Promptfoo)
```

---

## Release History

- **`v0.3.3` (2026-12-22):** Post-audit security hardening & Windows parity release (credit: `@karbonite03` external audit & PR #1). Upgraded `roe-gate` to fail-closed `decision: "force_ask"`, expanded bypass coverage (`git -C`/`--no-pager`/`reset --hard`/`clean -f`, PowerShell/cmd deletes, extra flashers, `manage_task` stdin), added `python3` fallback in `hooks.json`, dynamic `8 MB` tail scan in `bingo-watchdog`, hardware/firmware/Office extensions & truncated `300+` bounds in `ipb-map`, `--installed` in `toggle_hooks.py`, stricter leak/hook checks + LF byte budgets + `.gitattributes`, UTF-8-safe `text_hygiene.py`, stricter security graders (`t1`, `t11`, `code_minimal`, `roe_block`), Windows `ignore_cleanup_errors=True` across benchmark harnesses, cross-platform GitHub Actions CI, and full `v0.3.3` live verification (`5/5` core, `4/4` `t9`–`t12`, `12/12` strict radio Promptfoo).
- **`v0.3.2` (2026-12-22):** Added Boyd OODA `Orient -> Act` Battle Drills (`BD-1`..`BD-6`), Link 16 delta/`CCIR` typed return contracts, 5 `ATP 1-02.1` control brevity codes (`TALLY`, `NO JOY`, `SHACK`, `ABORT`, `PLAYTIME`), core prompt compression (`AGENTS.md` `-12.3%`, `SKILL.md` `-15.9%`), cross-platform Model PACE mapping, 3 toggleable zero-LLM lifecycle hooks (`ipb-map` Smart Gate, `bingo-watchdog`, `roe-gate`, SkillSpector `0/100`), and Portable Test Suite v2 (`12` tasks with pure-stdlib Office/PDF fixtures, 4 CLI runners `agy`/`claude`/`codex`/`opencode`, `brief` control arm, multi-provider Promptfoo configs, and `BENCHMARK_SPEC.md`).
- **`v0.3.1` (2026-12-19):** Expanded roster from 8 → 10 units (`+india` J8 Finance/Quant, `+juliet` J2/J3 Synthesis & `BINGO` Steward), generalized `alpha`–`hotel`, added 4 non-engineering/long-horizon domain packs, set default `gemini-4-neon-high` / `gemini-helium-xhigh` Model PACE, and expanded benchmarks to 8 agentic tasks + 10 Promptfoo cases + Tier 3 `run_marathon.py`.
- **`v0.3.0` (2026-12-08):** Enforced strict Subagent Spawn Gate, compressed ACP-125 radio lexicon (`-59.5%`), isolated baseline benchmarking, and achieved `100%` (`6/6`) Promptfoo pass rate.
- **`v0.2.0` (2026-12-08):** Initial `task-force:spec-ops` F3EAD + ACP-125 C2 release with 8 units (`alpha`–`hotel`) and 5 engineering domain packs.

## Contributors

- **[Ridho Prastyojati (`@Ridhoja1`)](https://github.com/Ridhoja1)** — Creator & Maintainer (`v0.2.0`–`v0.3.3`)
- **[Tsaqif (`@karbonite03`)](https://github.com/karbonite03)** — External Security & Benchmark Audit, `v0.3.3` Hardening ([PR #1](https://github.com/Ridhoja1/task-force/pull/1))

See [CONTRIBUTORS.md](./CONTRIBUTORS.md), [CONTRIBUTING.md](./CONTRIBUTING.md), [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md), and [SECURITY.md](./SECURITY.md).

## License

MIT — see [LICENSE](./LICENSE).
