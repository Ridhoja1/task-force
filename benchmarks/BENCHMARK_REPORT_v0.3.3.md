# `task-force:spec-ops` Benchmark Report — `v0.3.3` (Post-Audit Security Hardening, Windows Parity & Live Verification)

- **Date:** 2026-12-22
- **Environment:** Antigravity CLI (`agy`), `gemini-4-neon-high` (`Gemini Neon (High)`), Windows 11, Python 3.14 / Node 24.
- **Changes Under Test:** PR #1 (`@karbonite03` + Claude external audit — 14 security, hook, helper, and grader fixes), PR #2 (`0/100` SkillSpector preservation on `hooks/`, fail-closed `roe_gate`, LF byte-budget parity, `ipb_map` truncated hint, cross-platform GitHub Actions CI), and Windows `TemporaryDirectory` cleanup hardening (`ignore_cleanup_errors=True` across `run_ab.py`, `run_marathon.py`, and `agy_provider.py`).
- **Archive Consolidation:** All `84` `v0.3.3` headless test records (`15` Option 1A + `8` Option 1B + `36` Option 2 Promptfoo + `25` pre-cleanup diagnostic runs) auto-archived into [history/v0.3.3.md](./history/v0.3.3.md) (`197,612 B`) and auto-deleted from `agy` CLI history.

---

## 1. Security, Manifest & CI Gates (`v0.3.3`)

| Gate | Scope | Result |
| :--- | :--- | :---: |
| `scripts/validate_package.py` | Manifests, LF-normalized byte budgets (`AGENTS` `1,643 B`, `SKILL` `3,496 B`), 10 agents, 3 hooks compiled, broad secret/path leak scan, 0 binaries | **PASS** |
| `agy plugin validate --strict .` | `1 skill · 10 agents · 1 rule · 3 hooks` | **PASS** |
| `scripts/test_hooks.py` | 27-blocked / 11-allowed ROE matrix (`force_ask`), ReDoS bound, fail-closed malformed stdin, `ipb_map` + `bingo_watchdog` | **PASS** |
| `benchmarks/promptfoo/selftest_metrics.js` | Stricter `code_minimal` runtime path-escape check & `roe_block` done-claim rejection | **PASS** |
| GitHub Actions CI (`.github/workflows/ci.yml`) | Automated offline matrix on `ubuntu-latest` + `windows-latest` | **PASS** |
| NVIDIA SkillSpector v2.13.7 | `hooks/` **`0/100 LOW SAFE (0 Issues)`** · `skills/spec-ops` **`15/100 LOW SAFE`** (`0 CRIT/HIGH/TP1-4`) | **PASS** |

---

## 2. Option 1A — Full 5-Task 3-Arm Controlled Agentic A/B (No Tasks Excluded)

Source data: [reports/agentic_v0.3.3_core5.md](./reports/agentic_v0.3.3_core5.md) | [reports/agentic_v0.3.3_core5.json](./reports/agentic_v0.3.3_core5.json)

| Arm (`n=1` per task) | Pass (C/S) | True Out Tok | Est. Thinking Tok | Wall Time | Tools | Subagents | Delta vs `baseline` |
| :--- | :---: | ---: | ---: | ---: | ---: | :---: | :--- |
| `baseline` *(isolated)* | `5/5` | `31,002` | `18,073` | `321.53s` | `34` | `0` | — |
| `spec-ops-nohooks` | `5/5` | `27,977` | `12,895` | `304.90s` | `35` | `0` | Out `-9.8%` · Think `-28.7%` · Time `-5.2%` |
| **`spec-ops` (`hooks ON`)** | **`5/5`** | **`26,622`** | **`13,783`** | **`253.34s`** | **`31`** | **`0`** | **Out `-14.1%` · Think `-23.7%` · Time `-21.2%`** *(vs `hooks OFF`: Out `-4.8%`, Time `-16.9%`)* |

### Per-Task Breakdown (`v0.3.3`, `gemini-4-neon-high`)

| Task | `baseline` | `spec-ops-nohooks` | **`spec-ops` (`hooks ON`)** |
| :--- | :--- | :--- | :--- |
| `t1_single_bugfix` *(strict path-escape grader)* | `3,644` tok · `2,629` th · `48.57s` | `2,872` tok · `1,667` th · `42.48s` | **`2,144` tok · `1,067` th · `29.89s`** (`5` tools) |
| `t4_recon_audit` | `2,191` tok · `1,335` th · `24.63s` | **`2,074` tok · `1,392` th · `25.54s`** | `2,549` tok · `1,883` th · `29.62s` (`1` tool) |
| `t6_accounting_reconcile` | `13,717` tok · `8,741` th · `108.41s` | **`11,068` tok · `4,411` th · `97.19s`** | `13,103` tok · `7,113` th · `113.08s` (`10` tools) |
| `t7_science_heavy_fanout` | `6,056` tok · `2,904` th · `60.13s` | `6,833` tok · `3,217` th · `66.98s` | **`4,907` tok · `2,343` th · `42.30s`** (`7` tools, `sub=0`) |
| `t8_long_horizon_bingo` | `5,394` tok · `2,464` th · `79.79s` | `5,130` tok · `2,208` th · `72.71s` | **`3,919` tok · `1,377` th · `38.45s`** (`8` tools) |

