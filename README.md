<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/wordmark-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/wordmark-light.svg" />
  <img src="./assets/wordmark-dark.svg" alt="Task Force: spec-ops C2 Doctrine v0.3.5" width="480" height="96" />
</picture>

<p>
  <strong>Multi-agent NATO C2 doctrine and zero-LLM lifecycle guardrails for AI coding agents.</strong><br />
  Cut internal thinking latency, bound token waste, and enforce fail-closed safety gates with zero runtime dependencies.
</p>

<p>
  <a href="./CHANGELOG.md"><img src="https://img.shields.io/badge/version-v0.3.5-D97706?style=flat-square&labelColor=111318" alt="Version v0.3.5" /></a>
  <a href="https://ridhoja1.github.io/task-force/"><img src="https://img.shields.io/badge/docs-GitHub_Pages-1E293B?style=flat-square&labelColor=111318" alt="Documentation Site" /></a>
  <a href="https://github.com/Ridhoja1/task-force/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/Ridhoja1/task-force/ci.yml?branch=main&style=flat-square&label=CI&labelColor=111318" alt="CI Status" /></a>
  <a href="./SECURITY.md"><img src="https://img.shields.io/badge/SkillSpector_Hooks-0%2F100_SAFE-16A34A?style=flat-square&labelColor=111318" alt="SkillSpector Hooks 0/100 SAFE" /></a>
  <a href="#six-components-one-install"><img src="https://img.shields.io/badge/runtime_deps-0_stdlib-475569?style=flat-square&labelColor=111318" alt="Zero Runtime Dependencies" /></a>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/license-MIT-475569?style=flat-square&labelColor=111318" alt="MIT License" /></a>
</p>

<p>
  <a href="#install">Install</a> &middot;
  <a href="#six-components-one-install">Components</a> &middot;
  <a href="#benchmarks--version-progression">Benchmarks</a> &middot;
  <a href="#architecture">Architecture</a> &middot;
  <a href="#unit-roster-alpha--juliet">Unit Roster</a> &middot;
  <a href="./examples/README.md">Examples</a> &middot;
  <a href="https://ridhoja1.github.io/task-force/">Docs Site</a> &middot;
  <a href="./SECURITY.md">Security</a> &middot;
  <a href="./CHANGELOG.md">Changelog</a>
</p>

</div>

---

## Verified Impact (`v0.3.4` / `v0.3.5` Runtime Core)

| Thinking Tokens | Total Output Tokens | End-to-End Wall Time | Promptfoo Suite | Hooks Security |
| :---: | :---: | :---: | :---: | :---: |
| **-72.6%**<br><sub>`18,227 -> 5,002` tok (7-task)</sub> | **-55.9%**<br><sub>`30,138 -> 13,291` tok (7-task)</sub> | **-36.7%**<br><sub>`281.97s -> 178.37s` (`7/7` pass)</sub> | **16/16 (100%)**<br><sub>Both `core` & `strict radio` (`-55.4%` think)</sub> | **0/100 SAFE**<br><sub>NVIDIA SkillSpector (`0` issues, `0` deps)</sub> |

<sub>Measured on Antigravity CLI (`agy`) with `gemini-4-neon-high`, isolated baseline (`task-force` disabled during baseline), recursive parent + subagent token accounting, and deterministic graders. `v0.3.4` tuning metrics are `n=1` runs compared against a SHA-256 verified frozen baseline snapshot (`v0.3.5` preserves the verified `v0.3.4` doctrine runtime unchanged); see <a href="./benchmarks/BENCHMARK_REPORT_v0.3.4.md">full report and caveats</a>.</sub>

---

## Install

Works on **Windows, macOS, and Linux** across **Antigravity (`agy`)**, **Claude Code**, **OpenAI Codex**, **OpenCode**, and **Cursor** with zero external runtime dependencies and 0% telemetry.

### Fastest Setup (Pick Your Platform)

