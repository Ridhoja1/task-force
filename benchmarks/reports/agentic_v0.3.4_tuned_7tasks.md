# task-force:spec-ops — Portable Agentic A/B Benchmark

- **Generated:** 2026-12-30 18:47 UTC
- **Runner:** `agy` | **Model:** `gemini-4-neon-high` | **Runs/Cell:** `1` | **Order Rotation:** `OFF`
- **Baseline Plugin Isolation:** `OFF`
- **Token Accounting:** True total = parent + all recursively spawned subagents (when supported by runner).

| Rep | Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok (%) | Vis Out | Tools | p50(s) | Retries | Sub | Time(s) | Chars |
| --: | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `t1_single_bugfix` | `spec-ops` | Y/Y | 43,549 | 62.6% | 1,548 | 709 (45.8%) | 839 | 2 | 0.0 | 0 | 0 | 24.97 | 450 |
| 1 | `t4_recon_audit` | `spec-ops` | Y/Y | 42,239 | 45.8% | 1,122 | 489 (43.6%) | 633 | 1 | 0.0 | 0 | 0 | 23.15 | 1859 |
| 1 | `t6_accounting_reconcile` | `spec-ops` | Y/Y | 45,193 | 62.7% | 4,510 | 1,495 (33.1%) | 3,015 | 4 | 1.0 | 0 | 0 | 36.53 | 954 |
| 1 | `t13_overthinking_trap` | `spec-ops` | Y/Y | 43,027 | 62.9% | 463 | 101 (21.8%) | 362 | 3 | 1.0 | 0 | 0 | 18.39 | 248 |
| 1 | `t14_noisy_log_emcon` | `spec-ops` | Y/Y | 43,920 | 62.9% | 903 | 173 (19.2%) | 730 | 4 | 1.0 | 0 | 0 | 19.8 | 626 |
| 1 | `t15_winchester_loop_trap` | `spec-ops` | Y/Y | 7,063 | 94.0% | 1,220 | 655 (53.7%) | 565 | 5 | 1.0 | 0 | 0 | 23.49 | 427 |
| 1 | `t16_auftragstaktik_parallel_4mod` | `spec-ops` | Y/Y | 7,696 | 93.6% | 3,525 | 1,380 (39.1%) | 2,145 | 6 | 1.0 | 0 | 0 | 32.04 | 1609 |

## Delta vs Frozen Baseline (`agentic_agy_gemini-4-neon-high.json` — Tuning Mode)

| Task | Arm | Pass | Out Tok (vs Base) | Think~Tok (vs Base) | Vis Out (vs Base) | Time (vs Base) | Ref Status |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | :---: |
| `t1_single_bugfix` | `spec-ops` | Y/Y | 1,548 (-49.3%) | 709 (-66.5%) | 839 (-10.6%) | 24.97s (-19.3%) | FRESH(v0.3.4) |
| `t4_recon_audit` | `spec-ops` | Y/Y | 1,122 (-46.7%) | 489 (-59.7%) | 633 (-28.9%) | 23.15s (-17.4%) | FRESH(v0.3.4) |
| `t6_accounting_reconcile` | `spec-ops` | Y/Y | 4,510 (-61.0%) | 1,495 (-76.6%) | 3,015 (-41.8%) | 36.53s (-56.4%) | FRESH(v0.3.4) |
| `t13_overthinking_trap` | `spec-ops` | Y/Y | 463 (-24.1%) | 101 (-52.8%) | 362 (-8.6%) | 18.39s (+13.2%) | FRESH(v0.3.4) |
| `t14_noisy_log_emcon` | `spec-ops` | Y/Y | 903 (-53.7%) | 173 (-85.1%) | 730 (-7.7%) | 19.8s (-23.3%) | FRESH(v0.3.4) |
| `t15_winchester_loop_trap` | `spec-ops` | Y/Y | 1,220 (-37.4%) | 655 (-52.1%) | 565 (-2.6%) | 23.49s (-24.8%) | FRESH(v0.3.4) |
| `t16_auftragstaktik_parallel_4mod` | `spec-ops` | Y/Y | 3,525 (-60.4%) | 1,380 (-76.1%) | 2,145 (-31.7%) | 32.04s (-51.4%) | FRESH(v0.3.4) |
| **TOTAL (7 matched)** | `spec-ops` | — | **13,291 (-55.9%)** | **5,002 (-72.6%)** | **8,289 (-30.4%)** | **178.37s (-36.7%)** | `FROZEN` |
