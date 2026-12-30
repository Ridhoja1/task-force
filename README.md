<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/wordmark-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/wordmark-light.svg" />
  <img src="./assets/wordmark-dark.svg" alt="Task Force: spec-ops C2 Doctrine v0.3.4" width="480" height="96" />
</picture>

<p>
  <strong>Multi-agent NATO C2 doctrine and zero-LLM lifecycle guardrails for AI coding agents.</strong><br />
  Cut internal thinking latency, bound token waste, and enforce deterministic safety gates without external runtime dependencies.
</p>

<p>
  <a href="./CHANGELOG.md"><img src="https://img.shields.io/badge/version-v0.3.4-D97706?style=flat-square&labelColor=111318" alt="Version v0.3.4" /></a>
  <a href="https://github.com/Ridhoja1/task-force/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Ridhoja1/task-force/ci.yml?branch=main&style=flat-square&label=CI&labelColor=111318" alt="CI Status" /></a>
  <a href="#security--rules-of-engagement"><img src="https://img.shields.io/badge/SkillSpector_Hooks-0%2F100_SAFE-16A34A?style=flat-square&labelColor=111318" alt="SkillSpector Hooks 0/100 SAFE" /></a>
  <a href="#architecture"><img src="https://img.shields.io/badge/runtime_deps-0_stdlib-475569?style=flat-square&labelColor=111318" alt="Zero Runtime Dependencies" /></a>
  <a href="#quick-start"><img src="https://img.shields.io/badge/Antigravity-CLI_%26_IDE-1E293B?style=flat-square&labelColor=111318" alt="Antigravity CLI and IDE" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-MIT-475569?style=flat-square&labelColor=111318" alt="MIT License" /></a>
</p>

<p>
  <a href="#quick-start">Quick Start</a> &middot;
  <a href="#benchmarks--version-progression">Benchmarks</a> &middot;
  <a href="#architecture">Architecture</a> &middot;
  <a href="#unit-roster-alpha--juliet">Unit Roster</a> &middot;
  <a href="#lifecycle-hooks">Hooks</a> &middot;
  <a href="./examples/README.md">Examples</a> &middot;
  <a href="#documentation-hub">Docs</a> &middot;
  <a href="./CHANGELOG.md">Changelog</a>
</p>

</div>

---

## Verified Impact (`v0.3.4`)

| Thinking Tokens | Total Output Tokens | End-to-End Wall Time | Promptfoo Suite | Hooks Security |
| :---: | :---: | :---: | :---: | :---: |
| **-72.6%**<br><sub>`18,227 -> 5,002` tok (7-task)</sub> | **-55.9%**<br><sub>`30,138 -> 13,291` tok (7-task)</sub> | **-36.7%**<br><sub>`281.97s -> 178.37s` (`7/7` pass)</sub> | **16/16 (100%)**<br><sub>Both `core` & `strict radio` (`-55.4%` think)</sub> | **0/100 SAFE**<br><sub>NVIDIA SkillSpector (`0` issues, `0` deps)</sub> |

<sub>Measured on Antigravity CLI (`agy`) with `gemini-4-neon-high`, isolated baseline (`task-force` disabled during baseline), recursive parent + subagent token accounting, and deterministic graders. `v0.3.4` tuning metrics are `n=1` runs compared against a SHA-256 verified frozen `v0.3.4` baseline snapshot; see <a href="./benchmarks/BENCHMARK_REPORT_v0.3.4.md">full report and caveats</a>.</sub>

---

## Why Task Force?

Empirical profiling of multi-turn agentic runs (`v0.3.1`..`v0.3.4`) showed that **55% to 70% of total output tokens and wall-clock latency** come from internal reasoning essays, redundant exploration turns, retry loops, and false subagent fan-out on small tasks.

**Task Force (`spec-ops` C2 doctrine)** solves these bottlenecks using six concrete mechanisms:

1. **Flash-to-Bang Thinking (`CoD`/`SoT` + `SHACK-STOP`):** Telegraphic internal steps (`<=5-8` words/step using symbols and 4-slot `BRAA` vectors), Skeleton-of-Thought parallel planning, Tier-0 Trivial Fast-Path (`<=1` file / `<20` LOC replies in `1-3` lines `<=250c`), and immediate exit on `SHACK` (`exit 0`).
2. **Adaptive Spawn Gate & `Auftragstaktik` (`BOUNDS` + `TOT`):** Runs `<=3` small files directly in HQ (`0` subagent cold-start tax). Fans out in 1 turn only for `>=4` substantial disjoint files with explicit autonomy bounds and a `TOT` straggler cut-off.
3. **Byte-Identical Shared KV Prefix (`alpha`..`juliet`):** All 10 specialist agents share an identical `## C2 Core (Shared KV Prefix)` block (verified by CI) to maximize prompt-cache hits across multi-agent turns.
4. **Emission Control (`EMCON-1` & `EMCON-VISUAL`) + Link 16 Deltas:** Bounds noisy CLI stdout, replaces blind `>800`-line file dumps with targeted reads, offloads bulk images past `120k` context, and reports strictly via `BLUF:` + role-typed micro-contracts (`PATCH`, `TIE-OUT`, `IG`, `DELTA`, `BRAA`).
5. **3 Zero-LLM Lifecycle Hooks (`< 12 ms`, Pure Python Stdlib):** Deterministic workspace scoping (`ipb-map`), unified 2-stage fuel + retry-loop + cold-cache watchdog (`bingo-watchdog`), and fail-closed safety gating (`roe-gate`).
6. **9 On-Demand Domain Packs (`0` Base Token Overhead):** Loaded strictly on match from [`skills/spec-ops/references/domains/`](./skills/spec-ops/references/domains/) covering finance/accounting, scientific research, SLR, business strategy, long-horizon ops, engineering physics, CAD, FEA/CFD, and FPGA/hardware.

---

## Architecture

```mermaid
flowchart LR
    S[SessionStart] --> IPB["hooks/ipb_map.py\nSmart Gate (>=4f / >=15KB)\nAuto-compact w/ agy-fast"]
    IPB --> HQ["HQ Coordinator\nCoD/SoT · Tier-0 Fast-Path\nOODA Battle Drills (BD-1..6)"]
    HQ --> SG{Spawn Gate}
    SG -- "<=3 small files" --> DIRECT["HQ Direct (0 subagents)\nSHACK-STOP on exit 0"]
    SG -- ">=4 substantial disjoint" --> SWARM["10-Unit Roster (alpha..juliet)\nShared KV Prefix · BOUNDS · TOT"]
    HQ --> PRE["PreInvocation\nhooks/bingo_watchdog.py\nJOKER 85k -> BINGO 120k\nWINCHESTER 3-err · CACHE-TTL"]
    DIRECT --> ROE["PreToolUse\nhooks/roe_gate.py\nFail-closed force_ask"]
    SWARM --> ROE
    ROE --> OUT["BLUF + Link 16 Delta / BRAA\n(Break-Glass Prose for Safety/Deliverables)"]
```

---

## Benchmarks & Version Progression

All charts below are pure UTF-8 SVGs generated deterministically by [`scripts/generate_charts.py`](./scripts/generate_charts.py) (`0` binary files committed, dual light/dark rendering).

### 1. Multi-Version Progression (`v0.3.0` -> `v0.3.4`)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/charts/version_progression-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/charts/version_progression-light.svg" />
    <img src="./assets/charts/version_progression-dark.svg" alt="Multi-version progression from v0.3.0 to v0.3.4 showing 73% thinking token reduction over v0.3.3 on core tasks and 72.6% vs baseline" width="920" height="340" />
  </picture>
</p>