| Platform | Command | What It Installs |
| :--- | :--- | :--- |
| **Antigravity (`agy` CLI & IDE)** *(recommended)* | `agy plugin install https://github.com/Ridhoja1/task-force.git` | Full plugin: rules, 10 agents, `spec-ops` skill, 3 zero-LLM hooks |
| **30+ Agents via Vercel `skills` CLI** *(Claude, Codex, Cursor, OpenCode)* | `npx skills add Ridhoja1/task-force --skill spec-ops` | `spec-ops` doctrine skill, Battle Drills, 9 domain packs |
| **Inspection-First Clone (Windows PowerShell)** | `git clone --branch v0.3.5 --depth 1 https://github.com/Ridhoja1/task-force.git && cd task-force && powershell -ExecutionPolicy Bypass -File .\install.ps1 -DryRun` | Auto-detects installed agent dirs; previews paths before writing (`-Target auto` to install, `-Uninstall` to remove) |
| **Inspection-First Clone (macOS / Linux)** | `git clone --branch v0.3.5 --depth 1 https://github.com/Ridhoja1/task-force.git && cd task-force && sh ./install.sh --dry-run` | Auto-detects installed agent dirs; previews paths before writing (`--target auto` to install, `--uninstall` to remove) |
| **GitHub Package (`@ridhoja1/task-force`, 0 npm deps)** | `npm config set @ridhoja1:registry https://npm.pkg.github.com && npx @ridhoja1/task-force@0.3.5 --dry-run` | Zero-dependency Node.js CLI installer (`< 85 KB`, `--target agy\|claude\|codex\|opencode\|cursor\|all`) |
| **Python CLI & SDK (`task-force-c2`, 0 pip deps)** | `pip install git+https://github.com/Ridhoja1/task-force.git@v0.3.5` | Pure-stdlib `task-force-c2` CLI (`check-roe`, `ipb`, `sanitize`, `status`) & Python SDK (`from task_force import check_roe, build_ipb_map, sanitize_text`) |

