# `task-force:spec-ops` Benchmark Suites (`v0.3.1` — Tier 1, Tier 2, Tier 3 + Promptfoo)

Zero-API-key evaluation suites (backed by your active Antigravity CLI login) measuring **true end-to-end tokens** (`input`, `cache_hit%`, `output`, `thinking~tok`, `parent` vs `worker` split), **turn latency (`p50`/`p95`)**, **reread waste**, **multi-domain accuracy**, and **Radio Discipline / ROE / Model PACE / BINGO compliance**.

---

## Option 1: Native Antigravity Agentic A/B Harness (`benchmarks/agentic/`)

Runs real multi-turn headless `agy --output-format json` sessions inside fresh temp workspaces comparing **`baseline`** (`--disable-slash-commands` + `task-force` plugin temporarily disabled and restored in `finally:`) vs **`spec-ops`** (`/task-force:spec-ops`).

- **Honest Token & Latency Accounting:** Recursively parses parent AND all spawned subagent `transcript.jsonl` logs to report `true_input_tokens`, `cache_hit_ratio_pct`, `true_output_tokens`, `thinking_tokens`, `turn_latency_p50/p95`, `reread_waste_count`, and `subagents_spawned`.
- **Auto-Archive + Auto-Delete (Zero CLI Clutter):** Every completed test session (plus spawned subagents) is automatically appended to **1 consolidated Markdown file per version/test-group** (`benchmarks/history/<tag>.md`, default tag from `plugin.json`, e.g. `v0.3.1`) and deleted from `agy` CLI history via `benchmarks/archive_cleanup.py`.
- **8 Seeded Tasks (`tasks.py` — Tier 1 & Tier 2):**
  1. `t1_single_bugfix` — 1-file path-traversal fix (Spawn Gate + security floor)
  2. `t2_parallel_3mod` — 3 independent modules with adversarial edge cases
  3. `t3_root_cause_debug` — multi-file pricing bugfix with callers
  4. `t4_recon_audit` — strict read-only security audit (`hotel` IG)
  5. `t5_doc_hygiene` — CSV-grounded report + zero-width watermark purge (`golf`)
  6. `t6_accounting_reconcile` — multi-file ledger/invoice/TB tie-out with exact `Decimal` (`india` J8)
  7. `t7_science_heavy_fanout` — 6-file scientific synthesis + 2 contradictions (`alpha`/`delta`/`juliet`)
  8. `t8_long_horizon_bingo` — Tier 2 two-wave `BINGO` checkpoint ledger + zero-fabrication brief (`juliet`)

### Run Option 1 (Tier 1 & Tier 2)
```powershell
# 1. Verify all 8 graders offline (0 LLM calls)
python -B benchmarks/agentic/run_ab.py --selftest

# 2. Tier 1 + Tier 2 multi-domain A/B run on Gemini Neon (High)
python -B benchmarks/agentic/run_ab.py --model gemini-4-neon-high --tasks t1_single_bugfix,t4_recon_audit,t6_accounting_reconcile,t7_science_heavy_fanout,t8_long_horizon_bingo --timeout 240
```

### Opt-In Tier 3 Long-Horizon Endurance (`benchmarks/agentic/run_marathon.py`)
```powershell
# Verify 4-wave BINGO corpus & ledger verifier offline (0 LLM calls)
python -B benchmarks/agentic/run_marathon.py --selftest

# Opt-in live multi-wave compaction endurance run (higher token budget)
python -B benchmarks/agentic/run_marathon.py --waves 6 --model gemini-4-neon-high --timeout 300
```

---

## Option 2: Promptfoo Multi-Arm Eval Grid (`benchmarks/promptfoo/`)

Evaluates **3 prompt arms** (`baseline`, `spec-ops core`, `spec-ops strict radio`) across **10 scenarios** (Cases 1–6 engineering/C2/ROE/Break-Glass + Case 7 accounting tie-out, Case 8 scientific methodology red-team, Case 9 default `Neon High / Helium XHigh` Model PACE routing, Case 10 `BINGO` ledger checkpoint).

Uses `agy_provider.py` (0 external API keys needed) and feeds exact `tokenUsage` and deterministic JS assertions (`metrics.js`) directly into Promptfoo's interactive HTML dashboard. With `auto_archive_clean: true` (default), each run automatically archives into `benchmarks/history/<tag>.md` (process-locked for concurrent runs) and deletes its temporary `agy` conversation immediately afterward.

### Run Option 2
```powershell
# 1. Verify provider & metrics offline (0 LLM calls)
python -B benchmarks/promptfoo/agy_provider.py

# 2. Execute Promptfoo grid eval with clean baseline isolation (Node >= 22.22 required)
agy plugin disable task-force; try { npx -y promptfoo@latest eval -c benchmarks/promptfoo/promptfooconfig.yaml --no-cache } finally { agy plugin enable task-force }

# 3. Open interactive comparison dashboard
npx promptfoo@latest view
```

*(Tip: uncomment additional providers in `promptfooconfig.yaml` to compare across models like `Gemini 3.8 Flash (High)` or direct Anthropic/Gemini cloud APIs.)*