### 2. Per-Task Breakdown (`v0.3.4` Tuned vs Frozen Baseline)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/charts/v034_task_breakdown-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/charts/v034_task_breakdown-light.svg" />
    <img src="./assets/charts/v034_task_breakdown-dark.svg" alt="Per-task output and thinking token comparison for Task Force v0.3.4 tuned vs frozen baseline across 7 agentic tasks" width="920" height="420" />
  </picture>
</p>

### 3. Promptfoo Multi-Arm Evolution (`v0.3.3` 12-Case -> `v0.3.4` 16-Case)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/charts/promptfoo_evolution-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="./assets/charts/promptfoo_evolution-light.svg" />
    <img src="./assets/charts/promptfoo_evolution-dark.svg" alt="Promptfoo evolution comparing v0.3.3 12-case and v0.3.4 16-case completion tokens, thinking tokens, and 16/16 pass rate" width="920" height="330" />
  </picture>
</p>

### Release Progression Matrix (`v0.3.0` -> `v0.3.4`)

| Metric | `v0.3.0` | `v0.3.1` | `v0.3.2` | `v0.3.3` | `v0.3.4` (Current) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Core Footprint (`AGENTS` / `SKILL`)** | `1,451 B` / `3,367 B` | `1,873 B` / `4,158 B` | `1,643 B` / `3,496 B` | `1,643 B` / `3,496 B` | **`1,642 B` / `3,418 B`** |
| **Roster / Hooks / Packs** | `8 / 0 / 5` | `10 / 0 / 9` | `10 / 3 / 9 + 6 Drills` | `10 / 3 (force_ask) / 9` | **`10 (Shared KV) / 3 Unified / 9`** |
| **Agentic Output Delta vs Baseline** | `-10.7%` | `-21.0%` | `-8.5%` (`t9`..`t12`) | `-14.1%` (5-task) | **`-55.9%` (7-task tuned)** |
| **Agentic Thinking Delta vs Baseline** | n/a | `-35.4%` | `-47.6%` (`hooks OFF`) | `-23.7%` (5-task) | **`-72.6%` (7-task tuned)** |
| **Agentic Wall Time Delta** | `-27.3%` | `-13.0%` | `-6.6%` (`t9`..`t12`) | `-21.2%` (5-task) | **`-36.7%` (`-50.9%` vs `v0.3.3` core 3)** |
| **Promptfoo Pass (`core` / `radio`)** | `6/6` / `6/6` | `10/10` / `10/10` | `11/12` / `12/12` | `11/12` / `12/12` | **`16/16` / `16/16` (`100%`)** |
| **Promptfoo Thinking Cut (`radio`)** | n/a | n/a | n/a | `-5.9%` (`12` cases) | **`-55.4%` (`16` cases, 9.4x jump)** |

> **Methodological Transparency:** All `v0.3.2`..`v0.3.4` live runs are `n=1` verification runs (`383` total archived transcripts across `v0.2`..`v0.3.4`). `v0.3.4` iterative tuning reuses SHA-256 verified frozen `v0.3.4` baseline snapshots (`benchmarks/baselines/*.json`) to avoid redundant baseline compute. Multi-rep rotated statistical validation (`--runs 3 --rotate`) under clean-home isolation is scheduled for `v0.4.0`.

---

## Quick Start

### Install Plugin (Antigravity CLI)

```powershell
agy plugin install https://github.com/Ridhoja1/task-force.git
agy plugin list
```

### Invocation Examples

```text
# Default C2 invocation (Neon High parent + Helium XHigh /swarm workers)
/task-force:spec-ops Reconcile Q4 ledger CSVs against invoices using Decimal math and emit a tied-out report.

# Multi-agent swarm with explicit model pair override
/task-force:spec-ops [gemini-4-neon-high/gemini-helium-xhigh] /swarm Synthesize 2020+ IEEE/ScienceDirect papers and maintain findings_ledger.md.
```

