# task-force:spec-ops — Native Antigravity Agentic A/B Benchmark

- **Generated:** 2026-12-22 00:50 UTC
- **Model:** `gemini-4-neon-high`
- **Baseline Plugin Isolation:** `OFF`
- **Token Accounting:** True total = parent + all recursively spawned subagents from `transcript.jsonl`.

| Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok (%) | Tools | Sub | Time(s) | Reread | Chars |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `t1_single_bugfix` | `spec-ops` | Y/Y | 11,095 | 92.0% | 2,070 | 1,119 (54.1%) | 5 | 0 | 34.13 | 0 | 653 |
| `t4_recon_audit` | `spec-ops` | Y/Y | 4,862 | 93.0% | 1,888 | 1,265 (67.0%) | 1 | 0 | 26.69 | 0 | 1811 |
| `t6_accounting_reconcile` | `spec-ops` | Y/Y | 57,306 | 81.0% | 17,062 | 10,606 (62.2%) | 9 | 0 | 144.45 | 0 | 1167 |
| `t7_science_heavy_fanout` | `spec-ops` | Y/Y | 205,182 | 71.6% | 28,369 | 3,184 (11.2%) | 27 | 3 | 220.51 | 0 | 2053 |
| `t8_long_horizon_bingo` | `spec-ops` | Y/Y | 10,551 | 92.6% | 3,912 | 1,269 (32.4%) | 8 | 0 | 44.6 | 0 | 775 |
