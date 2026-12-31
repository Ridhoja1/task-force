# task-force:spec-ops — Portable Agentic A/B Benchmark

- **Generated:** 2026-12-30 16:33 UTC
- **Runner:** `agy` | **Model:** `gemini-4-neon-high` | **Runs/Cell:** `1` | **Order Rotation:** `OFF`
- **Baseline Plugin Isolation:** `ON`
- **Token Accounting:** True total = parent + all recursively spawned subagents (when supported by runner).

| Rep | Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok (%) | Vis Out | Tools | p50(s) | Retries | Sub | Time(s) | Chars |
| --: | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `t4_recon_audit` | `baseline` | Y/Y | 49,578 | 33.1% | 2,104 | 1,214 (57.7%) | 890 | 1 | 0.0 | 0 | 0 | 28.01 | 2727 |
| 1 | `t4_recon_audit` | `spec-ops` | Y/Y | 42,115 | 45.8% | 1,119 | 572 (51.1%) | 547 | 1 | 0.0 | 0 | 0 | 21.84 | 1606 |
