# Version History & Architectural Lineage (`v0.1` → `v0.3.3`)

Complete record of architectural changes, empirical benchmark findings, bug fixes, and lessons learned across every iteration of **`task-force:spec-ops`**.

---

## Summary Matrix (`v0.1` → `v0.3.3`)

| Version | Date | Key Milestone | Core Footprint (`AGENTS` / `SKILL`) | Roster / Hooks / Packs | Headline Empirical Result |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **`v0.1`** | 2026-12-07 | Initial prototype (`research-taskforce`) | Prototyping | 8 / 0 / 5 | Concept validation of NATO C2 & hardware lock isolation |
| **`v0.2.0`** *(tag)* | 2026-12-08 | First `task-force:spec-ops` F3EAD + ACP-125 build | `1,835 B` / `4,632 B` | 8 / 0 / 5 | Exposed 3 bugs: over-dispatch (`4` subagents, `+60.6%` tokens), verbose ASCII templates, unisolated baseline |
| **`v0.3.0`** *(tag)* | 2026-12-08 | Strict Spawn Gate + Compressed ACP-125 Radio + Isolated Baseline | `1,451 B` / `3,367 B` | 8 / 0 / 5 | Promptfoo `6/6` (`-67.2%` chars, `-20.5%` lat); Agentic `-10.7%` out tok, `-27.3%` time, `0` over-spawns |
| **`v0.3.1`** *(tag)* | 2026-12-19 | 10-Unit Generalist Roster (`+india`, `+juliet`) + Neon/Helium PACE + Multi-Domain Suite | `1,873 B` / `4,158 B` | 10 / 0 / 9 | Agentic 5-task `-21.0%` out, `-35.4%` think, `-13.0%` time (Accounting `t6`: `-50.7%` out, `-46.4%` time); Promptfoo `10/10` (`-57.9%` chars) |
| **`v0.3.2`** *(tag)* | 2026-12-22 | OODA Battle Drills + Link 16 Delta/`CCIR` + 3 Zero-LLM Hooks (Smart Gate) + Portable Test Suite v2 | `1,643 B` / `3,496 B` | 10 / 3 / 9 + 6 Drills | `hooks OFF` cut `v0.3.1` out `-32.6%`, think `-47.6%`, time `-22.9%`; Promptfoo `12/12`; Run 1 (`t9`–`t12`): `-8.5%` out, `-6.6%` time |
| **`v0.3.3`** *(tag)* | 2026-12-22 | Post-Audit Hardening (PR #1 `@karbonite03` + PR #2 + Windows Cleanup Parity) + Cross-Platform CI | **`1,643 B` / `3,496 B`** | **10 / 3 (`force_ask`) / 9 + 6 Drills** | Full 5-task `hooks ON` beat `baseline` (`-14.1%` out, `-21.2%` time) & `hooks OFF` (`-4.8%` out, `-16.9%` time); `t9`–`t12` `4/4` PASS (`-9.7%` out, `-11.9%` time; `t9` Office `-31.8%` tok); Promptfoo `12/12` strict radio (`-19.5%` comp tok); CI PASS |

---

## Detailed Release Notes & Key Lessons Learned

### `v0.2.0` — Alpha Baseline (`28` Archived Sessions in `benchmarks/history/v0.2.md`)
- Established the modular NATO phonetic structure (`alpha`–`hotel`), exclusive stateful locks (`GUI-CAD`, `GUI-SIM`, `GUI-HW`/`COM`), `READ-ONLY` `hotel` auditor, and F3EAD stages.
- **Empirical Failures Diagnosed:**
  1. Subagents were spawned on a small 3-file coding task (`t2_parallel_3mod`), paying `4×` cold-start tax (`+60.6%` tokens).
  2. Ceremonial multi-line ASCII radio blocks bloated outputs (`+20.3%` chars vs baseline).
  3. Global `task-force` plugin rules leaked into `--disable-slash-commands` baseline runs, invalidating A/B comparisons.

### `v0.3.0` — Verified Compression & Isolation (`24` Archived Sessions in `benchmarks/history/v0.3.md`)
- Introduced the **Subagent Spawn Gate** (`<= 3` small files / `< 150` LOC / `<= 6` tool calls run direct in HQ with `0` subagents).
- Cut `doctrine-comms.md` by `-59.5%` (`3,950 B -> 1,601 B`) with strict `<= 8` lines / `<= 800c` (`1,200c` cap) wire rules.
- Added clean baseline isolation (`agy plugin disable task-force` during baseline, auto-restored in `finally:`) and consolidated `benchmarks/archive_cleanup.py`.
- Report: [`benchmarks/BENCHMARK_REPORT_v0.3.md`](../benchmarks/BENCHMARK_REPORT_v0.3.md).

### `v0.3.1` — Generalist 10-Unit Expansion & Neon/Helium PACE (`40` Archived Sessions in `benchmarks/history/v0.3.1.md`)
- Generalized `alpha`–`hotel` beyond engineering and added **`india`** (J8 Finance, Accounting & Quantitative Analytics) and **`juliet`** (J2/J3 Deep Synthesis & Long-Horizon `BINGO` Steward) plus 4 on-demand domain packs (`finance-accounting`, `science-research`, `business-strategy`, `long-horizon-ops`).
- Verified empirically via `agy plugin validate` that `agents/*.md` frontmatter only accepts the 4-tier enum (`inherit|pro|flash|flash_lite`); retained `model: inherit` on all 10 agents while pinning `gemini-4-neon-high` (parent) + `gemini-helium-xhigh` (workers) natively via `/swarm`.
- Added thinking-token estimation, cache-hit %, turn latency `P50`/`P95`, and `reread_waste` telemetry plus `t6`–`t8`, `run_marathon.py`, and Promptfoo Cases `7`–`10`.
- Report: [`benchmarks/BENCHMARK_REPORT_v0.3.1.md`](../benchmarks/BENCHMARK_REPORT_v0.3.1.md).

### `v0.3.2` — OODA Reflex C2, Smart-Gate Zero-LLM Hooks & Portable Test Suite v2 (`71` Archived Sessions in `benchmarks/history/v0.3.2.md`)
- **Bottleneck Discovery:** Raw `v0.3.1` telemetry proved `50%–89.9%` of output tokens & wall time came from internal thinking deliberation (`MDMP` over-thinking), not visible text.
- **Doctrinal Upgrades:** Applied Boyd OODA *Implicit Guidance & Control* (`Orient -> Act`), 6 pre-wired Battle Drills (`BD-1`..`BD-6`), `RDSP` delta `FRAGO`, Link 16 delta/`CCIR` (`PIR`/`FFIR`) typed return contracts, 5 `ATP 1-02.1` control codes (`TALLY`, `NO JOY`, `SHACK`, `ABORT`, `PLAYTIME`), and compressed `rules/AGENTS.md` (`-12.3%`) & `SKILL.md` (`-15.9%`).
- **3 Default-ON Zero-LLM Hooks (`hooks.json`, SkillSpector `0/100 SAFE`):**
  - `ipb_map.py` (`SessionStart`, `7.5 ms`): Initial ungated test exposed a false `sub=3` fan-out on 6 tiny files (`t7`); tuning a **Smart Gate (`MIN_FILES=4` or `>= 15 KB` + explicit `SCOPE: N files, X.X KB, small -> HQ direct` header)** cut `t7` from `173.99s -> 46.46s` and `t8` to `44.60s` (`-23.6%` vs `hooks OFF`).
  - `bingo_watchdog.py` (`PreInvocation`, `6.7–11.8 ms`): Verified firing live on high-context sessions (`>= 120k` tok) with per-bucket debouncing.
  - `roe_gate.py` (`PreToolUse`, `0.02–0.03 ms`): Deterministic `decision: "ask"` on irreversible `run_command` actions.
- **Portable Test Suite v2 & Cross-Platform Compatibility:**
  - Added harness-agnostic Model PACE tier mapping for Claude/Codex/OpenCode/OSS.
  - Built pure-stdlib `fixtures_gen.py` (`.xlsx`/`.docx`/`%PDF-1.4`), expanded `tasks.py` to `12` tasks (`+t9` Office, `+t10` Design/WCAG/SVG, `+t11` 12-paper Heavy SLR, `+t12` 12-file 3-subsystem Refactor), added pluggable `runners/` (`agy`, `claude`, `codex`, `opencode`), `--runs N`/`--rotate`/`--rescore`/`brief`, multi-provider Promptfoo configs (`claude`, `openai`, `ollama`, `multi`), runtime Python execution in `metrics.js`, and [`benchmarks/BENCHMARK_SPEC.md`](../benchmarks/BENCHMARK_SPEC.md).
- Report: [`benchmarks/BENCHMARK_REPORT_v0.3.2.md`](../benchmarks/BENCHMARK_REPORT_v0.3.2.md).

### `v0.3.3` — Post-Audit Security Hardening, CI & Windows Parity (`84` Archived Sessions in `benchmarks/history/v0.3.3.md`)
- **External Audit & PR #1 (`@karbonite03` + Claude):** Closed 14 defects across hooks (`roe_gate` `force_ask` + wider git/PowerShell/cmd/flash/`manage_task` coverage + anti-ReDoS, `python3` fallback, `8 MB` tail in `bingo_watchdog`, hardware/firmware/Office extensions & `300+` marker in `ipb_map`), helpers (`toggle_hooks --installed`, broader leak/hook checks in `validate_package`, UTF-8-safe `text_hygiene`), and benchmarks (stricter `t1`/`t11`/`code_minimal`/`roe_block` graders, timeout capture, hooks restore, Codex `--sandbox workspace-write`).
- **PR #2 & `v0.3.3` Release Hardening:** Preserved `hooks/` SkillSpector `0/100 LOW SAFE` by moving the 27-vector destructive test matrix to `scripts/test_hooks.py`; made `roe_gate` fail closed on unexpected errors; fixed `ipb_map` truncated `size_hint`; added `.gitattributes` + LF-normalized byte budgets; added cross-platform GitHub Actions CI (`.github/workflows/ci.yml`); fixed Windows `TemporaryDirectory` cleanup locks (`ignore_cleanup_errors=True`); and verified zero performance regression across 59 live runs.
- Report: [`benchmarks/BENCHMARK_REPORT_v0.3.3.md`](../benchmarks/BENCHMARK_REPORT_v0.3.3.md).

---

## Candidate Roadmap for `v0.4.0` (Incorporating `v0.3.2` External Audit)

1. **Clean-Home Isolated Statistical Re-Benchmark:** Isolate baseline runs under a clean `HOME`/`USERPROFILE` or container (so disabled plugin files are never on disk) and execute `--runs 3 --rotate --arms baseline,brief,spec-ops,spec-ops-nohooks` across Antigravity (`Gemini`), Claude Code (`Sonnet`/`Haiku`), OpenAI Codex (`GPT`), and local Ollama (`Qwen3`/`DeepSeek`).
2. **Least-Privilege Toolsets & Hard Read-Only `hotel`:** Narrow per-agent tool lists (e.g., `alpha` scouting tools) and investigate hard read-only enforcement for `hotel` beyond instruction-level constraints; extend ROE gate coverage to MCP write tools.
3. **Stronger Semantic Graders & Plugin Packaging:** Harden keyword graders (`t4`, `t7`) against negation/denial responses, add optional LLM-as-a-judge completeness checks, decouple `benchmarks/` history from the installed plugin footprint, and refine `text_hygiene.py` risk scoring & Unicode handling (emoji/ZWJ preservation).
4. **Cross-Harness Packaging:** Evaluate native Claude Code / OpenCode plugin manifests alongside Antigravity `plugin.json` for 1-command cross-harness installation.
