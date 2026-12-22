# `task-force:spec-ops` Benchmark Report — `v0.3.1` vs `v0.3.2` (OODA Battle Drills, Link 16 Delta/CCIR & Toggleable Zero-LLM Hooks)

- **Date:** 2026-12-22
- **Environment:** Antigravity CLI (`agy`), `gemini-4-neon-high` (`Gemini Neon (High)`), Windows 11, Python 3.14 / Node 24.
- **Archive Consolidation:** All `71` live headless test records (`15` Option 1 3-arm runs + `3` spawned subagents + `9` Smart Gate verification runs + `8` Test Suite v2 `t9`–`t12` smoke runs + `36` Option 2 Promptfoo runs) auto-archived into [history/v0.3.2.md](./history/v0.3.2.md) (`187,254 B`) and auto-deleted from `agy` CLI history.
- **Controlled Experiment Design:** Option 1 tested **3 isolated arms** on identical tasks to separate pure doctrine/compression gains (`spec-ops-nohooks`, `hooks.json` disabled) from lifecycle hook impact (`spec-ops`, all 3 hooks enabled: `ipb_map.py`, `bingo_watchdog.py`, `roe_gate.py`).

---

## 1. Footprint, Manifest & Security Gates (`v0.3.1` -> `v0.3.2`)

| Component | `v0.3.1` | `v0.3.2` | Delta | Status |
| :--- | ---: | ---: | ---: | :---: |
| `rules/AGENTS.md` | `1,873 B` | **`1,643 B`** | **-12.3%** | PASS (`<= 1,650 B`) |
| `skills/spec-ops/SKILL.md` | `4,158 B` | **`3,496 B`** | **-15.9%** | PASS (`<= 3,500 B`) |
| `references/doctrine-comms.md` | `1,784 B` | `2,190 B` | `+406 B` *(on-demand)* | PASS (`<= 2,350 B`) |
| `references/battle-drills.md` | — | `2,226 B` *(on-demand)* | New | PASS |
| 10 Agents (`alpha`–`juliet`) | `18,665 B` | `18,921 B` | `+1.4%` | PASS |
| Lifecycle Hooks (`hooks.json`) | `0` | **`3`** (`ipb_map` `7.9ms`, `bingo_watchdog` `11.8ms`, `roe_gate` `0.03ms`) | Toggleable ON/OFF | PASS |
| `agy plugin validate` | `1 skill · 10 agents · 1 rule · 0 hooks` | **`1 skill · 10 agents · 1 rule · 3 hooks`** | Validated | PASS |
| NVIDIA SkillSpector (`skills/spec-ops`) | `15/100 LOW SAFE` | **`15/100 LOW SAFE`** (`0 CRIT/HIGH/TP1-4`) | Clean | PASS |
| NVIDIA SkillSpector (`hooks/`) | — | **`0/100 LOW SAFE`** (`0 Issues`) | Clean | PASS |

---

## 2. Option 1 — 3-Arm Controlled Agentic A/B (`baseline` vs `hooks OFF` vs `hooks ON`)

Source data: [reports/agentic_v0.3.2.md](./reports/agentic_v0.3.2.md) | [reports/agentic_v0.3.2.json](./reports/agentic_v0.3.2.json) | Previous: [BENCHMARK_REPORT_v0.3.1.md](./BENCHMARK_REPORT_v0.3.1.md)

### Aggregate Summary Across 5 Tier 1 + Tier 2 Tasks

| Arm | Pass (C/S) | True Out Tok | Est. Thinking Tok | Wall Time | Tools | Subagents | Reread | Delta vs `v0.3.1` |
| :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `baseline` *(isolated)* | `5/5` | `29,115` | `13,686` | `298.14s` | `36` | `0` | `0` | — |
| `spec-ops v0.3.1` *(prior release)* | `5/5` | `35,848` | `20,512` | `326.37s` | n/a | `0` | `0` | reference |
| **`spec-ops v0.3.2` (`hooks OFF`)** | **`5/5`** | **`24,166`** | **`10,746`** | **`251.57s`** | **`34`** | **`0`** | **`0`** | **Out `-32.6%`, Think `-47.6%`, Time `-22.9%`** *(vs base: Out `-17.0%`, Think `-21.5%`, Time `-15.6%`)* |
| `spec-ops v0.3.2` (`hooks ON`, all 5) | `5/5` | `58,468` | `15,533` | `402.19s` | `57` | `3` *(`t7`)* | `0` | Skewed by `t7` false-spawn (`+35.3k` tok / `3` subagents) |
| `spec-ops v0.3.2` (`hooks ON`, excl. `t7`) | `4/4` | `23,144` | `11,927` | `228.20s` | **`22`** | `0` | `0` | Fastest on nested `t8` (`47.05s`, `-19.4%` vs `hooks OFF`, `91.8%` cache) |

