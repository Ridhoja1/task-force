# `task-force:spec-ops` Benchmark Suites (`v0.3.4`: 16 Tasks, Frozen Baseline Harness & 16-Case Promptfoo)

Zero-dependency evaluation suites supporting **Antigravity (`agy`)**, **Claude Code (`claude`)**, **OpenAI Codex (`codex`)**, **OpenCode (`opencode`)**, and **Promptfoo multi-provider matrices (Gemini, Claude, GPT, Ollama)**.

> **For external AI agents and contributors:** Read [`BENCHMARK_SPEC.md`](./BENCHMARK_SPEC.md) first for `BenchTask` and `BaseRunner` contracts, Frozen Baseline staleness checks, baseline isolation rules, and statistical reporting standards.

---

## Option 1: Portable Agentic A/B Harness (`benchmarks/agentic/`)

Runs real multi-turn headless CLI sessions inside isolated workspaces with pluggable runners (`--runner agy|claude|codex|opencode`), **Frozen Baseline Reference** mode (`--baseline-ref auto` / `--save-baseline`), multi-run median aggregation (`--runs N --rotate`), offline re-grading (`--keep-workspaces` / `--rescore`), and control arms (`baseline`, `brief`, `spec-ops-nohooks`, `spec-ops`).

- **16 Deterministic Tasks (`tasks.py`, `0` Committed Binaries, Office/PDF generated via `fixtures_gen.py`):**
  - **Tier 1 (Code, Audit, Docs, Accounting, Office, Design):** `t1_single_bugfix`, `t2_parallel_3mod`, `t3_root_cause_debug`, `t4_recon_audit`, `t5_doc_hygiene`, `t6_accounting_reconcile`, `t9_office_docx_xlsx_pdf` (`.xlsx` + `.docx` + `%PDF-1.4`), `t10_design_precision` (WCAG AA contrast + parametric SVG clearance).
  - **Tier 2 (Heavy Parallel & Multi-Wave):** `t7_science_heavy_fanout`, `t8_long_horizon_bingo`, `t11_heavy_slr_corpus` (`12` papers + BibTeX, `~42 KB`), `t12_heavy_codebase_refactor` (`12` Python files across `auth/`, `billing/`, `reporting/`, `~30 KB`).
  - **Tier 2B (Flash-to-Bang Latency & Hook Stress, preset `v034_latency`):** `t13_overthinking_trap`, `t14_noisy_log_emcon`, `t15_winchester_loop_trap`, `t16_auftragstaktik_parallel_4mod`.
- **Tier 3 (Opt-In Long-Horizon Endurance, `run_marathon.py`):** `--profile standard|heavy` across chained waves mixing `.md`, `.csv`, `.xlsx`, and `.pdf` shards.

### Run Option 1
```powershell
# 1. Verify all 16 tasks, 4 CLI runners, fixture generator, offline rescore & frozen baseline (0 LLM calls)
python -B benchmarks/agentic/fixtures_gen.py --selftest
python -B benchmarks/agentic/run_ab.py --selftest
python -B benchmarks/agentic/run_marathon.py --selftest

# 2. Fast tuning run (spec-ops ONLY against frozen baseline, 0 baseline calls)
python -B benchmarks/agentic/run_ab.py --runner agy --model gemini-4-neon-high --tier v034_latency --arms spec-ops --baseline-ref auto --archive-tag v0.3.4

# 3. Publishable multi-rep rotated benchmark with live baseline & "Be brief." control arm
python -B benchmarks/agentic/run_ab.py --runner agy --model gemini-4-neon-high --tier quick --arms baseline,brief,spec-ops --runs 3 --rotate

# 4. Run on Claude Code, Codex, or OpenCode
python -B benchmarks/agentic/run_ab.py --runner claude --model sonnet --tier v034_latency --arms baseline,spec-ops
python -B benchmarks/agentic/run_ab.py --runner codex --tier v034_latency --arms baseline,spec-ops
python -B benchmarks/agentic/run_ab.py --runner opencode --tier v034_latency --arms baseline,spec-ops
```

---

## Option 2: Cross-Model Promptfoo Eval Grid (`benchmarks/promptfoo/`)

Evaluates `baseline`, `brief` (control), `spec-ops (core)`, and `spec-ops (strict radio)` across **16 scenarios** (`tests_v034.yaml`) with deterministic + **isolated runtime Python execution** assertions (`metrics.js`).

```powershell
# Recommended: Cross-platform tuning wrapper (0 baseline calls, auto-compares frozen baseline, prevents __pycache__)
python -B benchmarks/promptfoo/run_promptfoo.py --mode tuning -j 4

# Full 3-arm run including live baseline (48 calls)
python -B benchmarks/promptfoo/run_promptfoo.py --mode full -j 4

# Anthropic Claude / OpenAI GPT / Local Ollama / Cross-Model Matrix
npx -y promptfoo@latest eval -c benchmarks/promptfoo/promptfooconfig.claude.yaml --env-file benchmarks/promptfoo/.env --no-cache
npx -y promptfoo@latest eval -c benchmarks/promptfoo/promptfooconfig.openai.yaml --env-file benchmarks/promptfoo/.env --no-cache
npx -y promptfoo@latest eval -c benchmarks/promptfoo/promptfooconfig.ollama.yaml --no-cache
npx -y promptfoo@latest eval -c benchmarks/promptfoo/promptfooconfig.multi.yaml --env-file benchmarks/promptfoo/.env --no-cache -j 2
```
