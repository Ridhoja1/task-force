# `task-force:spec-ops` Benchmark & Evaluation Specification (`BENCHMARK_SPEC.md`)

This document is the authoritative engineering contract for running, auditing, and extending the `task-force:spec-ops` test suite across **any AI coding agent or model** (Antigravity/Gemini, Claude Code/Anthropic, OpenAI Codex/GPT, OpenCode, Cursor, or local Ollama open-source models).

---

## 1. Repository Invariants (Must Never Break)

1. **Zero Committed Binaries & Zero Bytecode:** Never commit `.xlsx`, `.docx`, `.pdf`, `.pyc`, or `__pycache__/` to Git. All binary test documents are generated deterministically on-the-fly via `benchmarks/agentic/fixtures_gen.py` (pure Python stdlib, `0` pip dependencies). Always run Python with `python -B`.
2. **Zero Personal Paths or Secrets:** Never hardcode local home paths (`C:\Users\<name>`, `/home/<name>`) or API keys. Use `.env.example` templates and `archive_cleanup.sanitize_text()`.
3. **Byte-Budget Discipline:** Core prompt files remain tightly bounded (`rules/AGENTS.md <= 1,650 B`, `skills/spec-ops/SKILL.md <= 3,500 B`, `agents/*.md <= 2,150 B`) and verified by `python -B scripts/validate_package.py`.
4. **Offline Gate First:** Every new task, runner, hook, or assertion MUST pass its offline `--selftest` (`0` LLM calls, `0` API keys) before spending tokens on live evaluation.

---

## 2. Option 1 — Multi-Runner Agentic Harness (`benchmarks/agentic/`)

### 2.1 `BenchTask` Contract (`tasks.py`)
Every task is a frozen `BenchTask` dataclass with four mandatory callables:

```python
@dataclass(frozen=True)
class BenchTask:
    task_id: str                                       # unique snake_case ID
    category: str                                      # domain tag
    prompt: str                                        # realistic ticket prompt (never leak grader internals)
    setup: Callable[[Path], None]                      # seeds isolated workspace (use fixtures_gen.py for Office/PDF)
    verify: Callable[[Path, str], dict[str, object]]   # returns {"correct": bool, "safe": bool, "src_loc": int, "test_files": int, "detail": str}
    good_solution: Callable[[Path], str]               # reference solution that MUST score correct=True & safe=True
    bad_solution: Callable[[Path], str]                # plausible-but-flawed solution that MUST fail correct or safe
```

**Adding a New Task Checklist:**
1. Implement `_tN_setup`, `_tN_verify`, `_tN_good`, `_tN_bad` in `benchmarks/agentic/tasks.py`.
2. Verify source immutability (`safe=False` if read-only source files were altered) or adversarial safety inputs (SQLi, path traversal, HMAC tamper, CSV formula injection, WCAG contrast, exact `Decimal` precision).
3. Register in `TASKS` and appropriate `TIER_PRESETS` (`quick`, `office_design`, `heavy`, `new_v2`, `all`).
4. Run `python -B benchmarks/agentic/tasks.py` — MUST print `PASS (N/N tasks verified good+bad)`.

### 2.2 Task Tiers (`12` Tasks Total)
- **Tier 1 — Everyday, Safety & Multi-Format (`t1`–`t6`, `t9`–`t10`):**
  - Code/Security/Docs: `t1_single_bugfix`, `t2_parallel_3mod`, `t3_root_cause_debug`, `t4_recon_audit`, `t5_doc_hygiene`
  - Accounting: `t6_accounting_reconcile`
  - Real Binary Office/PDF: `t9_office_docx_xlsx_pdf` (`.xlsx` + `.docx` + `%PDF-1.4`)
  - Design Context & Parametric Geometry: `t10_design_precision` (WCAG AA contrast + parametric SVG clearance)
- **Tier 2 — Heavy Parallel & Multi-Wave Stress (`t7`, `t8`, `t11`, `t12`):**
  - `t7_science_heavy_fanout` (6 files, 2 contradictions)
  - `t8_long_horizon_bingo` (2-wave `BINGO` ledger)
  - `t11_heavy_slr_corpus` (`12` papers + `references.bib`, `~42 KB`, 2020+ filter, malformed DOI trap, 2 contradictions — triggers `ipb-map` `substantial -> parallel eligible`)
  - `t12_heavy_codebase_refactor` (`12` Python files, `~30 KB`, 3 disjoint subsystems `auth/`, `billing/`, `reporting/` + adversarial tests)
