# Research Reference — Token Efficiency & Low-Latency Military C2 (`v0.3.2`)

- **Date:** 2026-12-22
- **Baseline Analyzed:** `task-force:spec-ops v0.3.1` (10 units `alpha`–`juliet`, 9 domain packs, `hooks: 0`)
- **Scope:** Empirical bottleneck profiling of `v0.3.1`, open-source token-efficiency architectures (`ponytail`, `graphify`, `microsoft/markitdown`, `cavecrew`, Anthropic Context Engineering, Aider/SWE-agent), and high-speed NATO/US military C2 communications protocols.

---

## 1. Empirical Bottlenecks in `v0.3.1`

Profiling raw telemetry from [`benchmarks/reports/agentic_v0.3.1.json`](../benchmarks/reports/agentic_v0.3.1.json) shows that visible response prose is already compact (`670–1,230 chars`), while **50%–89.9% of output tokens and wall-clock latency originate in internal thinking deliberation and cold-start workspace discovery**:

| Task (`spec-ops v0.3.1`) | Wall Time | True Out Tok | Est. Thinking Tok | Thinking Share | Cache Hit | Visible Chars | Bottleneck |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `t1_single_bugfix` | `44.31s` | `3,446` | `2,162` | **62.7%** | `75.0%` | `732` | Pre-edit deliberation + cold directory scan |
| `t4_recon_audit` | `26.32s` | `2,854` | `2,565` | **89.9%** | `92.2%` | `670` | Over-deliberating framing on a simple audit |
| `t6_accounting_reconcile` | `104.35s` | `13,443` | `6,959` | **51.8%** | `80.2%` | `1,230` | Multi-file sequential reading + tie-out loops |
| `t7_science_heavy_fanout` | `90.54s` | `10,467` | `6,012` | **57.4%** | `78.3%` | `1,012` | Deliberate `MDMP` overhead on a small 6-file fixture |
| `t8_long_horizon_bingo` | `60.85s` | `5,638` | `2,814` | **49.9%** | `80.1%` | `890` | Manual `BINGO` threshold evaluation + sequential reads |

---

## 2. Reference Open-Source Efficiency Mechanisms

### 2.1 Ponytail (Minimal-Diff & Anti-Deliberation)
- **Ladder-as-Reflex Clause:** In Ponytail's `v1 -> v2 -> v3` A/B benchmarks, eliminating deliberation over skipped options and tightening `SKILL.md` cut total wall time by **`-44%`** (`228s -> 127s`) while keeping minimal LOC (`47` vs `293` baseline).
- **Zero-LLM Workspace Map (`SessionStart`):** A `< 50 ms`, zero-dependency script listing top-level directories and exported symbols inside a `<= 2,000`-char budget removes 1–3 cold-start search turns before the first LLM reasoning step.

### 2.2 Graphify (`safishamsi/graphify`)
- **Deterministic Pass 1 Before LLM:** Local Tree-sitter AST extraction (`0` LLM tokens) precedes optional semantic passes, yielding up to `70x` token reduction on cross-file navigation.
- **Explicit Token Budgets & Content-Hash Caching:** `--budget N` caps retrieval volume; `(file_hash, prompt_hash)` caching prevents re-extraction of unchanged files; partial-read verification detects truncated file reads.

### 2.3 Microsoft MarkItDown (`microsoft/markitdown`)
- **Low-Token Document Conversion:** Converting PDF, DOCX, XLSX, PPTX, and HTML locally into clean Markdown strips XML noise and avoids multimodal page-image tokenization (`5–30x` lower input tokens).
- **2-Tier Escalation Rule:** Fast-path `MarkItDown` first; escalate to layout-aware OCR/vision (`pdf_vision` / Docling) only when dense multi-column tables or equations lose fidelity.

### 2.4 Cavecrew & Modern Context Engineering (Anthropic, Aider, SWE-agent, ACE)
- **Typed Subagent Return Contracts (`cavecrew`):** Fixed 1–5 line structured returns (`path:line — symbol — note`, terminal first-tokens) cut parent context bloat by `60–75%` across multi-turn delegations.
- **KV Prefix Cache Alignment:** Static, compact system prefixes (`rules/AGENTS.md`) maximize server-side KV reuse (`50–80%` TTFT reduction).
- **Delta State Appends (ACE):** Appending incremental bullet deltas rather than rewriting whole histories prevents context collapse and brevity bias.

---

## 3. High-Speed Military C2 Protocols Applied in `v0.3.2`

| Military Standard / Doctrine | Publication | Core Principle | `task-force v0.3.2` Implementation |
| :--- | :--- | :--- | :--- |
| **OODA *Implicit Guidance & Control* (`IG&C`)** | John Boyd (*The Essence of Winning and Losing*, 1995) | Direct **`Orient -> Act`** shortcut bypassing slow deliberate `Decide` on known patterns | Anti-deliberation reflex in `rules/AGENTS.md` + `SKILL.md`: execute Turn-1 tools immediately on matched patterns |
| **Battle Drills** | US Army `FM 3-21.8` / `STP 7-1` | Pre-wired, zero-deliberation collective reflexes for recurring situations | On-demand `references/battle-drills.md` (`BD-1`..`BD-6`) with 1-turn batched tool recipes |
| **`WARNO` + `IPB` Pre-Staging** | US Army `ADP 6-0` / `FM 6-0` | Prepare terrain intelligence before formal execution to overlap latency | Toggleable `SessionStart` hook (`hooks/ipb_map.py`, `< 80 ms`, `<= 1,500c`, `0` LLM) |
| **`RDSP` vs `MDMP` & Delta `FRAGO`** | US Army `FM 6-0` Ch. 9 | Fast execution adaptation via delta-only Fragmentary Orders instead of full `OPORD` rewrites | Full `OPORD` only for major ops; mid-run pivots emit 2–4 line delta `FRAGO` |
| **Link 16 (`TADIL-J`) Delta Tracking** | `MIL-STD-6016` / `STANAG 5516` | Packed micro-packets transmitting only state deltas exceeding threshold | Subagents/waves emit delta-only `J-Packet` diffs + pointer IDs (`path:line`, `ledger#id`) |
| **`CCIR` (`PIR`/`FFIR`) Push-by-Exception** | `ADP 6-0` / `JP 3-31` | Staff stays silent on nominal flow and interrupts HQ only on pre-defined critical triggers | Workers stay silent between tool calls and interrupt only on `PIR` (conflict/missing data) or `FFIR` (lock/quota/`WINCHESTER`/`BINGO`) |
| **`APP-11` / `USMTF` Micro-Schemas** | NATO `APP-11` / DoD `USMTF` | Rigid, parseable field contracts eliminating ambiguous prose | Role-typed 1–5 line return contracts (`SCOUT`, `PATCH`, `TIE-OUT`, `IG`, `DELTA`) |
| **`ATP 1-02.1` Control Brevity Codes** | ALSA `ATP 1-02.1` / NATO `APP-7` | Single unambiguous token replacing multi-sentence tactical status | Added `TALLY`, `NO JOY`, `SHACK`, `ABORT`, `PLAYTIME` |
| **`NAI`/`TAI` Decision Points (`F2T2EA`)** | `JP 3-60` / `JP 2-01.3` | Pre-wired trigger conditions coupling observation directly to action | Toggleable `PreInvocation` debounced `BINGO` watchdog (`hooks/bingo_watchdog.py`) + `PreToolUse` deterministic ROE gate (`hooks/roe_gate.py`) |