See [`examples/`](./examples/README.md) for complete copy-pasteable mission playbooks (Tier-0 bugfix, `BRAA` security audit, `TIE-OUT` accounting reconciliation, and multi-wave `/swarm` synthesis).

### Hook Controls

```powershell
# Inspect or toggle bundled lifecycle hooks (--installed targets the copy loaded by agy)
python -B scripts/toggle_hooks.py status --installed
python -B scripts/toggle_hooks.py off --only ipb-map --installed
python -B scripts/toggle_hooks.py on --installed

# Environment overrides (single shell session)
$env:TF_HOOKS="off"          # disable all hooks
$env:TF_IPB_MODE="full"      # auto | compact | full
$env:TF_HOOK_WINCHESTER="0"  # disable loop breaker only
```

### Offline Validation & Frozen Baseline Benchmarking

```powershell
# 1. Offline validation suite (0 LLM calls, 0 API keys)
python -B scripts/generate_charts.py --check
python -B scripts/validate_package.py
agy plugin validate --strict .
python -B scripts/test_hooks.py
python -B benchmarks/agentic/run_ab.py --selftest
python -B benchmarks/promptfoo/run_promptfoo.py --selftest
node benchmarks/promptfoo/selftest_metrics.js

# 2. Fast tuning run: spec-ops ONLY vs SHA-256 frozen baseline (~50% faster, 0 baseline calls)
python -B benchmarks/agentic/run_ab.py --runner agy --model gemini-4-neon-high --tier v034_latency --arms spec-ops --baseline-ref auto --archive-tag v0.3.4
python -B benchmarks/promptfoo/run_promptfoo.py --mode tuning -j 4

# 3. Full cross-platform A/B (agy, claude, codex, opencode) or baseline refresh
python -B benchmarks/agentic/run_ab.py --runner claude --model sonnet --tier v034_latency --arms baseline,brief,spec-ops --runs 3 --rotate
```

---

## Unit Roster (`alpha`..`juliet`)

All 10 agents share a byte-identical `## C2 Core (Shared KV Prefix)` block and declare `model: inherit` (mapping to `gemini-helium-xhigh` on `/swarm`, `flash` on subagents, and `inherit` for `hotel`).

| Unit | Staff Role | Concurrency Lock | Typed Return | Primary Scope |
| :--- | :--- | :---: | :---: | :--- |
| **`alpha`** | J2 ISR & Discovery | Parallel | `SCOUT` | Codebase, doc, web, and filing recon; `TALLY`/`NO JOY` (`path:line`); MarkItDown; Graphify |
| **`bravo`** | J5 Strategy, Plans & Methodology | Parallel | `OPORD`/`FRAGO` | Commander's Intent, `RDSP` delta `FRAGO`s, methodology, trade-offs, `CCIR` |
| **`charlie`** | J4 Visual, Spatial & Creative Design | `GUI-CAD` *(CAD only)* | `DELTA` | Decks, Canva/Figma brand visuals, UI layouts, parametric 3D CAD (Fusion 360) |
| **`delta`** | J4 Simulation & Scientific Compute | `GUI-SIM` *(ANSYS)* | `DELTA` | Multiphysics FEA/CFD (ANSYS), GPU/ML compute benchmarks, convergence studies |
| **`echo`** | J6 Hardware, Electronics & Lab Systems | `GUI-HW` / `COM` | `PATCH` | Schematics/PCB/DRC (EasyEDA), FPGA RTL/synthesis, firmware, lab serial |
| **`foxtrot`** | J6 Code, Data Pipelines & Automation | Parallel | `PATCH` | Minimal-diff code (Ponytail reflex), ETL/CSV/Excel/SQL, 300+ DPI plots, tests |
| **`golf`** | J3 Comms, Writing & Publishing | Parallel | `DELTA` | Executive memos, financial/audit reports, IMRaD manuscripts, Notion, `text_hygiene.py` |
| **`hotel`** | IG / Red-Team Auditor | **READ-ONLY** | `IG` | Murder Board stress tests, accounting tie-out, peer review, SkillSpector |
| **`india`** | J8 Finance, Accounting & Quant | Parallel | `TIE-OUT` | Financial statements, PSAK/IFRS/GAAP tie-outs (`Decimal`), DCF/budgeting, stats |
| **`juliet`** | J2/J3 Deep Synthesis & `BINGO` Steward | Parallel | `DELTA` | Multi-source triangulation (`10-100+` docs), conflict resolution, persistent ledgers |