### Per-Task Breakdown (`baseline` | `v0.3.1` | `v0.3.2 hooks OFF` | `v0.3.2 hooks ON`)

| Task | `baseline` | `v0.3.1` | **`v0.3.2` (`hooks OFF`)** | `v0.3.2` (`hooks ON`) |
| :--- | :--- | :--- | :--- | :--- |
| `t1_single_bugfix` | `4,262` tok · `3,136` th · `52.71s` | `3,446` tok · `2,162` th · `44.31s` | **`1,901` tok (-44.8%) · `950` th (-56.1%) · `29.56s` (-33.3%)** | `3,106` tok · `2,158` th · `40.88s` (`4` tools) |
| `t4_recon_audit` | `2,693` tok · `1,675` th · `29.61s` | `2,854` tok · `2,565` th · `26.32s` | **`1,909` tok (-33.1%) · `1,097` th (-57.2%) · `24.54s`** | `1,968` tok · `1,166` th · `31.82s` (`1` tool) |
| `t6_accounting_reconcile` | `10,421` tok · `5,022` th · `87.93s` | `13,443` tok · `6,959` th · `104.35s` | **`10,016` tok (-25.5%) · `4,142` th (-40.5%) · `85.81s` (-17.8%)** | `12,917` tok · `6,374` th · `108.45s` (`81.5%` cache) |
| `t7_science_heavy_fanout` | `7,143` tok · `2,106` th · `69.92s` | `10,467` tok · `6,012` th · `90.54s` | **`5,292` tok (-49.4%) · `2,483` th (-58.7%) · `53.30s` (-41.1%)** | `35,324` tok · `3,606` th · `173.99s` (`sub=3` false fan-out) |
| `t8_long_horizon_bingo` | `4,596` tok · `1,747` th · `57.97s` | `5,638` tok · `2,814` th · `60.85s` | `5,048` tok (-10.5%) · `2,074` th (-26.3%) · `58.36s` | **`5,153` tok · `47.05s` (-19.4%) · `91.8%` cache (`8` tools)** |

---

## 3. Option 2 — Promptfoo 3-Arm × 12-Case Eval Grid (36 Runs, 0 Errors)

Source data: [reports/promptfoo_summary_v0.3.2.json](./reports/promptfoo_summary_v0.3.2.json)

| Arm | Pass (12 Cases) | Output Chars | Completion Tok | Think~Tok | Total Latency | Cases 1–10 (`v0.3.1 -> v0.3.2` Comp / Think) |
| :--- | :---: | ---: | ---: | ---: | ---: | :--- |
| `baseline (no skill)` *(plugin off)* | `9/12` (75.0%) | `19,634` | `25,276` | `19,006` | `344.7s` | `20,580` comp / `15,438` think (`8/10`) |
| `spec-ops (core)` `v0.3.2` | `11/12` (91.7%*) | `7,957` (**-59.5%**) | **`19,183` (-24.1%)** | **`16,833` (-11.4%)** | **`236.9s` (-31.3%)** | **`18,982 -> 16,265` (-14.3%)** / **`17,076 -> 14,269` (-16.4%)** |
| **`spec-ops (strict radio)` `v0.3.2`** | **`12/12` (100%)** | **`7,457` (-62.0%)** | **`20,977` (-17.0%)** | `18,683` | **`237.4s` (-31.1%)** | `16,914 -> 18,280` (`10/10` pass, `6,422c`) |

*\*On Case 10 (`bingo_ledger`), `spec-ops (core)` produced a valid `568c` checkpoint without the literal `VERIFIED`/`NEXT` keywords defined in `doctrine-comms.md`, whereas `spec-ops (strict radio)` passed `12/12`. On Case 12 (`frago_delta_ccir`), `baseline` FAILED (`1,790c` reprinting unchanged OPORD structure) while both `spec-ops` arms PASSED at `460–485c` (`-74%`).*

> **Audit Disclosure (Promptfoo Isolation & Latency Caveat):** Post-release audit of `history/v0.3.2.md` identified that all 3 `baseline` failures (`9/12`) were character-limit violations rather than factual errors, and in `5/12` cases `baseline` read on-disk plugin files despite `agy plugin disable`. On the `7` unaffected cases, `spec-ops` remained **~63% shorter** (`output_chars`), while latency was **~5% faster** in `core` mode and **level** in `strict radio` mode. The aggregate `-31%` latency figure is therefore marked **unconfirmed** pending a clean-home (`HOME`/`USERPROFILE` isolated) `--runs 3 --rotate` re-run.

