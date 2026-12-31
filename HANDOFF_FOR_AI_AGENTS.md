# AI Agent Handoff Guide (`task-force:spec-ops` v0.3.5)

This repository is a **self-contained, cross-platform development package** for the **`task-force`** multi-agent plugin (`spec-ops` C2 doctrine), including full Git history (`v0.2.0`..`v0.3.5`), zero-dependency multi-agent installers (`bin/cli.mjs`, `install.ps1`, `install.sh`), pure-stdlib Python CLI/SDK (`task_force/`), anti-slop GitHub Pages portal (`site/`), unified zero-LLM lifecycle hooks, GitHub Actions CI/Deployments, Frozen Baseline benchmarks, reproducible SVG charts, and consolidated test transcripts.

---

## 1. Quick Orientation (Read in Order)

1. **[`README.md`](./README.md):** Overview, visual benchmarks, Mermaid C2 architecture, 10-unit roster (`alpha`..`juliet`), Model PACE, and repo map.
2. **[`rules/AGENTS.md`](./rules/AGENTS.md)** & **[`skills/spec-ops/SKILL.md`](./skills/spec-ops/SKILL.md):** Core standing orders, `CoD`/`SoT`, Tier-0 Fast-Path, OODA Battle Drills, Spawn Gate, Link 16 delta/`CCIR`, `EMCON`, `BRAA`, ROE gates, and Model PACE.
3. **[`CHANGELOG.md`](./CHANGELOG.md)** & **[`docs/VERSION_HISTORY.md`](./docs/VERSION_HISTORY.md):** Release summary and architectural lineage from `v0.1` through `v0.3.5`.
4. **[`docs/RESEARCH_v0.3.4_FLASH_TO_BANG.md`](./docs/RESEARCH_v0.3.4_FLASH_TO_BANG.md)** & **[`docs/RESEARCH_v0.3.2_C2_EFFICIENCY.md`](./docs/RESEARCH_v0.3.2_C2_EFFICIENCY.md):** 6-component latency decomposition and military C2 / open-source research foundations.
5. **[`benchmarks/BENCHMARK_SPEC.md`](./benchmarks/BENCHMARK_SPEC.md):** Engineering contract for tasks (`t1`..`t16`), CLI runners (`agy`, `claude`, `codex`, `opencode`), Frozen Baseline tuning mode, and statistical reporting.

---

## 2. Hard Invariants (Must Pass After Every Edit)

- **LF Byte Budgets:** `rules/AGENTS.md <= 1,650 B`, `skills/spec-ops/SKILL.md <= 3,500 B`, `references/doctrine-comms.md <= 2,350 B`, every `agents/*.md <= 2,150 B`.
- **Agent Schema & Shared KV Prefix:** All 10 agents (`alpha.md`..`juliet.md`) MUST declare `model: inherit` and share a **100% byte-identical** `## C2 Core (Shared KV Prefix)` block; `agents/hotel.md` MUST remain strictly **READ-ONLY** (no `write_file` / `edit_file`).
- **Zero Binaries & Zero Leaks:** Never commit `.xlsx`, `.docx`, `.pdf`, `.pyc`, `__pycache__/`, local home paths, or API keys. Run Python with `python -B`; generate Office/PDF fixtures via `benchmarks/agentic/fixtures_gen.py` and benchmark charts as pure UTF-8 SVG via `scripts/generate_charts.py`.
- **Hooks Budget & Security (`0/100` SkillSpector):** Keep exactly 3 pure-stdlib scripts in `hooks/` (`ipb_map.py`, `bingo_watchdog.py`, `roe_gate.py`), `< 100 ms` each, toggleable via `TF_HOOKS=off`, with `roe_gate.py` fail-closed (`force_ask`).
- **Rules of Engagement (ROE):** Never execute `git commit`, `git push`, `git config`, `gh repo create`, hardware flash, or destructive deletes without explicit human approval.

---

## 3. Instant Verification Commands (`0` API Keys / `0` LLM Calls)

```bash
# 1. Manifests, byte budgets, Shared KV Prefix, hooks, charts, 0 leaks, 0 binaries
python -B scripts/generate_charts.py --check
python -B scripts/validate_package.py
agy plugin validate --strict .

# 2. Pure-stdlib Office/PDF fixtures, 16 tasks, 4 runners, rescore & frozen baseline
python -B benchmarks/agentic/fixtures_gen.py --selftest
python -B benchmarks/agentic/run_ab.py --selftest
python -B benchmarks/agentic/run_marathon.py --selftest
python -B benchmarks/promptfoo/run_promptfoo.py --selftest
node benchmarks/promptfoo/selftest_metrics.js

# 3. Unified lifecycle hooks regression suite (< 12 ms each)
python -B scripts/test_hooks.py
python -B scripts/toggle_hooks.py status
python -B benchmarks/archive_cleanup.py --selftest
```

---

## 4. Running Benchmarks (Frozen Baseline Tuning vs Full Release)

### Fast Iterative Tuning (`spec-ops` Only, `0` Baseline Calls, ~50% Faster)
```bash
# Option 1: Agentic (auto-loads benchmarks/baselines/agentic_agy_gemini-4-neon-high.json with SHA-256 freshness check)
python -B benchmarks/agentic/run_ab.py --runner agy --model gemini-4-neon-high --tier v034_latency --arms spec-ops --baseline-ref auto --archive-tag v0.3.4

# Option 2: Promptfoo 16-case tuning wrapper (sets PYTHONDONTWRITEBYTECODE=1, AGY_FAST_SWARM_RULES=0, auto-compares frozen baseline)
python -B benchmarks/promptfoo/run_promptfoo.py --mode tuning -j 4
```

### Cross-Platform & Full Release Validation
```bash
# Refresh frozen baseline only when model, CLI major version, task prompt, or grader changes
python -B benchmarks/agentic/run_ab.py --runner agy --model gemini-4-neon-high --tier v034_latency --arms baseline --save-baseline

# Multi-rep rotated release validation across any supported CLI (agy, claude, codex, opencode)
python -B benchmarks/agentic/run_ab.py --runner claude --model sonnet --tier new_v2 --arms baseline,brief,spec-ops --runs 3 --rotate
```
