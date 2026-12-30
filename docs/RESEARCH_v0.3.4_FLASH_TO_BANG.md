# Research Reference — Flash-to-Bang Latency Reduction & C2 Evolution (`v0.3.4`)

- **Date:** 2026-12-30
- **Baseline Analyzed:** `task-force:spec-ops v0.3.3` (`10` units `alpha`–`juliet`, `9` domain packs, `3` hooks: `ipb_map`, `bingo_watchdog`, `roe_gate`)
- **Scope:** Six-component *Flash-to-Bang* latency decomposition of `v0.3.3`, 2025–2026 reasoning-latency reduction literature, advanced NATO/US military C2 doctrines beyond `v0.3.2`, zero-redundancy ecosystem feature absorption, and testable latency benchmarks (`t13`–`t16` + 16-case Promptfoo).

---

## 1. Six-Component *Flash-to-Bang* Latency Anatomy

Total wall-clock latency in an agentic workflow decomposes into six additive terms:

```text
T_total = T_hook + T_prefill + T_think + T_decode + T_safety_tool + T_sync
```

Empirical profiling of [`benchmarks/BENCHMARK_REPORT_v0.3.3.md`](../benchmarks/BENCHMARK_REPORT_v0.3.3.md) confirmed that `v0.3.3` already compressed visible prose (`T_decode`, `-55.5%` Promptfoo chars), leaving four dominant bottlenecks:

| Component | `v0.3.3` Empirical Signal | Root Cause | `v0.3.4` Countermeasure |
| :--- | :--- | :--- | :--- |
| **`T_think`** *(50%–74% of output tokens)* | `t4` `1,883` think tok (`29.62s`), `t6` `7,113` (`113.08s`), `t10` `2,584` (`49.00s`), `t12` `5,559` (`76.78s`) | Compressed visible output without compressing internal reasoning; static `high` effort on trivial turns; post-verification re-checking | **`CoD-Think` / `SoT`** domain cognitive modes + **3-Tier Effort PACE** + **`SHACK-STOP`** early exit |
| **`T_safety_tool`** | `t11` (`19` calls), `t12` (`20` calls) -> `~20–30s` serial tool + cloud review tax | Unbounded terminal stdout; blind full-file reads; serial tool calls without batching | **`EMCON-1`** bounded CLI flags + anti-blind-read (`>800` lines) + conditional 1-line `agy-fast` batching & `context7` docs lookup |
| **`T_hook` & `T_prefill`** | `t1`/`t10` cache hit `74%`; duplicate `SessionStart` maps when `agy-fast` is installed; `agents/*.md` had divergent prefixes | Overlapping workspace maps; non-identical subagent system prefixes; 5-min cold cache & `>120k–150k` image TTFT cliff | **`ipb_map.py` auto-compact** co-existence + **100% byte-identical Shared Static KV Prefix** across all 10 `agents/*.md` + **`EMCON-VISUAL`** + `180s` keepalive |
| **`T_sync` & Retry Loops** | No straggler cut-off, no early fuel warning before `BINGO`, no automated 3-error loop breaker | Centralized check-ins; stalled workers holding wave close; multi-retry error spirals | **`Auftragstaktik` (`BOUNDS`)** + **`Recon-Pull`** + **`TOT`** straggler cut-off + **`JOKER` (`85k`) -> `BINGO` (`120k`)** + **auto `WINCHESTER`** inside existing `bingo_watchdog.py` (`0` extra hook processes) |

---

## 2. 2025–2026 AI Reasoning & Agent Latency Literature

1. **Chain of Draft (`CoD`):** *Thinking Faster by Writing Less* (Xu et al., Zoom, arXiv Feb 2025) — minimalistic intermediate shorthand (`<= 5–8 words/step`) matches or exceeds verbose CoT accuracy at `7.6%–10%` of reasoning tokens.
2. **Sketch-of-Thought (`SoT`):** *Efficient LLM Reasoning with Adaptive Cognitive-Inspired Sketching* (Aytes et al., KAIST, arXiv Mar 2025) — adaptive cognitive paradigms (*Conceptual Chaining*, *Chunked Symbolism*, *Expert Lexicons*) cut thinking tokens by `76%–84%` with zero/positive accuracy delta.
3. **Token-Budget-Aware & Adaptive Effort (`TALE`, `OptimalThinkingBench`, `SpecExit`, 2025–2026):** Scales reasoning depth proportionally to task complexity and terminates decoding once verification evidence is sufficient, avoiding overthinking simple tasks.
4. **Overthinking Loops in Tool-Using Agents (arXiv Feb 2026) & Speculative Actions (2026):** Identifies recursive error-retry spirals in tool-using agents (mitigated deterministically via our `WINCHESTER` 3-consecutive-error hook breaker) and parallel prefetching (mapped to USMC `Recon-Pull` Turn-1 prefetch).
5. **KV Prefix Stability & Context Hygiene (2025–2026):** Static-first prompt layouts with shared prefixes maximize server-side KV cache reuse (`13%–80%` TTFT reduction); bounding CLI stdout and offloading images on large contexts avoid attention rot and cache-invalidation cliffs.

---

## 3. Military C2 Doctrines Added in `v0.3.4`

| Doctrine / Standard | Source | `task-force v0.3.4` Implementation |
| :--- | :--- | :--- |
| **Mission Command (*Auftragstaktik*) + `BOUNDS`** | US Army `ADP 6-0` | Explicit `INTENT` + `BOUNDS` (left/right limits) let workers solve edge cases autonomously without HQ round-trips |
| **`Recon-Pull` vs `Command-Push`** | USMC `MCDP-1 Warfighting` | Parallel Turn-1 read-only prefetch (`WARNO`) pulls execution toward discovered gaps instead of serial upfront planning |
| **`JOKER` -> `BINGO` 2-Stage Fuel Gate** | ALSA `ATP 1-02.1` | Early amber `JOKER` (`85k` tok) halts new branches before hard `BINGO` (`120k` tok) ledger flush & `/compact` |
| **`TIME ON TARGET (TOT)`** | `JP 3-09` | Wave straggler cut-off: when `N-1` units complete and 1 stalls past `TOT`, cancel/park straggler and record `UNRESOLVED` |
| **`EMCON` & `EMCON-VISUAL`** | Naval / Submarine Doctrine | Emissions control: bounded CLI stdout (`EMCON-1`) and offloading bulk/late-session images (`EMCON-VISUAL`) |
| **`BRAA` 4-Slot Target Vector** | AWACS Air Intercept | Fixed 4-slot vector `FILE:LINE | SYMBOL | FAULT | FIX` for zero-ambiguity findings and `CoD` notes |

---

## 4. Zero-Redundancy Feature Absorption Architecture

To preserve pure Python stdlib portability (`0` external runtime dependencies, `0/100` SkillSpector on `hooks/`):
- **Absorbed natively (lightweight behavioral patterns only):** Anti-blind-read (`>800` lines), `EMCON-1`/`EMCON-VISUAL`, `ipb_map` co-existence auto-compact (from `agy-fast` latency patterns); `TOT` straggler cut-off, 8–12 search budget cap, mandatory `UNRESOLVED` block (from `demolab:deep-research`); `SHACK-STOP` bounded completion exit (from Ralph Loop / verification discipline).
- **Kept strictly external & conditional (1-line PACE routing):** `ponytail`, `markitdown`, `graphify`, `agy-fast` batch MCP tools, and `context7` library docs MCP.
- **Excluded (out of scope / redundant):** Heavy external MCP servers, Playwright/visual pipelines, news aggregators, and overlapping workflow plugins.