---

## 4. Smart Gate Tuning (`ipb_map.py`) & Final Empirical Hook Verdict

After the initial 3-arm run exposed a false `sub=3` fan-out on `t7_science_heavy_fanout` (`6` flat files `< 1 KB`), `hooks/ipb_map.py` was upgraded with a **Smart Gate aligned to the `SKILL.md` Spawn Gate (`MIN_FILES=4` or `>= 15 KB` or `graphify`/`ledger`)** plus explicit `SCOPE: <N> files, <X.X> KB, small -> HQ direct (0 subagents)` header output.

### Before vs After Smart Gate (`hooks ON`, `gemini-4-neon-high`)
Source data: [reports/agentic_v0.3.2_smartgate_5task.md](./reports/agentic_v0.3.2_smartgate_5task.md) | [reports/agentic_v0.3.2_smartgate_t7.md](./reports/agentic_v0.3.2_smartgate_t7.md)

| Task | `v0.3.1` | `v0.3.2` (`hooks OFF`) | `v0.3.2` (`hooks ON` Pre-Gate) | **`v0.3.2` (`hooks ON` Smart Gate)** |
| :--- | :--- | :--- | :--- | :--- |
| `t1_single_bugfix` | `3,446` tok · `44.31s` | `1,901` tok · `29.56s` | `3,106` tok · `40.88s` (`71%` cache) | **`2,070` tok (-33.4%) · `34.13s` (-16.5%) · `92.0%` cache** |
| `t4_recon_audit` | `2,854` tok · `26.32s` | `1,909` tok · `24.54s` | `1,968` tok · `31.82s` (`45%` cache) | **`1,888` tok · `26.69s` (-16.1%) · `93.0%` cache · `1` tool** |
| `t7_science_heavy_fanout` | `10,467` tok · `90.54s` | `5,292` tok · `53.30s` (`8` tools) | `35,324` tok · `173.99s` (`sub=3`) | **`5,146` tok (-85.4%) · `46.46s` (-73.3% / -12.8% vs OFF) · `7` tools · `sub=0`** |
| `t8_long_horizon_bingo` | `5,638` tok · `60.85s` | `5,048` tok · `58.36s` (`11` tools) | `5,153` tok · `47.05s` (`8` tools) | **`3,912` tok (-22.5% vs OFF) · `44.60s` (-23.6% vs OFF) · `92.6%` cache · `8` tools** |
| **4-Task Subtotal (`t1+t4+t7+t8`)** | **`22,405` tok · `222.02s`** | **`14,150` tok · `165.76s` · `25` tools** | `45,551` tok · `293.74s` · `48` tools | **`13,016` tok · `151.88s` · `21` tools** *(4-task subset only; see full 5-task disclosure below)* |

> **Audit Disclosure (Full 5-Task `hooks ON` Totals — Unconfirmed Saving):**
> In the recorded 5-task run (`agentic_v0.3.2_smartgate_5task.json`, taken with `MIN_FILES=8` before lowering to `MIN_FILES=4`), `t7` was skipped by `ipb_map` and still false-spawned `3` subagents (`28,369` tok / `220.51s`), yielding a raw 5-task total of **`53,301` tok / `470s`**. Replacing `t7` with the post-fix `MIN_FILES=4` re-run (`agentic_v0.3.2_smartgate_t7.json`: `5,146` tok / `46.46s`, `sub=0`) and including `t6` (`17,062` tok / `144.45s`, where `3` flat files skipped `ipb_map`) yields a 5-task total of **`30,078` tok / `296s`** vs `hooks OFF` (`24,166` tok / `252s`) and `baseline` (`29,115` tok / `298s`). Therefore, an aggregate token/time saving from `hooks ON` is **not yet statistically confirmed** at `n=1` and requires `--runs 3 --rotate` validation.

### Final Hook Policy Verdict (All 3 Default ON — Safety & Guardrail Value Confirmed; Speed Gain Unconfirmed at `n=1`)