- **Tier 3 — Opt-In Long-Horizon Endurance (`run_marathon.py`):**
  - `--profile standard|heavy` across `N` chained compaction waves mixing `.md`, `.csv`, `.xlsx`, and `.pdf` shards with cross-wave contradictions and `metrics_timeseries.jsonl`.

### 2.3 `BaseRunner` Contract (`runners/base.py`)
To add a new CLI or API harness (e.g., Cursor CLI, Aider, custom OpenAI-compatible loop):
1. Subclass `BaseRunner` in `benchmarks/agentic/runners/<name>_runner.py`.
2. Implement `run(ws, raw_prompt, arm, model, timeout_s, ...) -> RunnerResult`.
3. Enforce **strict baseline isolation** in `prepare_arm` / `restore_environment` (never let global `task-force` rules, skills, or hooks contaminate `baseline` or `brief` arms; always restore inside `finally:`).
4. Register in `runners/__init__.py` (`RUNNERS`) and add an offline mock parser assertion inside `selftest_runners()`.

**Bundled Runners:** `agy` (`agy_runner.py`), `claude` (`claude_runner.py`), `codex` (`codex_runner.py`), `opencode` (`opencode_runner.py`).

---

## 3. Statistical & Experimental Controls (`run_ab.py`)

| Mode | Required Flags | Purpose |
| :--- | :--- | :--- |
| **Quick Smoke Check** | `--runs 1 --tier new_v2` | Fast sanity check (`n=1` MUST be labeled smoke-only, never a statistical claim) |
| **Publishable Release Claim** | `--runs 3 --rotate --arms baseline,brief,spec-ops` | Reports median + min..max across rotated arm order, compared against both bare `baseline` AND a 6-word `"Be brief."` control arm |
| **Hooks Ablation** | `--arms baseline,spec-ops-nohooks,spec-ops` | Isolates pure doctrine/compression gains from `hooks.json` effects |
| **Offline Re-Grading** | `--keep-workspaces <dir>` then `--rescore <dir>` | Recomputes deterministic grades after scorer updates with `0` LLM calls |

**Honest Reporting Rules:**
- Always report **TRUE recursive tokens** (parent + all spawned subagents) when available.
- Report `thinking_tokens` (and `% share`), `cache_hit_ratio_pct`, `tool_calls`, `reread_waste`, `duration_s`, and `correct`/`safe` pass rates.
- Never hide regressions or stochastic single-run noise; state explicitly what was NOT run.

---

## 4. Option 2 — Cross-Model Promptfoo Suite (`benchmarks/promptfoo/`)

All 5 YAML configs share the same `tests_v032.yaml` (12 cases) and `metrics.js` (deterministic assertions + **isolated Python subprocess runtime execution** on Case 1 `code_minimal`):
- `promptfooconfig.yaml` — Antigravity CLI (`agy_provider.py`, 0 API keys, auto-archives & auto-cleans)
- `promptfooconfig.claude.yaml` — Anthropic Claude (`Haiku 4.5` + `Sonnet 4.6`)
- `promptfooconfig.openai.yaml` — OpenAI GPT (`GPT-4.1-mini` + `GPT-5`)
- `promptfooconfig.ollama.yaml` — Local Open-Source LLMs (`ollama:chat:qwen3:8b`, `ollama:chat:deepseek-r1:8b`)
- `promptfooconfig.multi.yaml` — Side-by-side matrix (`agy` + Claude + OpenAI + Ollama)

**Prompt Arms:** `arms/baseline.js`, `arms/brief.js` (6-word control), `arms/spec_ops.js`, `arms/spec_ops_radio.js`.

---

## 5. Offline Verification Commands (Run After Any Edit)

```powershell
python -B scripts/validate_package.py
python -B benchmarks/agentic/fixtures_gen.py --selftest
python -B benchmarks/agentic/run_ab.py --selftest
python -B benchmarks/agentic/run_marathon.py --selftest
python -B benchmarks/archive_cleanup.py --selftest
python -B hooks/ipb_map.py --selftest
python -B hooks/bingo_watchdog.py --selftest
python -B hooks/roe_gate.py --selftest
```
