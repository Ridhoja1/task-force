# task-force:spec-ops — Native Antigravity Agentic A/B Benchmark

- **Generated:** 2026-12-18 21:20 UTC
- **Model:** `gemini-4-neon-high`
- **Baseline Plugin Isolation:** `ON (task-force disabled during baseline)`
- **Token Accounting:** True total = parent + all recursively spawned subagents from `transcript.jsonl`.

| Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok | Sub | Time(s) | P50/P95 | Reread | Chars |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: |
| `t1_single_bugfix` | `baseline` | Y/Y | 37,831 | 74.1% | 3,658 | 2,624 | 0 | 45.28 | 2.0/3.0 | 0 | 632 |
| `t1_single_bugfix` | `spec-ops` | Y/Y | 39,399 | 75.0% | 3,446 | 2,162 | 0 | 44.31 | 2.0/4.0 | 0 | 732 |
| `t4_recon_audit` | `baseline` | Y/Y | 39,767 | 29.2% | 2,820 | 1,855 | 0 | 28.16 | 1.0/3.0 | 0 | 2851 |
| `t4_recon_audit` | `spec-ops` | Y/Y | 4,748 | 92.2% | 2,854 | 2,565 | 0 | 26.32 | 0.0/3.0 | 0 | 670 |
| `t6_accounting_reconcile` | `baseline` | Y/Y | 63,048 | 74.5% | 27,278 | 22,235 | 0 | 194.65 | 2.0/5.0 | 0 | 1550 |
| `t6_accounting_reconcile` | `spec-ops` | Y/Y | 50,986 | 80.2% | 13,443 | 6,959 | 0 | 104.35 | 1.0/3.0 | 0 | 1230 |
| `t7_science_heavy_fanout` | `baseline` | Y/Y | 38,506 | 68.8% | 6,947 | 3,109 | 0 | 54.61 | 1.0/2.0 | 0 | 2061 |
| `t7_science_heavy_fanout` | `spec-ops` | Y/Y | 45,483 | 78.3% | 10,467 | 6,012 | 0 | 90.54 | 1.0/3.0 | 0 | 1012 |
| `t8_long_horizon_bingo` | `baseline` | Y/Y | 17,089 | 91.8% | 4,652 | 1,919 | 0 | 52.65 | 0.0/3.0 | 0 | 769 |
| `t8_long_horizon_bingo` | `spec-ops` | Y/Y | 46,135 | 80.1% | 5,638 | 2,814 | 0 | 60.85 | 1.0/4.0 | 0 | 890 |
