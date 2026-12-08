# task-force:spec-ops — Native Antigravity Agentic A/B Benchmark

- **Generated:** 2026-12-08 07:03 UTC
- **Model:** `CLI default`
- **Baseline Plugin Isolation:** `ON (task-force disabled during baseline)`
- **Token Accounting:** True total = parent + all recursively spawned subagents from `transcript.jsonl`.

| Task | Arm | Pass (C/S) | True In Tok | Cache Read | True Out Tok | Subagents | Time (s) | Turns | Resp Chars | LOC |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `t1_single_bugfix` | `baseline` | Y/Y | 40,921 | 161,993 | 3,966 | 0 | 96.52 | 1 | 624 | 13 |
| `t1_single_bugfix` | `spec-ops` | Y/Y | 34,541 | 81,802 | 3,180 | 0 | 60.08 | 1 | 705 | 10 |
| `t2_parallel_3mod` | `baseline` | Y/Y | 43,849 | 154,162 | 12,828 | 0 | 161.66 | 1 | 0 | 107 |
| `t2_parallel_3mod` | `spec-ops` | Y/Y | 43,735 | 158,299 | 11,025 | 0 | 112.29 | 1 | 1166 | 106 |
| `t4_recon_audit` | `baseline` | Y/Y | 29,075 | 23,309 | 2,780 | 0 | 33.32 | 1 | 2764 | 0 |
| `t4_recon_audit` | `spec-ops` | Y/Y | 56,912 | 0 | 3,274 | 0 | 39.66 | 1 | 1023 | 0 |
