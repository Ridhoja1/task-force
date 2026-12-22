# AI Agent Handoff Guide — `task-force:spec-ops` (`v0.3.3`)

This repository is a **self-contained, cross-platform development package** for the **`task-force`** multi-agent plugin (`spec-ops` C2 doctrine), including full Git commit/tag history (`v0.2.0`, `v0.3.0`, `v0.3.1`, `v0.3.2`, `v0.3.3`), lifecycle hooks, GitHub Actions CI, benchmark reports, and `248` archived test session transcripts.

---

## 1. Quick Orientation (Read in Order)

1. **[`README.md`](./README.md)** — Overview, 10-unit roster (`alpha`–`juliet`), Model PACE, release summary, and repo map.
2. **[`rules/AGENTS.md`](./rules/AGENTS.md)** & **[`skills/spec-ops/SKILL.md`](./skills/spec-ops/SKILL.md)** — Core standing orders, OODA Battle Drills, Spawn Gate, Link 16 delta/`CCIR`, ROE gates, and cross-platform Model PACE.
3. **[`docs/VERSION_HISTORY.md`](./docs/VERSION_HISTORY.md)** — Complete architectural progression & lessons learned from `v0.1` → `v0.2.0` → `v0.3.0` → `v0.3.1` → `v0.3.2`.
4. **[`docs/RESEARCH_v0.3.2_C2_EFFICIENCY.md`](./docs/RESEARCH_v0.3.2_C2_EFFICIENCY.md)** — Empirical bottleneck analysis + open-source (`ponytail`, `graphify`, `markitdown`, `cavecrew`) & military C2 (`OODA IG&C`, `FM 6-0`, `MIL-STD-6016`, `ATP 1-02.1`, `APP-11`) synthesis.
5. **[`benchmarks/BENCHMARK_SPEC.md`](./benchmarks/BENCHMARK_SPEC.md)** — Formal engineering contract for adding tasks, CLI runners (`agy`, `claude`, `codex`, `opencode`), Promptfoo providers (Anthropic, OpenAI, Ollama), and statistical reporting.

---

## 2. Hard Invariants (Must Pass After Every Edit)

- **Byte Budgets:** `rules/AGENTS.md <= 1,650 B`, `skills/spec-ops/SKILL.md <= 3,500 B`, `references/doctrine-comms.md <= 2,350 B`, every `agents/*.md <= 2,150 B`.
- **Agent Schema:** All 10 agents (`alpha.md`..`juliet.md`) MUST declare `model: inherit` (harness loader constraint); `agents/hotel.md` MUST remain strictly **READ-ONLY** (no `write_file` / `edit_file`).
- **Zero Binaries & Zero Leaks:** Never commit `.xlsx`, `.docx`, `.pdf`, `.pyc`, `__pycache__/`, local home paths, or API keys. Run Python with `python -B`; generate binary test files dynamically via `benchmarks/agentic/fixtures_gen.py`.
- **Hooks Budget & Toggleability:** All 3 scripts in `hooks/` (`ipb_map.py`, `bingo_watchdog.py`, `roe_gate.py`) MUST remain pure Python stdlib, complete in `< 100 ms`, fail open on parse error, support `TF_HOOKS=off`, and pass security audits (`0 CRITICAL/HIGH/TP1-TP4`).
- **Rules of Engagement (ROE):** Never execute `git commit`, `git push`, `git config`, `gh repo create`, hardware flash, or destructive deletes without explicit human approval.

---

## 3. Instant Verification Commands (Zero API Keys / Zero LLM Calls)

```bash
# 1. Manifests, byte budgets, hooks, benchmark files, 0 leaks, 0 binaries
python -B scripts/validate_package.py

# 2. Pure-stdlib Office/PDF fixture generator (.xlsx, .docx, %PDF-1.4)
python -B benchmarks/agentic/fixtures_gen.py --selftest

# 3. All 12 deterministic tasks (good passes, bad caught) + 4 CLI runners + offline --rescore
python -B benchmarks/agentic/run_ab.py --selftest

# 4. Tier 3 multi-format marathon corpus & BINGO ledger verifier
python -B benchmarks/agentic/run_marathon.py --selftest

# 5. Lifecycle hooks full regression matrix (< 12 ms each, smart gate + debounce + fail-closed ROE + toggle ON/OFF)
python -B scripts/test_hooks.py
python -B scripts/toggle_hooks.py status
node benchmarks/promptfoo/selftest_metrics.js

# 6. Auto-archiver & active-session safety guard
python -B benchmarks/archive_cleanup.py --selftest
```

---

## 4. Running Cross-Platform Benchmarks

### Agentic Multi-Turn Harness (`benchmarks/agentic/run_ab.py`)
```bash
# Claude Code CLI
python -B benchmarks/agentic/run_ab.py --runner claude --model sonnet --tier new_v2 --arms baseline,brief,spec-ops --runs 3 --rotate

# OpenAI Codex CLI
python -B benchmarks/agentic/run_ab.py --runner codex --tier new_v2 --arms baseline,brief,spec-ops --runs 3 --rotate

# OpenCode CLI
python -B benchmarks/agentic/run_ab.py --runner opencode --tier new_v2 --arms baseline,brief,spec-ops --runs 3 --rotate

# Antigravity CLI (default, auto-archives to benchmarks/history/<tag>.md)
python -B benchmarks/agentic/run_ab.py --runner agy --model gemini-4-neon-high --tier new_v2 --arms baseline,spec-ops
```

### Multi-Provider Promptfoo Grid (`benchmarks/promptfoo/`)
- `promptfooconfig.yaml` — Antigravity CLI (`agy`, 0 API keys)
- `promptfooconfig.claude.yaml` — Anthropic Claude (`Haiku 4.5` / `Sonnet 4.6`)
- `promptfooconfig.openai.yaml` — OpenAI GPT (`GPT-4.1-mini` / `GPT-5`)
- `promptfooconfig.ollama.yaml` — Local Open-Source (`qwen3:8b`, `deepseek-r1:8b`)
- `promptfooconfig.multi.yaml` — Side-by-side Cross-Model Matrix

---

## 5. Inspecting Past Releases & Test History

- **Git Tags Included:** Run `git tag -l` (`v0.2.0`, `v0.3.0`, `v0.3.1`, `v0.3.2`, `v0.3.3`).
- **Benchmark Reports:** [`benchmarks/BENCHMARK_REPORT_v0.3.md`](./benchmarks/BENCHMARK_REPORT_v0.3.md), [`BENCHMARK_REPORT_v0.3.1.md`](./benchmarks/BENCHMARK_REPORT_v0.3.1.md), [`BENCHMARK_REPORT_v0.3.2.md`](./benchmarks/BENCHMARK_REPORT_v0.3.2.md), [`BENCHMARK_REPORT_v0.3.3.md`](./benchmarks/BENCHMARK_REPORT_v0.3.3.md).
- **Curated Metric Snapshots:** [`benchmarks/reports/`](./benchmarks/reports/) (all `.json` and `.md` summary tables for `v0.2` through `v0.3.3`).
- **Consolidated Session Transcripts (`248` runs):** [`benchmarks/history/INDEX.md`](./benchmarks/history/INDEX.md) (`smoke.md`, `v0.2.md`, `v0.3.md`, `v0.3.1.md`, `v0.3.2.md`, `v0.3.3.md`).