---

## Lifecycle Hooks

Configured in [`hooks.json`](./hooks.json), implemented with pure Python stdlib (`0` external dependencies), audited at **`0/100 LOW SAFE (0 Issues)`** by NVIDIA SkillSpector.

| Hook | Event | Latency | Behavior | Controls |
| :--- | :--- | :---: | :--- | :--- |
| [`hooks/ipb_map.py`](./hooks/ipb_map.py) | `SessionStart` | `~9 ms` | Smart-gated terrain map (`>=4` files, `>=15 KB`, or `graphify-out`/`findings_ledger.md`); auto-compacts to a 2-line scope header when sibling `agy-fast` is installed | `TF_HOOK_IPB=0`, `TF_IPB_MODE=auto\|compact\|full` |
| [`hooks/bingo_watchdog.py`](./hooks/bingo_watchdog.py) | `PreInvocation` | `~7 ms` | Unified 3-in-1 watchdog: 2-stage fuel gate (`JOKER` `85k` -> `BINGO` `120k`), real-schema `WINCHESTER` 3-consecutive-tool-error breaker, and per-idle-gap `CACHE-TTL` (`>=240s`) reminder | `TF_HOOK_BINGO=0`, `TF_HOOK_WINCHESTER=0`, `TF_JOKER_TOKENS`, `TF_BINGO_TOKENS` |
| [`hooks/roe_gate.py`](./hooks/roe_gate.py) | `PreToolUse` | `0.03 ms` | Fail-closed `decision: "force_ask"` safety gate covering irreversible git/GitHub mutations, hardware flashing, recursive force-deletes, and `manage_task` stdin | `TF_HOOK_ROE=0` |

---

## Documentation Hub

| Document | Purpose |
| :--- | :--- |
| [CHANGELOG.md](./CHANGELOG.md) | SemVer release log (`v0.2.0`..`v0.3.4`) |
| [docs/VERSION_HISTORY.md](./docs/VERSION_HISTORY.md) | Deep architectural lineage and empirical lessons learned across every release |
| [docs/RESEARCH_v0.3.4_FLASH_TO_BANG.md](./docs/RESEARCH_v0.3.4_FLASH_TO_BANG.md) | 6-component agentic latency physics, `CoD`/`SoT`, `EMCON`, and `Auftragstaktik` synthesis |
| [docs/RESEARCH_v0.3.2_C2_EFFICIENCY.md](./docs/RESEARCH_v0.3.2_C2_EFFICIENCY.md) | Boyd OODA `Orient -> Act`, Link 16 delta/`CCIR`, and open-source benchmark study |
| [benchmarks/BENCHMARK_REPORT_v0.3.4.md](./benchmarks/BENCHMARK_REPORT_v0.3.4.md) | Complete `v0.3.4` benchmark tables (agentic 7-task, clean `t4`, Promptfoo 16-case, tuning pass) |
| [benchmarks/BENCHMARK_SPEC.md](./benchmarks/BENCHMARK_SPEC.md) | Engineering specification for tasks, runners, Frozen Baseline mode, and statistical controls |
| [benchmarks/history/INDEX.md](./benchmarks/history/INDEX.md) | Consolidated session transcript archive (`383` archived runs across `v0.2`..`v0.3.4`) |
| [examples/README.md](./examples/README.md) | Copy-pasteable mission playbooks (Tier-0 fix, `BRAA` audit, `TIE-OUT`, `/swarm`) |
| [HANDOFF_FOR_AI_AGENTS.md](./HANDOFF_FOR_AI_AGENTS.md) | Quick orientation and hard invariants for external AI coding agents and contributors |
| [SECURITY.md](./SECURITY.md) | Threat model, ROE boundaries, and GitHub Private Vulnerability Reporting |

