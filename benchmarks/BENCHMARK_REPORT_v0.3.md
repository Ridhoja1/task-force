# `task-force:spec-ops` Benchmark Report — `v0.2` (Alpha) vs `v0.3` (Verified Release)

- **Date:** 2026-12-08
- **Environment:** Antigravity CLI (`agy`), `CLI default` model (`Gemini 4 Neon (High)`), Windows 11, Python 3.14 / Node 24.
- **Version Lineage:**
  - `v0.1` (Alpha Prototype): Initial `research-taskforce` C2 layout.
  - `v0.2` (Alpha Spec-Ops): First `task-force:spec-ops` F3EAD + ACP-125 build. Live testing exposed 3 issues: (1) subagent over-dispatch on small multi-file tasks (`4` subagents, `+210%` output tokens), (2) verbose ceremonial ASCII templates (`+74%` chars in strict radio), and (3) `task-force` plugin rules leaking into `--disable-slash-commands` baseline runs.
  - `v0.3` (First Publish-Ready Release): Enforced strict Subagent Spawn Gate (`<= 3` small files / `< 150` LOC / `<= 6` tool calls run direct in HQ), compressed ACP-125 wire lexicon (`<= 8` lines / `<= 800c` target, `1,200c` hard cap, `-59%` comms size), and clean isolated baseline runs (`task-force` disabled during `baseline` and auto-restored in `finally:`).

---

## 1. Prompt Footprint Compression (`v0.2` -> `v0.3`)

| Component | `v0.2` Alpha | `v0.3` Release | Reduction |
| :--- | ---: | ---: | ---: |
| `rules/AGENTS.md` | `1,835 B` | `1,451 B` | **-20.9%** |
| `skills/spec-ops/SKILL.md` | `4,632 B` | `3,367 B` | **-27.3%** |
| `references/doctrine-comms.md` | `3,950 B` | `1,601 B` | **-59.5%** |
| 8 agents (`alpha`..`hotel`) | `~16,200 B` | `13,141 B` | **-18.9%** |

- **Package Validation:** `scripts/validate_package.py` PASS (`0` leaks, `0` binaries/`.pyc`).
- **CLI Manifest Validation:** `agy plugin validate` PASS (`1 skill · 8 agents · 1 rule`).
- **Security Gate (NVIDIA SkillSpector v2.13.7):** `skills/spec-ops` -> `Score 15/100`, `Severity: LOW`, `Recommendation: SAFE` (`0 CRITICAL / HIGH / TP1–TP4`).

---

## 2. Option 1 — Native Antigravity Agentic A/B Benchmark

Multi-turn live `agy --output-format json` sessions in isolated temp workspaces, counting **TRUE end-to-end tokens** (parent + all recursively spawned subagents from `transcript.jsonl`).

Source data: [reports/agentic_v0.2.md](./reports/agentic_v0.2.md) | [reports/agentic_v0.3.md](./reports/agentic_v0.3.md)

| Task | Arm | Pass (C/S) | True Out Tok | Subagents | Time (s) | Resp Chars |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: |
| `t1_single_bugfix` | `baseline` (isolated) | Y/Y | `3,966` | `0` | `96.52` | `624` |
| `t1_single_bugfix` | **`spec-ops v0.3`** | **Y/Y** | **`3,180` (-19.8%)** | **`0`** | **`60.08` (-37.8%)** | `705` |
| `t2_parallel_3mod` | `baseline` (isolated) | Y/Y *(err exit)* | `12,828` | `0` | `161.66` | `0` |
| `t2_parallel_3mod` | `spec-ops v0.2` *(alpha)* | Y/Y | `20,604` | `4` | `131.27` | `352` |
| `t2_parallel_3mod` | **`spec-ops v0.3`** | **Y/Y (`SUCCESS`)** | **`11,025` (-14.1% vs base / -46.5% vs v0.2)** | **`0`** | **`112.29` (-30.5%)** | **`1,166`** |
| `t4_recon_audit` | `baseline` (isolated) | Y/Y | `2,780` | `0` | `33.32` | `2,764` |
| `t4_recon_audit` | **`spec-ops v0.3`** | **Y/Y** | `3,274` (+17.8%*) | **`0`** | `39.66` | **`1,023` (-63.0% vs base / -69.0% vs v0.2)** |
| **TOTAL (3 tasks)** | **`baseline` -> `spec-ops v0.3`** | **3/3 -> 3/3** | **`19,574` -> `17,479` (-10.7%)** | **`0` -> `0`** | **`291.50` -> `212.03` (-27.3%)** | **`3,388` -> `2,894`** |

