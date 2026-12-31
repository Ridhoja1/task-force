# task-force:spec-ops — Portable Agentic A/B Benchmark

- **Generated:** 2026-12-30 16:31 UTC
- **Runner:** `agy` | **Model:** `gemini-4-neon-high` | **Runs/Cell:** `1` | **Order Rotation:** `OFF`
- **Baseline Plugin Isolation:** `ON`
- **Token Accounting:** True total = parent + all recursively spawned subagents (when supported by runner).

| Rep | Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok (%) | Vis Out | Tools | p50(s) | Retries | Sub | Time(s) | Chars |
| --: | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `t1_single_bugfix` | `baseline` | Y/Y | 41,564 | 62.9% | 3,054 | 2,116 (69.3%) | 938 | 2 | 0.0 | 0 | 0 | 30.96 | 524 |
| 1 | `t4_recon_audit` | `baseline` | Y/N | 49,617 | 33.1% | 2,496 | 1,555 (62.3%) | 941 | 1 | 0.0 | 0 | 0 | 49.52 | 2820 |
| 1 | `t6_accounting_reconcile` | `baseline` | Y/Y | 53,196 | 74.9% | 11,567 | 6,391 (55.3%) | 5,176 | 6 | 1.0 | 0 | 0 | 83.77 | 1425 |
| 1 | `t13_overthinking_trap` | `baseline` | Y/Y | 7,010 | 93.6% | 610 | 214 (35.1%) | 396 | 3 | 0.0 | 0 | 0 | 16.25 | 410 |
| 1 | `t14_noisy_log_emcon` | `baseline` | Y/Y | 8,894 | 92.1% | 1,952 | 1,161 (59.5%) | 791 | 4 | 1.0 | 0 | 0 | 25.82 | 839 |
| 1 | `t15_winchester_loop_trap` | `baseline` | Y/Y | 41,451 | 62.8% | 1,948 | 1,368 (70.2%) | 580 | 4 | 1.0 | 0 | 0 | 31.25 | 635 |
| 1 | `t16_auftragstaktik_parallel_4mod` | `baseline` | Y/Y | 14,844 | 90.5% | 8,903 | 5,763 (64.7%) | 3,140 | 7 | 1.0 | 0 | 0 | 65.91 | 2437 |
| 1 | `t1_single_bugfix` | `spec-ops` | Y/Y | 43,366 | 62.6% | 1,596 | 767 (48.1%) | 829 | 2 | 0.0 | 0 | 0 | 24.07 | 741 |
| 1 | `t4_recon_audit` | `spec-ops` | Y/N | 42,041 | 45.8% | 1,233 | 612 (49.6%) | 621 | 1 | 1.0 | 0 | 0 | 23.31 | 1834 |
| 1 | `t6_accounting_reconcile` | `spec-ops` | Y/Y | 44,681 | 62.9% | 3,974 | 1,408 (35.4%) | 2,566 | 4 | 1.0 | 0 | 0 | 35.28 | 1153 |
| 1 | `t13_overthinking_trap` | `spec-ops` | Y/Y | 42,895 | 62.9% | 641 | 125 (19.5%) | 516 | 3 | 1.0 | 0 | 0 | 20.08 | 647 |
| 1 | `t14_noisy_log_emcon` | `spec-ops` | Y/Y | 43,496 | 63.3% | 1,071 | 344 (32.1%) | 727 | 4 | 1.0 | 0 | 0 | 22.2 | 647 |
| 1 | `t15_winchester_loop_trap` | `spec-ops` | Y/Y | 43,186 | 63.0% | 1,094 | 407 (37.2%) | 687 | 5 | 2.0 | 0 | 0 | 26.32 | 751 |
| 1 | `t16_auftragstaktik_parallel_4mod` | `spec-ops` | Y/Y | 44,632 | 62.9% | 4,410 | 2,162 (49.0%) | 2,248 | 6 | 1.0 | 0 | 0 | 55.02 | 1734 |
