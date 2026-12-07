# Domain Pack: Academic SLR, Citations & Publication Hygiene

Load when `alpha`, `golf`, or `hotel` handles academic literature reviews, BibTeX curation, PDF ingestion, or IMRaD manuscript drafting.

## 1. Literature Discovery Standards (`alpha`)
- **Recency First (2020+):** Default to peer-reviewed publications from 2020 onward (`from-pub-date:2020-01-01`). Label pre-2020 seminal works, textbooks, or engineering standards explicitly as `[Foundational/Standard]`.
- **Venue Coverage:** Query IEEE Xplore (`prefix:10.1109`) and ScienceDirect/Elsevier (`prefix:10.1016`) alongside open-access venues (Nature Portfolio, Optica, MDPI, arXiv, domain journals).
- **PDF & DOI Verification:** Verify every programmatically downloaded PDF starts with `%PDF-` magic bytes and has non-zero size. Record paywalled/browser-gated papers in a manual-fetch checklist with verified DOI, target folder, and direct link.
- **Ingestion:** Convert PDFs/DOCX/XLSX via `markitdown` MCP (`convert_to_markdown`) or workspace `ingest_literature.py` when present; refresh `graphify` (`python -m graphify update .`) if the workspace uses `graphify-out/`.

## 2. Manuscript & Text Hygiene (`golf`)
- Draft IMRaD sections in clean, formal academic prose (never radio shorthand).
- Ground every numerical claim, equation, figure reference, and citation in verified BibTeX/CSV/simulation files.
- Run local zero-dep `skills/spec-ops/scripts/text_hygiene.py purge` and `audit` on draft Markdown/LaTeX files to strip zero-width tracking characters and measure 5-gram entropy (`> 0.85`) and sentence burstiness (`std_dev > 6.0`).
- **OPSEC / NDA Rule:** Never upload unpublished, confidential, or NDA manuscripts to external web humanizer/paraphrasing services without explicit user release.

## 3. IG Peer-Review Gate (`hotel`)
- Cross-check every in-text citation key against `references.bib` / SLR matrix.
- Re-verify `%PDF-` headers, DOI resolution, 2020+ compliance, and zero fabricated metrics.
- Flag unsupported extrapolations or missing baseline comparisons as `CRITICAL` or `MINOR`.
