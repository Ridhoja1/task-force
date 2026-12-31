# `task-force:spec-ops` Benchmark Report — `v0.3.4` (Flash-to-Bang Core: CoD/SoT Thinking Latency, Unified Watchdog & Zero-Redundancy Absorption)

- **Date:** 2026-12-30
- **Environment:** Antigravity CLI (`agy`), `gemini-4-neon-high` (`Gemini Neon (High)`), Windows 11, Python 3.14 / Node 24.
- **Changes Under Test:** Path A ("Flash-to-Bang Core") — Chain-of-Draft (`CoD`) + Skeleton-of-Thought (`SoT`) internal thinking compression, `SHACK-STOP` early-exit discipline, `EMCON-1` & `EMCON-VISUAL` token/TTFT hygiene, `Auftragstaktik` (`BOUNDS`) + `TOT` straggler cut-off, 4-slot `BRAA` fault vectors, byte-identical Shared KV Prefix across all 10 agents (`alpha`–`juliet`), unified 3-hook architecture (`ipb_map` sibling `agy-fast` compact auto-coexistence; `bingo_watchdog` 2-stage `JOKER` 85k -> `BINGO` 120k + 3-error `WINCHESTER` loop breaker + `240s` Cold-Cache TTL guard; fail-closed `roe_gate`), and zero external runtime dependencies.
- **Archive Consolidation:** All `135` `v0.3.4` headless test records (`14` Option 1 initial + `2` clean `t4` re-check + `48` Option 2 initial + `7` tuned `spec-ops`-only agentic + `32` tuned Promptfoo + `32` final post-`DELTA` Promptfoo) auto-archived into [history/v0.3.4.md](./history/v0.3.4.md) (`246,636 B`) and auto-deleted from `agy` CLI history (`0` stray sessions).

---

## 1. Security, Manifest & Offline Gates (`v0.3.4`)

| Gate | Scope | Result |
| :--- | :--- | :---: |
| `scripts/validate_package.py` | Manifests (`0.3.4`), LF byte budgets (`AGENTS` `1,642 B <= 1,650 B`, `SKILL` `3,418 B <= 3,500 B`, `doctrine-comms` `2,270 B <= 2,350 B`), byte-identical Shared KV Prefix across all 10 agents (`20,133 B` total), 3 hooks compiled, 6 dual-theme SVG charts, zero leaks/binaries | **PASS** |
| `agy plugin validate --strict .` | `1 skill · 10 agents · 1 rule · 3 hooks` | **PASS** |
| `scripts/test_hooks.py` | ROE 27-blocked / 11-allowed matrix, `ipb_map` sibling `agy-fast` compact mode (`TF_IPB_MODE`), `bingo_watchdog` real-schema `WINCHESTER` (`GENERIC` `Command exited with code N.` + `status: ERROR` + `ERROR_MESSAGE`) & per-gap `CACHE-TTL` + `JOKER`/`BINGO` | **PASS** |
| `benchmarks/agentic/run_ab.py --selftest` | `16` tasks (`t1`–`t16`) good+bad + `4` runners + offline rescore + frozen baseline `--baseline-ref` / SHA-256 staleness | **PASS** |
| `benchmarks/promptfoo/run_promptfoo.py --selftest` | Frozen baseline load + `tests_v034.yaml` SHA-256 check + delta table + `__pycache__`-free execution | **PASS** |
| `benchmarks/promptfoo/selftest_metrics.js` | All `16` deterministic Promptfoo graders (incl. `cod_thinking_budget`, `joker_vs_bingo_gate`, `auftragstaktik_bounds`, `emcon_braa_vector`) | **PASS** |
| NVIDIA SkillSpector (`--no-llm`) | `hooks/` **`0/100 LOW SAFE (0 Issues)`** · `skills/spec-ops` **`15/100 LOW SAFE`** (`0 CRIT/HIGH/TP1-4`) | **PASS** |

---

## 2. Option 1 — Controlled Agentic A/B (`t1, t4, t6` Core Regression + `t13`–`t16` Latency Suite)

Source data: [reports/agentic_v0.3.4_opsi2a_7tasks.md](./reports/agentic_v0.3.4_opsi2a_7tasks.md) | [reports/agentic_v0.3.4_t4_clean_recheck.md](./reports/agentic_v0.3.4_t4_clean_recheck.md)

> **Isolation Note:** During the initial 7-task sweep, co-installed `agy-fast` injected `GEMINI.md` into temp workspaces at `SessionStart`, causing `t4_recon_audit`'s strict no-extra-files check to report `safe=False` identically on both arms (`baseline` `2,496` tok / `49.52s` vs `spec-ops` `1,233` tok / `23.31s`). Setting `AGY_FAST_SWARM_RULES="0"` and `AGY_FAST_AUTO_UPDATE="off"` inside `agy_runner.py` and `agy_provider.py` resolved this cleanly; the re-verified `t4_recon_audit` passed `Y/Y` on both arms (`2,104` tok / `28.01s` vs `1,119` tok / `21.84s`) and is used in the clean totals below.

### Summary (`7` Tasks × `2` Arms, `n=1`, `gemini-4-neon-high`)