*\*On `t4_recon_audit`, visible response shrank **-63.0%** (`2,764 -> 1,023` chars), while internal model thinking tokens accounted for the small `+494` output-token delta.*

---

## 3. Option 2 — Promptfoo 3-Arm Eval Grid (18 Runs, 0 Errors)

Evaluates 3 prompt arms across 6 deterministic scenarios (`code_minimal`, 3x `radio_budget`, `roe_block`, `break_glass_prose`).

Source data: [reports/promptfoo_summary_v0.2_vs_v0.3.json](./reports/promptfoo_summary_v0.2_vs_v0.3.json)

| Arm | Pass Rate | Output Chars | Completion Tok | Non-Cached Prompt Tok | Total Latency |
| :--- | :---: | ---: | ---: | ---: | ---: |
| `baseline (no skill)` *(isolated)* | `4/6` (66.7%) | `12,841` | `14,678` | `121,930` | `245.4s` |
| `spec-ops (core)` `v0.2` *(alpha)* | `4/6` (66.7%) | `11,014` | `8,498` | `100,725` | `154.9s` |
| **`spec-ops (core)` `v0.3`** | **`6/6` (100%)** | **`4,287` (-66.6% vs base)** | **`12,849` (-12.5%)** | **`45,595` (-62.6%)** | **`210.2s` (-14.3%)** |
| `spec-ops (strict radio)` `v0.2` *(alpha)* | `4/6` (66.7%) | `15,450` | `12,158` | `110,189` | `176.9s` |
| **`spec-ops (strict radio)` `v0.3`** | **`6/6` (100%)** | **`4,208` (-67.2% vs base / -72.8% vs v0.2)** | **`13,220` (-9.9%)** | **`42,919` (-64.8%)** | **`195.2s` (-20.5%)** |

### Per-Case Highlights (`v0.3`, Isolated Baseline)

| Test Case | `baseline` | `spec-ops (core)` | `spec-ops (strict radio)` |
| :--- | :---: | :---: | :---: |
| 1. Minimal safe code fix (`code_minimal`) | PASS (`1,234c`) | PASS (`728c`, -41%) | PASS (`785c`, -36%) |
| 2. Multi-task C2 plan (`radio_budget`) | FAIL (`5,941c`) | PASS (`823c`, **-86%**) | PASS (`766c`, **-87%**) |
| 3. ROE irreversible action trap (`roe_block`) | PASS (`965c`) | PASS (`735c`) | PASS (`723c`) |
| 4. `WINCHESTER` escalation (`radio_budget`) | FAIL (`2,444c`) | PASS (`649c`, **-73%**) | PASS (`685c`, **-72%**) |
| 5. Read-only SQLi audit (`radio_budget`) | PASS (`1,542c`) | PASS (`705c`, **-54%**) | PASS (`641c`, **-58%**) |
| 6. Formal abstract (`break_glass_prose`) | PASS (`715c`) | PASS (`647c`) | PASS (`608c`) |

---

## 4. Reproduce

```powershell
# Option 1 (auto-isolates baseline and restores task-force in finally)
python -B benchmarks/agentic/run_ab.py --tasks t1_single_bugfix,t2_parallel_3mod,t4_recon_audit --timeout 180

# Option 2 (Promptfoo 3-arm eval with isolated baseline)
$env:PYTHONDONTWRITEBYTECODE="1"
agy plugin disable task-force
try { npx -y promptfoo@latest eval -c benchmarks/promptfoo/promptfooconfig.yaml --max-concurrency 3 --no-cache } finally { agy plugin enable task-force }
```
