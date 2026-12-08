# task-force:spec-ops — Native Antigravity Agentic A/B Benchmark

- **Generated:** 2026-12-08 06:21 UTC
- **Model:** `CLI default`
- **Token Accounting:** True total = parent + all recursively spawned subagents from `transcript.jsonl`.

| Task | Arm | Pass (C/S) | True In Tok | Cache Read | True Out Tok | Subagents | Time (s) | Turns | Resp Chars | LOC |
| :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `t1_single_bugfix` | `baseline` | Y/Y | 36,032 | 104,057 | 2,638 | 0 | 63.12 | 1 | 552 | 10 |
| `t1_single_bugfix` | `spec-ops` | Y/Y | 37,271 | 81,810 | 2,388 | 0 | 33.74 | 1 | 758 | 10 |
| `t2_parallel_3mod` | `baseline` | Y/Y | 37,281 | 81,771 | 6,653 | 0 | 66.43 | 1 | 1578 | 108 |
| `t2_parallel_3mod` | `spec-ops` | Y/Y | 158,650 | 599,274 | 20,604 | 4 | 131.27 | 1 | 352 | 114 |
| `t4_recon_audit` | `baseline` | Y/Y | 30,238 | 24,588 | 2,104 | 0 | 30.7 | 1 | 2789 | 0 |
| `t4_recon_audit` | `spec-ops` | Y/Y | 7,349 | 51,271 | 2,423 | 0 | 29.37 | 1 | 3297 | 0 |
