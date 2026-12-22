# task-force:spec-ops — Portable Agentic A/B Benchmark

- **Generated:** 2026-12-22 09:58 UTC
- **Runner:** `agy` | **Model:** `gemini-4-neon-high` | **Runs/Cell:** `1` | **Order Rotation:** `OFF`
- **Baseline Plugin Isolation:** `ON`
- **Token Accounting:** True total = parent + all recursively spawned subagents (when supported by runner).

| Rep | Task | Arm | Pass (C/S) | True In | Cache% | True Out | Think~Tok (%) | Tools | Sub | Time(s) | Reread | Chars |
| --: | :--- | :--- | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | `t9_office_docx_xlsx_pdf` | `baseline` | Y/Y | 17,782 | 93.6% | 8,925 | 3,603 (40.4%) | 11 | 0 | 96.36 | 1 | 1609 |
| 1 | `t10_design_precision` | `baseline` | Y/Y | 42,828 | 74.9% | 3,987 | 1,760 (44.1%) | 7 | 0 | 44.83 | 0 | 1136 |
| 1 | `t11_heavy_slr_corpus` | `baseline` | Y/Y | 58,595 | 74.4% | 13,169 | 5,326 (40.4%) | 18 | 0 | 94.2 | 0 | 1457 |
| 1 | `t12_heavy_codebase_refactor` | `baseline` | Y/Y | 49,540 | 78.8% | 9,002 | 4,068 (45.2%) | 21 | 0 | 73.21 | 0 | 2156 |
| 1 | `t9_office_docx_xlsx_pdf` | `spec-ops` | Y/Y | 15,802 | 93.2% | 6,088 | 2,958 (48.6%) | 8 | 0 | 66.35 | 1 | 1250 |
| 1 | `t10_design_precision` | `spec-ops` | Y/Y | 12,432 | 93.2% | 4,449 | 2,584 (58.1%) | 7 | 0 | 49.0 | 0 | 790 |
| 1 | `t11_heavy_slr_corpus` | `spec-ops` | Y/Y | 28,079 | 85.5% | 11,111 | 3,740 (33.7%) | 19 | 0 | 79.65 | 0 | 1236 |
| 1 | `t12_heavy_codebase_refactor` | `spec-ops` | Y/Y | 49,013 | 70.5% | 10,024 | 5,559 (55.5%) | 20 | 0 | 76.78 | 0 | 1648 |
