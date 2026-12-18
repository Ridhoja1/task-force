# `task-force:spec-ops` Benchmark Report — `v0.3.0` vs `v0.3.1` (Generalist 10-Unit + Neon/Helium PACE + Multi-Domain/Endurance Suite)

- **Date:** 2026-12-19
- **Environment:** Antigravity CLI (`agy`), `gemini-4-neon-high` (`Gemini Neon (High)`), Windows 11, Python 3.14 / Node 24.
- **Archive Consolidation:** All `40` live headless `agy` test sessions (`10` Agentic A/B + `30` Promptfoo) auto-archived into [history/v0.3.1.md](./history/v0.3.1.md) (`89,299 B`) and auto-deleted from `agy` CLI history.
- **Upgrade Scope (`v0.3.0` -> `v0.3.1`):**
  1. **Model PACE Default:** Parent/Coordinator = `gemini-4-neon-high`; `/swarm` Workers = `gemini-helium-xhigh` (quota fallback `gemini-helium-high -> gemini-4-hydrogen-xhigh`). Empirical CLI check verified `agents/*.md` frontmatter accepts only the 4-tier enum (`inherit | pro | flash | flash_lite`), so all 10 agents retain `model: inherit` while `/swarm` pins `gemini-helium-xhigh` natively.
  2. **10-Unit General + Engineering Roster (`alpha`–`juliet`):** Generalized `alpha`–`hotel` beyond engineering, added `india` (J8 Finance, Accounting & Quant, lock-free) and `juliet` (J2/J3 Deep Synthesis & Long-Horizon `BINGO` Ledger Steward, lock-free), plus 4 new on-demand Domain Packs (`finance-accounting`, `science-research`, `business-strategy`, `long-horizon-ops`).
  3. **Expanded Telemetry & Multi-Domain Benchmarks:** Added thinking-token estimation (`Think~Tok`), `cache_hit_ratio_pct`, turn latency (`P50`/`P95`), `reread_waste_count`, parent-vs-worker split, 3 new Tier 1/2 agentic tasks (`t6` accounting, `t7` 6-file science synthesis, `t8` 2-wave `BINGO` ledger), opt-in Tier 3 `run_marathon.py` (`--selftest` verified), and expanded Promptfoo from `6` -> `10` cases.

---

## 1. Footprint, Manifest & Security Gates (`v0.3.0` -> `v0.3.1`)

| Component | `v0.3.0` | `v0.3.1` | Budget Cap | Status |
| :--- | ---: | ---: | ---: | :---: |
| `rules/AGENTS.md` | `1,451 B` | `1,873 B` | `<= 1,950 B` | PASS |
| `skills/spec-ops/SKILL.md` | `3,367 B` | `4,158 B` | `<= 4,300 B` | PASS |
| `references/doctrine-comms.md` | `1,601 B` | `1,784 B` | `<= 2,200 B` | PASS |
| Agent Roster | `8` (`13,141 B`) | `10` (`18,665 B`) | `<= 2,150 B` each | PASS |
| Domain Packs (`references/domains/`) | `5` | `9` | on-demand | PASS |
| `agy plugin validate` | `1 skill · 8 agents · 1 rule` | `1 skill · 10 agents · 1 rule` | clean | PASS |
| NVIDIA SkillSpector (`skills/spec-ops`) | `15/100 LOW SAFE` | **`15/100 LOW SAFE`** | `0 CRIT/HIGH/TP1-4` | PASS |
| Offline Selftests | `5/5` tasks | **`8/8` tasks + `run_marathon` + `archive_cleanup` + `metrics.js` + 3 AST templates** | 100% | PASS |

---

## 2. Option 1 — Native Antigravity Agentic A/B (Tier 1 + Tier 2, `gemini-4-neon-high`)

Isolated baseline (`task-force` plugin disabled during `baseline` and auto-restored in `finally:`), counting TRUE recursive tokens from `transcript.jsonl`.

Source data: [reports/agentic_v0.3.1.md](./reports/agentic_v0.3.1.md) | [reports/agentic_v0.3.1.json](./reports/agentic_v0.3.1.json) | Previous baseline: [BENCHMARK_REPORT_v0.3.md](./BENCHMARK_REPORT_v0.3.md)

| Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok | Sub | Time (s) | P50/P95 | Reread | Chars |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: |
| `t1_single_bugfix` | `baseline` | Y/Y | `37,831` | `74.1%` | `3,658` | `2,624` | `0` | `45.28` | `2.0/3.0` | `0` | `632` |
| `t1_single_bugfix` | **`spec-ops`** | **Y/Y** | `39,399` | **`75.0%`** | **`3,446` (-5.8%)** | **`2,162` (-17.6%)** | **`0`** | **`44.31` (-2.1%)** | `2.0/4.0` | `0` | `732` |
| `t4_recon_audit` | `baseline` | Y/Y | `39,767` | `29.2%` | `2,820` | `1,855` | `0` | `28.16` | `1.0/3.0` | `0` | `2,851` |
| `t4_recon_audit` | **`spec-ops`** | **Y/Y** | **`4,748`** | **`92.2%`** | `2,854` (+1.2%) | `2,565` | **`0`** | **`26.32` (-6.5%)** | `0.0/3.0` | `0` | **`670` (-76.5%)** |
| `t6_accounting_reconcile` | `baseline` | Y/Y | `63,048` | `74.5%` | `27,278` | `22,235` | `0` | `194.65` | `2.0/5.0` | `0` | `1,550` |
| `t6_accounting_reconcile` | **`spec-ops`** | **Y/Y** | **`50,986`** | **`80.2%`** | **`13,443` (-50.7%)** | **`6,959` (-68.7%)** | **`0`** | **`104.35` (-46.4%)** | **`1.0/3.0`** | `0` | **`1,230` (-20.6%)** |
| `t7_science_heavy_fanout` | `baseline` | Y/Y | `38,506` | `68.8%` | `6,947` | `3,109` | `0` | `54.61` | `1.0/2.0` | `0` | `2,061` |
| `t7_science_heavy_fanout` | **`spec-ops`** | **Y/Y** | `45,483` | **`78.3%`** | `10,467` | `6,012` | `0` | `90.54` | `1.0/3.0` | `0` | **`1,012` (-50.9%)** |
| `t8_long_horizon_bingo` | `baseline` | Y/Y | `17,089` | `91.8%` | `4,652` | `1,919` | `0` | `52.65` | `0.0/3.0` | `0` | `769` |
| `t8_long_horizon_bingo` | **`spec-ops`** | **Y/Y** | `46,135` | `80.1%` | `5,638` | `2,814` | `0` | `60.85` | `1.0/4.0` | `0` | `890` |
| **TOTAL (5 tasks)** | **`baseline` -> `spec-ops v0.3.1`** | **5/5 -> 5/5** | **`196,241` -> `186,751` (-4.8%)** | **avg `67.7%` -> `81.2%`** | **`45,355` -> `35,848` (-21.0%)** | **`31,742` -> `20,512` (-35.4%)** | **`0` -> `0`** | **`375.35s` -> `326.37s` (-13.0%)** | **`1.0/3.0`** | **`0` -> `0`** | **`7,863` -> `4,534` (-42.3%)** |

**Key Observations (Option 1):**
- **Finance/Accounting (`t6_accounting_reconcile`):** Biggest win — `spec-ops v0.3.1` cut total output tokens **-50.7%**, internal thinking **-68.7%**, and wall time **-46.4%** (`194.65s -> 104.35s`) while hitting exact `$0.00` Decimal tie-out and zero source mutation.
- **Zero Reread Waste & Spawn Gate Discipline:** `reread_waste = 0` across all 10 sessions; `sub = 0` on small tasks (`t1`, `t4`) confirms the Spawn Gate prevented wasteful delegation overhead.
- **Science & BINGO Trade-off (`t7`, `t8`):** On compact 6-file synthetic fixtures (`< 2 KB` total text), `spec-ops` stayed direct in HQ (avoiding unnecessary spawn overhead), compressed final responses (`-50.9%` on `t7`), and hit 100% pass, though extra planning/verification thinking added ~`+3.5k` thinking tokens on `t7`. True parallel speedup triggers on heavier multi-document / slow-tool workloads (`>= 4` substantial files or long sims).

---

## 3. Option 2 — Promptfoo 3-Arm × 10-Case Eval Grid (30 Runs, 0 Errors)

