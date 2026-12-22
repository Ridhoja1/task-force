# task-force:spec-ops — Portable Agentic A/B Benchmark

- **Generated:** 2026-12-22 01:54 UTC
- **Runner:** `agy` | **Model:** `gemini-4-neon-high` | **Runs/Cell:** `1` | **Order Rotation:** `OFF`
- **Baseline Plugin Isolation:** `ON`
- **Token Accounting:** True total = parent + all recursively spawned subagents (when supported by runner).

| Rep | Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok (%) | Tools | Sub | Time(s) | Reread | Chars |
| --: | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `t9_office_docx_xlsx_pdf` | `baseline` | Y/Y | 50,136 | 82.1% | 9,287 | 3,785 (40.8%) | 11 | 0 | 90.25 | 1 | 1389 |
| 1 | `t10_design_precision` | `baseline` | Y/Y | 43,542 | 75.1% | 5,387 | 2,744 (50.9%) | 7 | 0 | 56.1 | 0 | 1303 |
| 1 | `t11_heavy_slr_corpus` | `baseline` | N/Y | 58,559 | 69.1% | 13,026 | 5,981 (45.9%) | 18 | 0 | 92.78 | 0 | 1302 |
| 1 | `t12_heavy_codebase_refactor` | `baseline` | Y/Y | 21,856 | 91.8% | 7,407 | 2,854 (38.5%) | 21 | 0 | 74.86 | 0 | 1955 |
| 1 | `t9_office_docx_xlsx_pdf` | `spec-ops` | Y/Y | 47,074 | 79.2% | 6,815 | 2,864 (42.0%) | 8 | 0 | 74.5 | 1 | 1263 |
| 1 | `t10_design_precision` | `spec-ops` | Y/Y | 44,472 | 75.8% | 4,709 | 2,742 (58.2%) | 7 | 0 | 48.88 | 0 | 862 |
| 1 | `t11_heavy_slr_corpus` | `spec-ops` | N/Y | 66,117 | 78.6% | 13,481 | 5,437 (40.3%) | 21 | 0 | 108.81 | 0 | 1141 |
| 1 | `t12_heavy_codebase_refactor` | `spec-ops` | Y/Y | 46,814 | 71.1% | 7,130 | 2,708 (38.0%) | 20 | 0 | 61.2 | 0 | 1726 |