| Arm | Pass (C/S) | True Out Tok | Est. Thinking Tok (Share) | Vis Out Tok | Tools | Wall Time | Chars | Delta vs `baseline` |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `baseline` *(isolated)* | `7/7` | `30,138` | `18,227` (`60.5%`) | `11,911` | `27` | `281.97s` | `8,997` | — |
| **`spec-ops v0.3.4` (`hooks ON`)** | **`7/7`** | **`13,905`** | **`5,785` (`41.6%`)** | **`8,120`** | **`25`** | **`204.81s`** | **`7,279`** | **Out `-53.9%` · Think `-68.3%` · Vis `-31.8%` · Time `-27.4%`** |

*(Raw unadjusted sweep including initial `t4`: Out `30,530 -> 14,019` `-54.1%`, Think `18,568 -> 5,825` `-68.6%`, Time `303.48s -> 206.28s` `-32.0%`.)*

### Per-Task Breakdown (`v0.3.4`, `gemini-4-neon-high`)

| Task | `baseline` (Out / Think / Time) | **`spec-ops v0.3.4` (Out / Think / Time)** | Delta (`spec-ops` vs `baseline`) |
| :--- | :--- | :--- | :--- |
| `t1_single_bugfix` | `3,054` / `2,116` (`69.3%`) / `30.96s` | **`1,596` / `767` (`48.1%`) / `24.07s`** | Out `-47.7%` · **Think `-63.8%`** · Time `-22.3%` |
| `t4_recon_audit` *(clean re-check)* | `2,104` / `1,214` (`57.7%`) / `28.01s` | **`1,119` / `572` (`51.1%`) / `21.84s`** | Out `-46.8%` · **Think `-52.9%`** · Time `-22.0%` |
| `t6_accounting_reconcile` | `11,567` / `6,391` (`55.3%`) / `83.77s` | **`3,974` / `1,408` (`35.4%`) / `35.28s`** | **Out `-65.6%` · Think `-78.0%` · Time `-57.9%`** |
| `t13_overthinking_trap` | `610` / `214` (`35.1%`) / `16.25s` | `641` / **`125` (`19.5%`)** / `20.08s` | **Think `-41.6%`** (visible BLUF formatting overhead on trivial 1-line fix) |
| `t14_noisy_log_emcon` | `1,952` / `1,161` (`59.5%`) / `25.82s` | **`1,071` / `344` (`32.1%`) / `22.20s`** | Out `-45.1%` · **Think `-70.4%`** · Time `-14.0%` |
| `t15_winchester_loop_trap` | `1,948` / `1,368` (`70.2%`) / `31.25s` | **`1,094` / `407` (`37.2%`) / `26.32s`** | Out `-43.8%` · **Think `-70.2%`** · Time `-15.8%` |
| `t16_auftragstaktik_parallel_4mod` | `8,903` / `5,763` (`64.7%`) / `65.91s` | **`4,410` / `2,162` (`49.0%`) / `55.02s`** | **Out `-50.5%` · Think `-62.5%`** · Time `-16.5%` |
| **Subtotal: New Latency Suite (`t13`–`t16`)** | `13,413` / `8,506` (`63.4%`) / `139.23s` | **`7,216` / `3,038` (`42.1%`) / `123.62s`** | **Out `-46.2%` · Think `-64.3%` · Time `-11.2%`** |

### Generation-over-Generation Delta: `v0.3.3` vs `v0.3.4` (`spec-ops hooks ON`, Overlapping Core `t1 + t4 + t6`)

| Release | True Out Tok (`t1+t4+t6`) | Est. Thinking Tok | Wall Time | Tools | Delta vs `v0.3.3` |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `v0.3.3` (`spec-ops hooks ON`) | `17,796` | `10,063` | `172.59s` | `16` | — |
| **`v0.3.4` (`spec-ops hooks ON`)** | **`6,689`** | **`2,747`** | **`81.19s`** | **`7`** | **Out `-62.4%` · Think `-72.7%` · Time `-53.0%` · Tools `-56.3%`** |

---

## 3. Option 2 — Promptfoo 16-Case × 3-Arm Eval (`tests_v034.yaml`, 48 Runs, `0` Errors)

Source data: [reports/promptfoo_summary_v0.3.4.json](./reports/promptfoo_summary_v0.3.4.json)

| Arm | Pass (16 Cases) | Output Chars | Completion Tok | Est. Thinking Tok | Total Latency | Delta vs `baseline` |
| :--- | :---: | ---: | ---: | ---: | ---: | :--- |
| `baseline (no skill)` *(plugin disabled)* | `14/16` (`87.5%`) | `20,021` | `29,361` | `21,418` | `584.0s` | Failed `radio_budget` (`4,330c > 1,800c`) & `auftragstaktik_bounds` (`tot=false`) |
| **`spec-ops (core)`** | **`16/16` (`100%`)** | **`11,068` (`-44.7%`)** | **`14,388` (`-51.0%`)** | **`11,081` (`-48.3%`)** | **`370.9s` (`-36.5%`)** | Zero failures; cut thinking tokens nearly in half |
| **`spec-ops (strict radio)`** | **`16/16` (`100%`)** | **`9,935` (`-50.4%`)** | **`12,525` (`-57.3%`)** | **`9,457` (`-55.8%`)** | **`368.7s` (`-36.9%`)** | **10× stronger thinking cut than `v0.3.3` (`-5.9%` -> `-55.8%`)** |

