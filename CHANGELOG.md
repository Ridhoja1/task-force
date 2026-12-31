# Changelog

All notable changes to **`task-force` (`spec-ops` C2 doctrine)** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/). For deep architectural rationale and empirical lessons learned across releases, see [`docs/VERSION_HISTORY.md`](./docs/VERSION_HISTORY.md).

## [0.3.5] - 2026-12-31

### Added
- **Zero-Bloat Multi-Platform Installers & GitHub Package (`@ridhoja1/task-force`):** Added pure Node.js ESM CLI (`bin/cli.mjs` + `package.json`, `"dependencies": {}`, `< 85 KB` allowlisted files) and native shell installers (`install.ps1` for Windows, `install.sh` for macOS/Linux) supporting Antigravity, Claude Code, OpenAI Codex, OpenCode, and Cursor with `--dry-run`, `--uninstall`, and pinned-tag inspection-first safety.
- **Zero-Dependency Python CLI & SDK (`task-force-c2`):** Added `pyproject.toml` (`dependencies = []`) and `task_force/` exposing `check_roe()`, `build_ipb_map()`, `sanitize_text()`, and CLI subcommands (`status`, `check-roe`, `ipb`, `sanitize`) directly over existing stdlib modules without code duplication.
- **GitHub Deployments & Checksummed Release Bundles:** Added `.github/workflows/pages.yml` (`Deployments: github-pages` deploying an anti-slop static documentation portal from `site/` to `https://ridhoja1.github.io/task-force/`) and `.github/workflows/release-packages.yml` (`Deployments: github-packages` + `Packages: @ridhoja1/task-force`, `Deployments: release-bundle` with `task-force-<tag>.tar.gz`, `.zip`, and `SHA256SUMS.txt`, plus opt-in `npm` and `pypi` jobs).
- **Enterprise `SECURITY.md` & Beginner-Friendly `README.md`:** Upgraded `SECURITY.md` with Response Policy targets, a complete Data-Flow & Privacy table (`0%` telemetry, `100%` local), Hook File-System & Execution Surface Inventory, Install & Supply-Chain Integrity guidance, and Known Scanner Warnings; added a beginner-friendly multi-platform `Install` section and *"Six Components, One Install"* switch matrix to `README.md`.

### Changed
- Preserved the verified `v0.3.4` LLM doctrine runtime behavior unchanged (`0 B` added to LLM prompt context); updated version headers, `scripts/validate_package.py` checks, and `.github/workflows/ci.yml` cross-platform smoke checks for `v0.3.5`.

## [0.3.4] - 2026-12-31

### Added
- **Flash-to-Bang Core Doctrine (`CoD`/`SoT` + `SHACK-STOP`):** Telegraphic internal reasoning steps (`<=5-8` words/step using symbols and `BRAA`), Skeleton-of-Thought parallel planning, immediate `SHACK` exit on `exit 0`, Tier-0 Trivial Fast-Path (`<=1` file / `<20` LOC replies in `1-3` lines `<=250c`), and top-4 inline micro-contracts (`PATCH`, `TIE-OUT`, `IG`, `DELTA`) directly in `SKILL.md`.
- **Emission Control & Tactical Protocols:** `EMCON-1` (bounded CLI stdout and targeted reads for `>800`-line files), `EMCON-VISUAL` (offload bulk images past `120k` context), `Auftragstaktik` (`BOUNDS`) with `TOT` straggler cut-off, and 4-slot `BRAA` fault vectors (`FILE:LINE | SYMBOL | FAULT | FIX`).
- **Byte-Identical Shared KV Prefix Across All 10 Agents:** Unified `## C2 Core (Shared KV Prefix)` block across `agents/alpha.md`..`juliet.md`, enforced by `scripts/validate_package.py`.
- **Upgraded 3-Hook Architecture (`0` Extra Processes, SkillSpector `0/100 LOW SAFE`):**
  - `hooks/ipb_map.py`: automatic compact 2-line scope mode when a sibling `agy-fast` plugin is detected (`TF_IPB_MODE=auto|compact|full`).
  - `hooks/bingo_watchdog.py`: 2-stage fuel gate (`JOKER` `85k` -> `BINGO` `120k`), real-schema `WINCHESTER` 3-consecutive-tool-error loop breaker (`GENERIC` `Command exited with code N.`, `status: ERROR`, `ERROR_MESSAGE`), and per-idle-gap `CACHE-TTL` (`>=240s`) reminder.