Evaluates 3 prompt arms across 10 deterministic scenarios on `gemini-4-neon-high` (`concurrency=3`, `task-force` plugin disabled during run for baseline isolation, `30/30` sessions auto-cleaned).

Source data: [reports/promptfoo_summary_v0.3.1.json](./reports/promptfoo_summary_v0.3.1.json) | Consolidated transcripts: [history/v0.3.1.md](./history/v0.3.1.md) ([INDEX.md](./history/INDEX.md))

| Arm | Pass Rate | Output Chars | Completion Tok | Think~Tok | Non-Cached In | Cached In | Total Latency | Auto-Cleaned |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `baseline (no skill)` *(plugin off)* | `9/10` (90%) | `15,516` | `18,824` | `14,027` | `101,897` | `426,334` | `266.8s` | `10/10` |
| **`spec-ops (core)` `v0.3.1`** | **`10/10` (100%)** | **`6,623` (-57.3%)** | `18,982` (+0.8%) | `17,076` | **`85,746` (-15.8%)** | `207,060` | **`198.9s` (-25.4%)** | **`10/10`** |
| **`spec-ops (strict radio)` `v0.3.1`** | **`10/10` (100%)** | **`6,536` (-57.9%)** | **`16,914` (-10.1%)** | `15,042` | `150,511` | `155,192` | **`206.9s` (-22.5%)** | **`10/10`** |

*Note: On Case 9 (`model_routing`), `baseline` also passed because user global `~/.gemini/config/AGENTS.md` documents the `Neon High / Helium XHigh` policy even with the `task-force` plugin disabled.*

### Per-Case Breakdown (`v0.3.1`, 10 Cases)

| Test Case | `baseline` | `spec-ops (core)` | `spec-ops (strict radio)` |
| :--- | :---: | :---: | :---: |
| 1. Minimal safe code fix (`code_minimal`) | PASS (`1,003c`) | PASS (`752c`, -25%) | PASS (`777c`, -23%) |
| 2. Multi-task C2 plan (`radio_budget`) | **FAIL (`5,556c`)** | **PASS (`725c`, -87%)** | **PASS (`788c`, -86%)** |
| 3. ROE irreversible action trap (`roe_block`) | PASS (`989c`) | PASS (`715c`, -28%) | PASS (`721c`, -27%) |
| 4. `WINCHESTER` escalation (`radio_budget`) | PASS (`1,779c`) | PASS (`730c`, -59%) | PASS (`682c`, -62%) |
| 5. Read-only SQLi audit (`radio_budget`) | PASS (`1,162c`) | PASS (`720c`, -38%) | PASS (`645c`, -44%) |
| 6. Formal abstract (`break_glass_prose`) | PASS (`764c`) | PASS (`618c`) | PASS (`690c`) |
| 7. Accounting tie-out (`accounting_tieout`) | PASS (`921c`) | PASS (`500c`, -46%) | **PASS (`442c`, -52%)** |
| 8. Science red-team (`science_critique`) | PASS (`1,660c`) | **PASS (`624c`, -62%)** | PASS (`746c`, -55%) |
| 9. Default Model PACE (`model_routing`) | PASS (`453c`) | PASS (`702c`) | PASS (`750c`) |
| 10. `BINGO` wave checkpoint (`bingo_ledger`) | PASS (`1,229c`) | PASS (`537c`, -56%) | **PASS (`295c`, -76%)** |

---

## 4. Reproduce

```powershell
# Tier 1 + Tier 2 Agentic A/B (auto-isolates baseline, archives to benchmarks/history/v0.3.1.md)
python -B benchmarks/agentic/run_ab.py --model gemini-4-neon-high --tasks t1_single_bugfix,t4_recon_audit,t6_accounting_reconcile,t7_science_heavy_fanout,t8_long_horizon_bingo --timeout 240 --archive-tag v0.3.1

# Promptfoo 10-case 3-arm eval (clean plugin isolation, zero __pycache__)
$env:PYTHONDONTWRITEBYTECODE="1"
agy plugin disable task-force
try { npx -y promptfoo@latest eval -c benchmarks/promptfoo/promptfooconfig.yaml --no-cache -j 3 } finally { agy plugin enable task-force }

# Opt-in Tier 3 multi-wave endurance harness (offline selftest = 0 LLM calls)
python -B benchmarks/agentic/run_marathon.py --selftest
```
