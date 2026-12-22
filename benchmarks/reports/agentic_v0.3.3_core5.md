# task-force:spec-ops — Portable Agentic A/B Benchmark

- **Generated:** 2026-12-22 09:47 UTC
- **Runner:** `agy` | **Model:** `gemini-4-neon-high` | **Runs/Cell:** `1` | **Order Rotation:** `OFF`
- **Baseline Plugin Isolation:** `ON`
- **Token Accounting:** True total = parent + all recursively spawned subagents (when supported by runner).

| Rep | Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok (%) | Tools | Sub | Time(s) | Reread | Chars |
| --: | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `t1_single_bugfix` | `baseline` | Y/Y | 43,165 | 74.8% | 3,644 | 2,629 (72.1%) | 6 | 0 | 48.57 | 0 | 533 |
| 1 | `t4_recon_audit` | `baseline` | Y/Y | 6,059 | 90.8% | 2,191 | 1,335 (60.9%) | 1 | 0 | 24.63 | 0 | 2522 |
| 1 | `t6_accounting_reconcile` | `baseline` | Y/Y | 23,283 | 90.5% | 13,717 | 8,741 (63.7%) | 9 | 0 | 108.41 | 0 | 1309 |
| 1 | `t7_science_heavy_fanout` | `baseline` | Y/Y | 12,280 | 91.3% | 6,056 | 2,904 (48.0%) | 8 | 0 | 60.13 | 0 | 2130 |
| 1 | `t8_long_horizon_bingo` | `baseline` | Y/Y | 48,334 | 80.2% | 5,394 | 2,464 (45.7%) | 10 | 0 | 79.79 | 0 | 1043 |
| 1 | `t1_single_bugfix` | `spec-ops-nohooks` | Y/Y | 40,865 | 71.1% | 2,872 | 1,667 (58.0%) | 5 | 0 | 42.48 | 0 | 780 |
| 1 | `t4_recon_audit` | `spec-ops-nohooks` | Y/Y | 37,896 | 45.4% | 2,074 | 1,392 (67.1%) | 1 | 0 | 25.54 | 0 | 2041 |
| 1 | `t6_accounting_reconcile` | `spec-ops-nohooks` | Y/Y | 53,751 | 83.2% | 11,068 | 4,411 (39.9%) | 10 | 0 | 97.19 | 0 | 1158 |
| 1 | `t7_science_heavy_fanout` | `spec-ops-nohooks` | Y/Y | 43,276 | 71.6% | 6,833 | 3,217 (47.1%) | 9 | 0 | 66.98 | 0 | 1562 |
| 1 | `t8_long_horizon_bingo` | `spec-ops-nohooks` | Y/Y | 16,523 | 92.5% | 5,130 | 2,208 (43.0%) | 10 | 0 | 72.71 | 0 | 1062 |
| 1 | `t1_single_bugfix` | `spec-ops` | Y/Y | 41,821 | 70.1% | 2,144 | 1,067 (49.8%) | 5 | 0 | 29.89 | 0 | 724 |
| 1 | `t4_recon_audit` | `spec-ops` | Y/Y | 37,842 | 45.4% | 2,549 | 1,883 (73.9%) | 1 | 0 | 29.62 | 0 | 2034 |
| 1 | `t6_accounting_reconcile` | `spec-ops` | Y/Y | 54,399 | 83.6% | 13,103 | 7,113 (54.3%) | 10 | 0 | 113.08 | 0 | 1501 |
| 1 | `t7_science_heavy_fanout` | `spec-ops` | Y/Y | 9,823 | 90.9% | 4,907 | 2,343 (47.7%) | 7 | 0 | 42.3 | 0 | 1020 |
| 1 | `t8_long_horizon_bingo` | `spec-ops` | Y/Y | 42,867 | 70.1% | 3,919 | 1,377 (35.1%) | 8 | 0 | 38.45 | 0 | 846 |