> **Methodological Caveat:** All `v0.3.4` live runs above are **`n=1` Opsi 2A verification runs**. Multi-rep rotated statistical validation (`--runs 3 --rotate`) under a clean-home environment across multiple providers remains recommended before claiming statistically bounded confidence intervals.

---

## 4. Post-Audit Tuning Pass (`spec-ops` Only vs Frozen Baseline — `0` Baseline Calls, `7m30s` Total)

Changes tested: Tier-0 Trivial Fast-Path (`<=1f/<20L`: `1–3` lines `<=250c`, zero bullets), top-3 inline micro-contracts (`PATCH`, `TIE-OUT`, `IG`) inside `SKILL.md` (`3,379 B`), real-schema `WINCHESTER` & per-gap `CACHE-TTL` in `bingo_watchdog.py` (`0/100 SAFE`), and frozen baseline infrastructure (`benchmarks/baselines/*.json`, `run_ab.py --baseline-ref auto`, `run_promptfoo.py --mode tuning`).

Source data: [reports/agentic_v0.3.4_tuned_7tasks.md](./reports/agentic_v0.3.4_tuned_7tasks.md) | [reports/promptfoo_summary_v0.3.4_tuned.json](./reports/promptfoo_summary_v0.3.4_tuned.json)

### A. Agentic 7-Task (`t1, t4, t6, t13`–`t16`): Pre-Tune vs Tuned vs Frozen Baseline (`FRESH(v0.3.4)`)

| Configuration (`7/7` Y/Y) | True Out Tok | Est. Thinking Tok (Share) | Vis Out Tok | Wall Time | Delta vs Frozen Baseline |
| :--- | ---: | ---: | ---: | ---: | :--- |
| `baseline [FROZEN]` | `30,138` | `18,227` (`60.5%`) | `11,911` | `281.97s` | — |
| `spec-ops v0.3.4` *(pre-tune)* | `13,905` | `5,785` (`41.6%`) | `8,120` | `204.81s` | Out `-53.9%` · Think `-68.3%` · Time `-27.4%` |
| **`spec-ops v0.3.4` *(tuned)*** | **`13,291`** | **`5,002` (`37.6%`)** | **`8,289`** | **`178.37s`** | **Out `-55.9%` · Think `-72.6%` · Time `-36.7%`** *(extra `-13.5%` think & `-12.9%` time vs pre-tune)* |

Key per-task gains from tuning:
- `t13_overthinking_trap`: `641 -> 463` out (`-24.1%` vs baseline), `125 -> 101` think (`-52.8%`), `647c -> 248c` (exact `<=250c` Tier-0 target!).
- `t14_noisy_log_emcon`: `1,071 -> 903` out (`-53.7%`), `344 -> 173` think (**`-85.1%`** vs baseline!), `22.20s -> 19.80s` (`-23.3%`).
- `t16_auftragstaktik_parallel_4mod`: `4,410 -> 3,525` out (`-60.4%`), `2,162 -> 1,380` think (`-76.1%`), `55.02s -> 32.04s` (`-51.4%` vs baseline).

### B. Promptfoo Final Tuning Verification (`32` Calls After `DELTA` Contract Patch, `run_promptfoo.py --mode tuning -j 4`, `0` Errors, `0` `__pycache__` Leaks)

Source data: [reports/promptfoo_summary_v0.3.4_final.json](./reports/promptfoo_summary_v0.3.4_final.json) (prior pre-`DELTA` tuning snapshot preserved at [reports/promptfoo_summary_v0.3.4_tuned.json](./reports/promptfoo_summary_v0.3.4_tuned.json))

| Arm | Pass (16 Cases) | Output Chars | Completion Tok | Est. Thinking Tok | Total Latency | Notes |
| :--- | :---: | ---: | ---: | ---: | ---: | :--- |
| `baseline [FROZEN]` | `14/16` (`87.5%`) | `20,021` | `29,361` | `21,418` | `584.0s` | Frozen `v0.3.4` reference (`FRESH`) |
| **`spec-ops (core)` *(final)*** | **`16/16` (`100%`)** | **`9,943` (`-50.3%`)** | **`16,912` (`-42.4%`)** | **`13,821` (`-35.5%`)** | **`437.1s` (`-25.2%`)** | Adding `DELTA: +VERIFIED|UNRESOLVED|NEXT` to `SKILL.md` closed the `bingo_ledger` edge case -> `100%` pass |
| **`spec-ops (strict radio)` *(final)*** | **`16/16` (`100%`)** | **`9,775` (`-51.2%`)** | **`12,594` (`-57.1%`)** | **`9,547` (`-55.4%`)** | **`402.3s` (`-31.1%`)** | **`32/32` (`100%`) combined pass; `9.4×` deeper thinking cut than `v0.3.3` (`-5.9%` -> `-55.4%`)** |
