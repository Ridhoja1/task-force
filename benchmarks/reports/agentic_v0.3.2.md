# task-force:spec-ops — Native Antigravity Agentic A/B Benchmark

- **Generated:** 2026-12-22 00:23 UTC
- **Model:** `gemini-4-neon-high`
- **Baseline Plugin Isolation:** `ON (task-force disabled during baseline)`
- **Token Accounting:** True total = parent + all recursively spawned subagents from `transcript.jsonl`.

| Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok (%) | Tools | Sub | Time(s) | Reread | Chars |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `t1_single_bugfix` | `baseline` | Y/Y | 41,881 | 75.7% | 4,262 | 3,136 (73.6%) | 6 | 0 | 52.71 | 0 | 568 |
| `t1_single_bugfix` | `spec-ops-nohooks` | Y/Y | 41,601 | 70.1% | 1,901 | 950 (50.0%) | 5 | 0 | 29.56 | 0 | 658 |
| `t1_single_bugfix` | `spec-ops` | Y/Y | 41,042 | 71.0% | 3,106 | 2,158 (69.5%) | 4 | 0 | 40.88 | 0 | 671 |
| `t4_recon_audit` | `baseline` | Y/Y | 41,228 | 37.3% | 2,693 | 1,675 (62.2%) | 1 | 0 | 29.61 | 0 | 3099 |
| `t4_recon_audit` | `spec-ops-nohooks` | Y/Y | 36,640 | 47.0% | 1,909 | 1,097 (57.5%) | 1 | 0 | 24.54 | 0 | 2451 |
| `t4_recon_audit` | `spec-ops` | Y/Y | 37,898 | 45.3% | 1,968 | 1,166 (59.2%) | 1 | 0 | 31.82 | 0 | 2399 |
| `t6_accounting_reconcile` | `baseline` | Y/Y | 48,975 | 78.3% | 10,421 | 5,022 (48.2%) | 8 | 0 | 87.93 | 0 | 1282 |
| `t6_accounting_reconcile` | `spec-ops-nohooks` | Y/Y | 51,191 | 81.4% | 10,016 | 4,142 (41.4%) | 9 | 0 | 85.81 | 0 | 1871 |
| `t6_accounting_reconcile` | `spec-ops` | Y/Y | 53,446 | 81.5% | 12,917 | 6,374 (49.3%) | 9 | 0 | 108.45 | 0 | 1233 |
| `t7_science_heavy_fanout` | `baseline` | Y/Y | 20,280 | 91.8% | 7,143 | 2,106 (29.5%) | 11 | 0 | 69.92 | 0 | 2086 |
| `t7_science_heavy_fanout` | `spec-ops-nohooks` | Y/Y | 42,537 | 71.0% | 5,292 | 2,483 (46.9%) | 8 | 0 | 53.3 | 0 | 1461 |
| `t7_science_heavy_fanout` | `spec-ops` | Y/Y | 138,446 | 79.4% | 35,324 | 3,606 (10.2%) | 35 | 3 | 173.99 | 0 | 379 |
| `t8_long_horizon_bingo` | `baseline` | Y/Y | 49,166 | 79.6% | 4,596 | 1,747 (38.0%) | 10 | 0 | 57.97 | 0 | 940 |
| `t8_long_horizon_bingo` | `spec-ops-nohooks` | Y/Y | 48,772 | 78.1% | 5,048 | 2,074 (41.1%) | 11 | 0 | 58.36 | 0 | 839 |
| `t8_long_horizon_bingo` | `spec-ops` | Y/Y | 11,997 | 91.8% | 5,153 | 2,229 (43.3%) | 8 | 0 | 47.05 | 0 | 1071 |
