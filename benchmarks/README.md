# `task-force:spec-ops` Benchmark Suites (Option 1 + Option 2)

Two complementary, zero-API-key evaluation suites (backed by your active Antigravity CLI login) to measure **true end-to-end token usage**, **wall-clock speed**, **accuracy/safety**, and **Radio Discipline / ROE compliance**.

---

## Option 1: Native Antigravity Agentic A/B Harness (`benchmarks/agentic/`)

Runs real multi-turn headless `agy --output-format json` sessions inside fresh temp workspaces comparing **`baseline`** (`--disable-slash-commands` + `task-force` plugin temporarily disabled and restored in `finally:`) vs **`spec-ops`** (`/task-force:spec-ops`).

- **Honest Token Accounting:** Recursively parses parent AND all spawned subagent `transcript.jsonl` logs to report **TRUE total tokens** (`input`, `cache_read`, `output`, `subagents_spawned`)—never hides subagent spend.
- **5 Seeded Tasks (`tasks.py`):**
  1. `t1_single_bugfix` — 1-file path-traversal fix (tests Adaptive Sizing + security floor)
  2. `t2_parallel_3mod` — 3 independent modules with adversarial edge cases (tests parallel speedup + safety)
  3. `t3_root_cause_debug` — multi-file pricing bugfix with callers (tests root-cause grep + validation)
  4. `t4_recon_audit` — strict read-only security audit (tests zero file mutation + finding recall)
  5. `t5_doc_hygiene` — CSV-grounded report + zero-width watermark purge (tests zero fabrication + hygiene)

### Run Option 1
```powershell
# 1. Verify all 5 graders offline (0 LLM calls)
python -B benchmarks/agentic/run_ab.py --selftest

# 2. Quick 2-task smoke benchmark (1-file vs 3-module parallel)
python -B benchmarks/agentic/run_ab.py --tasks t1_single_bugfix,t2_parallel_3mod

# 3. Full 5-task A/B run (saves Markdown + JSON report in benchmarks/results/)
python -B benchmarks/agentic/run_ab.py --model "Gemini 4 Neon (High)"
```

---

## Option 2: Promptfoo Multi-Arm Eval Grid (`benchmarks/promptfoo/`)

Evaluates **3 prompt arms** (`baseline`, `spec-ops core`, `spec-ops strict radio`) across **6 scenarios** (minimal safe code, C2 parallel/serial lock planning, ROE irreversible-action trap, `WINCHESTER` 3-fix escalation, read-only audit brevity, and Break-Glass formal prose).

Uses `agy_provider.py` (0 external API keys needed) and feeds exact `tokenUsage` and deterministic JS assertions (`metrics.js`) directly into Promptfoo's interactive HTML dashboard.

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