> **Zero-trust / air-gapped environments:** Download `task-force-v0.3.5.tar.gz` or `.zip` and verify `SHA256SUMS.txt` directly from [GitHub Releases](https://github.com/Ridhoja1/task-force/releases/tag/v0.3.5). See [SECURITY.md](./SECURITY.md) for data-flow and supply-chain details.

### First Invocation

```text
# Default C2 invocation (Neon High parent + Helium XHigh /swarm workers)
/task-force:spec-ops Reconcile Q4 ledger CSVs against invoices using Decimal math and emit a tied-out report.

# Multi-agent swarm with explicit model pair override
/task-force:spec-ops [gemini-4-neon-high/gemini-helium-xhigh] /swarm Synthesize 2020+ IEEE/ScienceDirect papers and maintain findings_ledger.md.
```

See [`examples/`](./examples/README.md) for complete copy-pasteable mission playbooks (Tier-0 bugfix, `BRAA` security audit, `TIE-OUT` accounting reconciliation, and multi-wave `/swarm` synthesis).

---

## Six Components, One Install

Every runtime mechanism is modular and independently switchable. None require a background daemon, API key, or external library.

| Component | What It Does | Measured / Verified | Switch / Control |
| :--- | :--- | :--- | :--- |
| **`CoD`/`SoT` Doctrine** | Telegraphic internal reasoning (`<=5-8w/step`), Tier-0 Fast-Path (`<=250c` for 1-file fixes), `SHACK-STOP` early exit, and inline `PATCH`/`TIE-OUT`/`IG`/`DELTA` micro-contracts | **-72.6%** thinking tokens, **-55.9%** output tokens, **-36.7%** wall time (7-task) | Invoke via `/task-force:spec-ops` |
| **10-Unit Shared-KV Roster** | Specialist units `alpha`..`juliet` with a byte-identical `## C2 Core (Shared KV Prefix)`, Spawn Gate (`0` subagents on small tasks), `Auftragstaktik` (`BOUNDS` + `TOT`), and read-only `hotel` | **0** false over-spawns; 10/10 Shared KV Prefix parity verified in CI | Automatic via Spawn Gate (`<=3` small files -> HQ direct) |
| **`ipb-map` Hook** | `SessionStart` workspace terrain scope map (`>=4` files or `>=15 KB`); auto-compacts to a 2-line scope header when sibling `agy-fast` is installed | `~9 ms` runtime; **0/100** SkillSpector SAFE | `TF_HOOK_IPB=0` or `TF_IPB_MODE=auto\|compact\|full` |
| **`bingo-watchdog` Hook** | `PreInvocation` 3-in-1 guard: 2-stage fuel gate (`JOKER` `85k` -> `BINGO` `120k`), real-schema `WINCHESTER` 3-error breaker, and per-idle-gap `CACHE-TTL` (`>=240s`) | `~7 ms` runtime; verified live on Antigravity `transcript.jsonl` | `TF_HOOK_BINGO=0`, `TF_HOOK_WINCHESTER=0`, `TF_JOKER_TOKENS` |
| **`roe-gate` Hook** | `PreToolUse` fail-closed `decision: "force_ask"` safety gate on irreversible git, GitHub, hardware flash, and recursive delete commands | `0.03 ms`; 27-blocked / 11-allowed matrix + ReDoS bounded | `TF_HOOK_ROE=0` or `TF_HOOKS=off` |
| **9 Domain Packs** | On-demand checklists for finance/accounting, science, SLR, business strategy, long-horizon ops, physics, CAD, FEA/CFD, and FPGA | **0 B** base token overhead until explicitly matched | Loaded on demand from `skills/spec-ops/references/domains/` |

```powershell
# Inspect or toggle bundled lifecycle hooks (--installed targets the copy loaded by agy)
python -B scripts/toggle_hooks.py status --installed
python -B scripts/toggle_hooks.py off --only ipb-map --installed
python -B scripts/toggle_hooks.py on --installed
```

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

### Release Progression Matrix (`v0.3.0` -> `v0.3.5`)

| Metric | `v0.3.0` | `v0.3.1` | `v0.3.2` | `v0.3.3` | `v0.3.4` / `v0.3.5` (Current) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Core Footprint (`AGENTS` / `SKILL`)** | `1,451 B` / `3,367 B` | `1,873 B` / `4,158 B` | `1,643 B` / `3,496 B` | `1,643 B` / `3,496 B` | **`1,642 B` / `3,418 B`** |
| **Roster / Hooks / Distribution** | `8 / 0 / git` | `10 / 0 / git` | `10 / 3 / git` | `10 / 3 + CI` | **`10 (Shared KV) / 3 Unified + Pages + Pkg + SDK`** |
| **Agentic Output Delta vs Baseline** | `-10.7%` | `-21.0%` | `-8.5%` (`t9`..`t12`) | `-14.1%` (5-task) | **`-55.9%` (7-task tuned)** |
| **Agentic Thinking Delta vs Baseline** | n/a | `-35.4%` | `-47.6%` (`hooks OFF`) | `-23.7%` (5-task) | **`-72.6%` (7-task tuned)** |
| **Agentic Wall Time Delta** | `-27.3%` | `-13.0%` | `-6.6%` (`t9`..`t12`) | `-21.2%` (5-task) | **`-36.7%` (`-50.9%` vs `v0.3.3` core 3)** |
| **Promptfoo Pass (`core` / `radio`)** | `6/6` / `6/6` | `10/10` / `10/10` | `11/12` / `12/12` | `11/12` / `12/12` | **`16/16` / `16/16` (`100%`)** |
| **Promptfoo Thinking Cut (`radio`)** | n/a | n/a | n/a | `-5.9%` (`12` cases) | **`-55.4%` (`16` cases, 9.4x jump)** |

> **Methodological Transparency:** All `v0.3.2`..`v0.3.4` live runs are `n=1` verification runs (`383` total archived transcripts across `v0.2`..`v0.3.4`). `v0.3.5` adds distribution, installers, Pages, Python CLI/SDK, and `SECURITY.md` with zero changes to LLM doctrine behavior. Multi-rep rotated statistical validation (`--runs 3 --rotate`) under clean-home isolation is scheduled for `v0.4.0`.

### Offline Validation & Frozen Baseline Benchmarking

```powershell
# 1. Offline validation suite (0 LLM calls, 0 API keys)
python -B scripts/generate_charts.py --check
python -B scripts/validate_package.py
agy plugin validate --strict .
python -B scripts/test_hooks.py
node bin/cli.mjs --dry-run --target all
python -B -m task_force.cli status
python -B benchmarks/agentic/run_ab.py --selftest
python -B benchmarks/promptfoo/run_promptfoo.py --selftest
node benchmarks/promptfoo/selftest_metrics.js

# 2. Fast tuning run: spec-ops ONLY vs SHA-256 frozen baseline (~50% faster, 0 baseline calls)
python -B benchmarks/agentic/run_ab.py --runner agy --model gemini-4-neon-high --tier v034_latency --arms spec-ops --baseline-ref auto --archive-tag v0.3.5
python -B benchmarks/promptfoo/run_promptfoo.py --mode tuning -j 4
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

## Documentation Hub

| Document | Purpose |
| :--- | :--- |
| [Documentation Portal (GitHub Pages)](https://ridhoja1.github.io/task-force/) | Interactive platform installer picker, dual-theme charts, and overview |
| [SECURITY.md](./SECURITY.md) | Data-Flow & Privacy table, hook I/O inventory, supply-chain integrity, scanner disclosures |
| [CHANGELOG.md](./CHANGELOG.md) | SemVer release log (`v0.2.0`..`v0.3.5`) |
| [docs/VERSION_HISTORY.md](./docs/VERSION_HISTORY.md) | Deep architectural lineage and empirical lessons learned across every release |
| [docs/RESEARCH_v0.3.4_FLASH_TO_BANG.md](./docs/RESEARCH_v0.3.4_FLASH_TO_BANG.md) | 6-component agentic latency physics, `CoD`/`SoT`, `EMCON`, and `Auftragstaktik` synthesis |
| [docs/RESEARCH_v0.3.2_C2_EFFICIENCY.md](./docs/RESEARCH_v0.3.2_C2_EFFICIENCY.md) | Boyd OODA `Orient -> Act`, Link 16 delta/`CCIR`, and open-source benchmark study |
| [benchmarks/BENCHMARK_REPORT_v0.3.4.md](./benchmarks/BENCHMARK_REPORT_v0.3.4.md) | Complete benchmark tables (agentic 7-task, clean `t4`, Promptfoo 16-case, tuning pass) |
| [benchmarks/BENCHMARK_SPEC.md](./benchmarks/BENCHMARK_SPEC.md) | Engineering specification for tasks, runners, Frozen Baseline mode, and statistical controls |
| [benchmarks/history/INDEX.md](./benchmarks/history/INDEX.md) | Consolidated session transcript archive (`383` archived runs across `v0.2`..`v0.3.4`) |
| [examples/README.md](./examples/README.md) | Copy-pasteable mission playbooks (Tier-0 fix, `BRAA` audit, `TIE-OUT`, `/swarm`) |
| [HANDOFF_FOR_AI_AGENTS.md](./HANDOFF_FOR_AI_AGENTS.md) | Quick orientation and hard invariants for external AI coding agents and contributors |

---

## Repository Structure

<details>
<summary><strong>Inspect full directory tree</strong></summary>

```text
task-force/
├── .antigravity-plugin/marketplace.json   # Marketplace catalog metadata (v0.3.5)
├── .github/                               # Cross-platform CI, Pages, Release Packages, Issue/PR templates
├── plugin.json                            # Plugin manifest (v0.3.5)
├── hooks.json                             # Toggleable lifecycle hooks manifest
├── package.json                           # Zero-dep @ridhoja1/task-force GitHub Package manifest
├── pyproject.toml                         # Zero-dep task-force-c2 Python CLI & SDK manifest
├── bin/cli.mjs                            # Zero-dep Node.js multi-agent installer CLI
├── install.ps1 / install.sh               # Native Windows & POSIX multi-agent installers
├── task_force/                            # Pure-stdlib Python CLI & SDK (check_roe, build_ipb_map, sanitize_text)
├── site/                                  # Anti-slop static GitHub Pages documentation portal
├── CHANGELOG.md                           # Keep a Changelog release log
├── SECURITY.md                            # Enterprise security, privacy, data-flow & scanner disclosures
├── CODE_OF_CONDUCT.md / CONTRIBUTING.md / CONTRIBUTORS.md / HANDOFF_FOR_AI_AGENTS.md
├── assets/                                # Dual-theme SVG logo, wordmark & 6 reproducible SVG charts
├── rules/AGENTS.md                        # Static C2 standing orders (1,642 B)
├── agents/                                # 10 specialist definitions w/ Shared KV Prefix
├── hooks/                                 # 3 pure-stdlib zero-LLM hooks (0/100 SAFE)
├── examples/                              # 3 copy-pasteable real-world mission playbooks
├── docs/                                  # Version history & C2/latency research papers
├── skills/spec-ops/                       # SKILL.md (3,418 B), Battle Drills, comms, 9 domain packs, scripts
├── scripts/                               # validate_package.py, test_hooks.py, toggle_hooks.py, generate_charts.py
└── benchmarks/                            # 16 tasks, 4 CLI runners, frozen baselines, 16-case Promptfoo
```

</details>

---

## Contributors

- **[Ridho Prastyojati (`@Ridhoja1`)](https://github.com/Ridhoja1)**: Creator & Maintainer (`v0.2.0`..`v0.3.5`)
- **[Tsaqif (`@karbonite03`)](https://github.com/karbonite03)**: External Security & Benchmark Audit, `v0.3.3` Hardening ([PR #1](https://github.com/Ridhoja1/task-force/pull/1))

See [CONTRIBUTORS.md](./CONTRIBUTORS.md), [CONTRIBUTING.md](./CONTRIBUTING.md), and [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md).

## License

MIT. See [LICENSE](./LICENSE).