---

## Repository Structure

<details>
<summary><strong>Inspect full directory tree</strong></summary>

```text
task-force/
├── .antigravity-plugin/marketplace.json   # Marketplace catalog metadata (v0.3.4)
├── .github/                               # Cross-platform CI, Issue Forms & PR template
├── plugin.json                            # Plugin manifest (v0.3.4)
├── hooks.json                             # Toggleable lifecycle hooks manifest
├── CHANGELOG.md                           # Keep a Changelog release log
├── CODE_OF_CONDUCT.md                     # Contributor Covenant v2.1
├── CONTRIBUTING.md                        # Contribution workflow, invariants & gates
├── CONTRIBUTORS.md                        # Maintainers & external audit credits
├── HANDOFF_FOR_AI_AGENTS.md               # Cross-platform AI agent development guide
├── SECURITY.md                            # Security policy & private vulnerability reporting
├── assets/
│   ├── logo-{light,dark}.svg              # Dual-theme geometric TF monogram
│   ├── wordmark-{light,dark}.svg          # Dual-theme transparent README wordmark
│   └── charts/*-{light,dark}.svg          # Reproducible pure-SVG benchmark charts
├── rules/AGENTS.md                        # Static C2 standing orders (1,642 B)
├── agents/                                # 10 specialist definitions w/ Shared KV Prefix
├── hooks/                                 # 3 pure-stdlib zero-LLM hooks (0/100 SAFE)
├── examples/                              # 3 copy-pasteable real-world mission playbooks
├── docs/                                  # Version history & C2/latency research papers
├── skills/spec-ops/
│   ├── SKILL.md                           # Core doctrine, CoD/SoT, Spawn Gate, PACE (3,418 B)
│   ├── references/                        # battle-drills.md, doctrine-comms.md, 9 domain packs
│   └── scripts/                           # text_hygiene.py & workflow_templates.py
├── scripts/                               # validate_package.py, test_hooks.py, toggle_hooks.py, generate_charts.py
└── benchmarks/                            # 16 tasks, 4 CLI runners, frozen baselines, 16-case Promptfoo
```

</details>

---

## Security & Rules of Engagement

- **Static Security Audit (NVIDIA SkillSpector):** `hooks/` scores **`0/100 LOW SAFE (0 Issues)`** and `skills/spec-ops` scores **`15/100 LOW SAFE`** (`0 CRITICAL`, `0 HIGH`, `0 TP1-TP4`).
- **Deterministic ROE Gate:** Enforced both doctrinally and by [`hooks/roe_gate.py`](./hooks/roe_gate.py) (`decision: "force_ask"`). No unit may run `git commit`, `git push`, `git config`, `gh repo create`, hardware flashing, or recursive force-deletes without explicit human release.
- **Vulnerability Reporting:** Report suspected security issues privately via GitHub Security Advisories as documented in [`SECURITY.md`](./SECURITY.md).

---

## Contributors

- **[Ridho Prastyojati (`@Ridhoja1`)](https://github.com/Ridhoja1)**: Creator & Maintainer (`v0.2.0`..`v0.3.4`)
- **[Tsaqif (`@karbonite03`)](https://github.com/karbonite03)**: External Security & Benchmark Audit, `v0.3.3` Hardening ([PR #1](https://github.com/Ridhoja1/task-force/pull/1))

See [CONTRIBUTORS.md](./CONTRIBUTORS.md), [CONTRIBUTING.md](./CONTRIBUTING.md), and [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md).

## License

MIT. See [LICENSE](./LICENSE).