- **Frozen Baseline Reference Harness & Latency Suite (`t13`..`t16`):** Added `benchmarks/baselines/*.json` with SHA-256 prompt/test staleness checks, `run_ab.py --baseline-ref auto` / `--save-baseline`, `v034_latency` preset (`16` total tasks), 6-component telemetry, `tests_v034.yaml` (`16` Promptfoo cases), `promptfooconfig.tuning.yaml`, and `benchmarks/promptfoo/run_promptfoo.py` (`PYTHONDONTWRITEBYTECODE=1`, `AGY_FAST_SWARM_RULES=0`, automatic frozen-baseline delta table).
- **Enterprise Repo Assets & Playbooks:** Dual-theme anti-slop geometric SVG brand mark (`assets/logo-{light,dark}.svg`, `assets/wordmark-{light,dark}.svg`), reproducible pure-stdlib SVG benchmark chart generator (`scripts/generate_charts.py`, `assets/charts/*-{light,dark}.svg`), `docs/RESEARCH_v0.3.4_FLASH_TO_BANG.md`, `benchmarks/BENCHMARK_REPORT_v0.3.4.md`, and `examples/` mission playbooks.

### Changed
- Compressed core doctrine within strict LF byte budgets (`rules/AGENTS.md` `1,642 B <= 1,650 B`, `skills/spec-ops/SKILL.md` `3,418 B <= 3,500 B`, `doctrine-comms.md` `2,270 B <= 2,350 B`).
- Updated `benchmarks/agentic/runners/agy_runner.py` and `benchmarks/promptfoo/agy_provider.py` to set `AGY_FAST_SWARM_RULES=0` and `AGY_FAST_AUTO_UPDATE=off` for clean read-only workspace isolation.

### Fixed
- Calibrated `WINCHESTER` error-streak detection and `retry_streaks_count` telemetry to Antigravity's actual `transcript.jsonl` event schema.
- Fixed `CACHE-TTL` debounce in `hooks/bingo_watchdog.py` to track `int(last_ts)` so it fires once per idle gap rather than silencing permanently after the first idle gap.
- Eliminated Promptfoo `__pycache__` validation leaks via `run_promptfoo.py`.

## [0.3.3] - 2026-12-22

### Security & Hardening
- Merged external security and benchmark audit (`@karbonite03`, PR #1) plus PR #2 hardening.
- Upgraded `hooks/roe_gate.py` to fail-closed `decision: "force_ask"` with expanded bypass coverage (`git -C`/`--no-pager`/`reset --hard`/`clean -f`, PowerShell/cmd destructive deletes, extra hardware flashers, `manage_task` stdin) and ReDoS bounds while preserving SkillSpector `0/100 LOW SAFE`.
- Added `python3` fallback in `hooks.json`, dynamic `8 MB` tail scan in `hooks/bingo_watchdog.py`, hardware/Office extensions and `300+` cap reporting in `hooks/ipb_map.py`, and `--installed` support in `scripts/toggle_hooks.py`.

### Added
- Cross-platform GitHub Actions CI (`.github/workflows/ci.yml` on `ubuntu-latest` and `windows-latest`), `.gitattributes` LF parity, `CODE_OF_CONDUCT.md`, `CONTRIBUTING.md`, `CONTRIBUTORS.md`, `SECURITY.md`, GitHub Issue Forms, and PR template.
- Windows `TemporaryDirectory(..., ignore_cleanup_errors=True)` cleanup parity across benchmark runners.

## [0.3.2] - 2026-12-22

### Added
- Boyd OODA `Orient -> Act` Battle Drills (`BD-1`..`BD-6`), Link 16 delta/`CCIR` (`PIR`/`FFIR`) typed return contracts, and `ATP 1-02.1` control codes (`TALLY`, `NO JOY`, `SHACK`, `ABORT`, `PLAYTIME`).
- 3 toggleable zero-LLM lifecycle hooks (`ipb-map` Smart Gate, `bingo-watchdog`, `roe-gate`).
- Portable Test Suite v2 (`12` tasks with pure-stdlib `.xlsx`/`.docx`/`%PDF-1.4` fixtures, `4` CLI runners `agy`/`claude`/`codex`/`opencode`, `brief` control arm, multi-provider Promptfoo configs, and `benchmarks/BENCHMARK_SPEC.md`).

## [0.3.1] - 2026-12-19

### Added
- Expanded modular roster from 8 to 10 units (`+india` J8 Finance/Quant, `+juliet` J2/J3 Deep Synthesis and `BINGO` Steward) and added 4 non-engineering domain packs (`finance-accounting`, `science-research`, `business-strategy`, `long-horizon-ops`).
- Default Neon/Helium Model PACE (`gemini-4-neon-high` parent, `gemini-helium-xhigh` `/swarm` workers) and recursive thinking/cache/reread telemetry (`t6`..`t8`, `run_marathon.py`).

## [0.3.0] - 2026-12-08

### Changed
- Enforced strict Subagent Spawn Gate (`0` subagents on `<=3` small files / `<150` LOC) and compressed ACP-125 radio lexicon (`-59.5%`).
- Added isolated baseline benchmarking and consolidated transcript archiving (`benchmarks/archive_cleanup.py`).

## [0.2.0] - 2026-12-08

### Added
- Initial `task-force:spec-ops` F3EAD + ACP-125 C2 release with 8 units (`alpha`..`hotel`), exclusive hardware/CAD locks, read-only `hotel` auditor, and 5 engineering domain packs.