| Hook | Latency | SkillSpector | Live Verification | Final Verdict |
| :--- | ---: | :---: | :--- | :---: |
| **`ipb-map`** (`SessionStart`, Smart Gate) | `7.5 ms` | `0/100 SAFE` | Eliminated `t7` false-spawn after `MIN_FILES=4` (`46.46s`, `sub=0`); aggregate 5-task speed saving remains unconfirmed at `n=1` due to `t6` variance | **DEFAULT ON (Toggleable)** |
| **`bingo-watchdog`** (`PreInvocation`) | `11.8 ms` | `0/100 SAFE` | Fired live cleanly at `~312k` context tokens; debounced; zero overhead on short sessions | **DEFAULT ON (Toggleable)** |
| **`roe-gate`** (`PreToolUse`, `force_ask`) | `0.03 ms` | `0/100 SAFE` | Zero token cost; deterministic fail-closed `decision: "force_ask"` on irreversible git/gh/flash/delete commands and `manage_task` stdin | **DEFAULT ON (Toggleable)** |

---

## 5. Test Suite v2 Expansion — Live Run 1 Smoke A/B (`t9`–`t12`, Realistic Office, Design, Heavy SLR & Heavy Refactor)

To evaluate realistic multi-format office documents (`.xlsx`/`.docx`/`%PDF-1.4` generated via pure-stdlib `fixtures_gen.py`), parametric/WCAG design precision, a `~42 KB` 12-paper SLR corpus, and a `~30 KB` 12-file 3-subsystem Python refactor, Run 1 executed `baseline` vs `spec-ops` (`n=1` smoke, `gemini-4-neon-high`, `3` default-ON hooks active).

Source data: [reports/agentic_v0.3.2_new_v2.md](./reports/agentic_v0.3.2_new_v2.md) | [reports/agentic_v0.3.2_new_v2.json](./reports/agentic_v0.3.2_new_v2.json) | Portable Spec: [BENCHMARK_SPEC.md](./BENCHMARK_SPEC.md)

| Task | Arm | Pass (C/S) | True Out Tok | Think~Tok | Tools | Time (s) | Chars | `spec-ops` vs `baseline` |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `t9_office_docx_xlsx_pdf` | `baseline` | Y/Y | `9,287` | `3,785` | `11` | `90.25s` | `1,389` | — |
| `t9_office_docx_xlsx_pdf` | **`spec-ops`** | **Y/Y** | **`6,815` (-26.6%)** | **`2,864` (-24.3%)** | **`8` (-27.3%)** | **`74.50s` (-17.5%)** | **`1,263`** | **Clear win across every metric** |
| `t10_design_precision` | `baseline` | Y/Y | `5,387` | `2,744` | `7` | `56.10s` | `1,303` | — |
| `t10_design_precision` | **`spec-ops`** | **Y/Y** | **`4,709` (-12.6%)** | `2,742` | `7` | **`48.88s` (-12.9%)** | **`862` (-33.8%)** | **Faster, fewer tokens, 34% tighter** |
| `t11_heavy_slr_corpus` | `baseline` | Y*/Y | `13,026` | `5,981` | `18` | `92.78s` | `1,302` | — |
| `t11_heavy_slr_corpus` | `spec-ops` | Y*/Y | `13,481` (+3.5%) | **`5,437` (-9.1%)** | `21` | `108.81s` (+17.3%) | **`1,141` (-12.4%)** | Lower thinking (`-9.1%`), higher cache (`78.6%` vs `69.1%`) |
| `t12_heavy_codebase_refactor` | `baseline` | Y/Y | `7,407` | `2,854` | `21` | `74.86s` | `1,955` | `src_loc=78` |
| `t12_heavy_codebase_refactor` | **`spec-ops`** | **Y/Y** | **`7,130` (-3.7%)** | **`2,708` (-5.1%)** | **`20`** | **`61.20s` (-18.2%)** | **`1,726` (-11.7%)** | **Faster (`-18.2%`), leaner code (`src_loc=70`, `-10.3%`)** |
| **TOTAL (4 New Tasks)** | **`baseline` -> `spec-ops`** | **4/4 -> 4/4*** | **`35,107` -> `32,135` (-8.5%)** | **`15,364` -> `13,751` (-10.5%)** | **`57` -> `56`** | **`313.99s` -> `293.39s` (-6.6%)** | **`5,949` -> `4,992` (-16.1%)** | **Won 3/4 tasks outright; `0` false-spawns** |

*\*Honest Grader Note (`t11_heavy_slr_corpus`): During Run 1, BOTH `baseline` and `spec-ops` scored `bingo=True c1=True c2=True doi=True` and rigorously reported `valid_2020_plus_count: 8` (correctly excluding malformed-DOI paper `p10` from the 9 `2020+` papers), whereas the initial grader checked `== 9`. The `t11` grader & prompt were immediately corrected to `== 8` (strict academic validity) and re-verified via `run_ab.py --selftest` (`12/12 PASS`).*