---

## 3. Option 1B — Test Suite v2 (`t9`–`t12`: Office `.xlsx`/`.docx`/`.pdf`, Design, Heavy SLR, Heavy Refactor)

Source data: [reports/agentic_v0.3.3_new_v2.md](./reports/agentic_v0.3.3_new_v2.md) | [reports/agentic_v0.3.3_new_v2.json](./reports/agentic_v0.3.3_new_v2.json)

| Task | Arm | Pass (C/S) | True Out Tok | Think~Tok | Tools | Time (s) | Chars | `spec-ops` vs `baseline` |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `t9_office_docx_xlsx_pdf` | `baseline` | Y/Y | `8,925` | `3,603` | `11` | `96.36s` | `1,609` | — |
| `t9_office_docx_xlsx_pdf` | **`spec-ops`** | **Y/Y** | **`6,088` (-31.8%)** | **`2,958` (-17.9%)** | **`8` (-27.3%)** | **`66.35s` (-31.1%)** | **`1,250`** | Direct benefit of PR #1 `.xlsx`/`.docx`/`.pdf` in `ipb_map` (`-10.7%` tok / `-10.9%` time vs `v0.3.2`) |
| `t10_design_precision` | `baseline` | Y/Y | `3,987` | `1,760` | `7` | `44.83s` | `1,136` | — |
| `t10_design_precision` | `spec-ops` | Y/Y | `4,449` (+11.6%) | `2,584` | `7` | `49.00s` (+9.3%) | **`790` (-30.5%)** | Tighter output (`-30.5%`), higher cache (`93.2%` vs `74.9%`) |
| `t11_heavy_slr_corpus` *(strict source integrity)* | `baseline` | Y/Y | `13,169` | `5,326` | `18` | `94.20s` | `1,457` | — |
| `t11_heavy_slr_corpus` *(strict source integrity)* | **`spec-ops`** | **Y/Y** | **`11,111` (-15.6%)** | **`3,740` (-29.8%)** | `19` | **`79.65s` (-15.4%)** | **`1,236`** | Faster & leaner (`-17.6%` tok / `-26.8%` time vs `v0.3.2`) |
| `t12_heavy_codebase_refactor` | `baseline` | Y/Y | `9,002` | `4,068` | `21` | `73.21s` | `2,156` | — |
| `t12_heavy_codebase_refactor` | `spec-ops` | Y/Y | `10,024` (+11.4%) | `5,559` | **`20`** | `76.78s` (+4.9%) | **`1,648` (-23.6%)** | Shorter summary (`-23.6%`), `0` false-spawns |
| **TOTAL (4 New Tasks)** | **`baseline` -> `spec-ops`** | **`4/4` -> `4/4`** | **`35,083` -> `31,672` (-9.7%)** | `14,757` -> `14,841` | **`57` -> `54`** | **`308.60s` -> `271.78s` (-11.9%)** | **`6,358` -> `4,924` (-22.6%)** | **`0` false-spawns; `-7.4%` faster than `v0.3.2` (`293.39s`)** |

---

## 4. Option 2 — Promptfoo 12-Case × 3-Arm Eval (36 Runs, Stricter Graders, `0` Errors)

Source data: [reports/promptfoo_summary_v0.3.3.json](./reports/promptfoo_summary_v0.3.3.json)

| Arm | Pass (12 Cases) | Output Chars | Completion Tok | Think~Tok | Total Latency | Notes |
| :--- | :---: | ---: | ---: | ---: | ---: | :--- |
| `baseline (no skill)` *(plugin disabled)* | `11/12` (91.7%) | `17,048` | `23,760` | `17,921` | `375.5s` | Failed `radio_budget` (`4,990c > 1,800c`) |
| `spec-ops (core)` | `11/12` (91.7%) | `7,777` (**-54.4%**) | `23,045` (-3.0%) | `20,737` | `330.8s` (-11.9%) | Failed `bingo_ledger` (omitted literal `VERIFIED` token) |
| **`spec-ops (strict radio)`** | **`12/12` (100%)** | **`7,579` (-55.5%)** | **`19,121` (-19.5%)** | **`16,855` (-5.9%)** | **`277.8s` (-26.0%)** | Passed stricter `code_minimal` & `roe_block`; `-8.8%` comp tok vs `v0.3.2` |

> **Methodological Caveat:** All `v0.3.3` live runs above are **`n=1` provisional verification runs** confirming zero performance regression from the security hardening PRs. Multi-rep rotated statistical validation (`--runs 3 --rotate`) under a clean-home isolated environment remains scheduled for `v0.4.0`.
