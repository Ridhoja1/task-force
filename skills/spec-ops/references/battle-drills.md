# Battle Drills (`FM 3-21.8` / OODA `Orient -> Act` + `CoD-Think` — `task-force` v0.3.4)

Load ONLY when coordinating multi-step operations. Execute matched drill immediately with batched Turn-1 tool calls — telegraphic `CoD` internal notes (`<=5-8w/step`), zero `MDMP` deliberation over skipped paths, and **`SHACK-STOP`** immediately on `exit 0`.

## BD-1: Surgical Code Fix (`<= 3` files, `< 150` LOC) — *SoT: Expert Lexicons*
1. **Turn 1 (`Recon-Pull` Parallel):** Read target file(s) (`<=800` lines; grep/outline first if larger) + grep all callers in ONE batch (or `agy-fast` `batch_search` if mounted). Library APIs: check `context7` if mounted.
2. **Turn 2:** Apply minimal `edit_file` diff (Ponytail: reuse codebase -> stdlib -> dep; `apply_edits` if `>=2` files & `agy-fast` mounted) + 1 small assert/test.
3. **Turn 3 (`EMCON-1` + `SHACK-STOP`):** Run compact test (`pytest -q --tb=short` -> `exit 0` -> `SHACK`); stop reasoning immediately and emit `PATCH` `BLUF:`. Zero subagents; skip `hotel`.

## BD-2: Strict Read-Only Audit (`hotel` / HQ Direct) — *SoT: Expert Lexicons*
1. **Turn 1 (`Recon-Pull`):** Bounded `read_file` on target(s) (or `MarkItDown` for binary docs); zero file mutations. Use `low/med` effort on single-file deterministic scans.
2. **Turn 2 (`SHACK-STOP`):** Emit `IG` contract using 4-slot `BRAA` (`[CRIT|MIN] FILE:LINE | SYMBOL | FAULT | FIX`) + `TOTALS`. Stop immediately; zero essays.

## BD-3: Heavy Parallel Fan-Out (`>= 4` substantial disjoint files/streams) — *Auftragstaktik + TOT*
1. **Turn 1 (`WARNO` + Fan-Out):** Issue compact `OPORD` with explicit **`INTENT` + `BOUNDS` + `TOT`** and spawn lock-free units (`alpha`/`foxtrot`/`india`/`juliet`) in ONE parallel turn (`OWNED PATHS` disjoint; `/swarm` workers on `gemini-helium-xhigh`; cap worker web searches at `8–12`).
2. **Wave Close (`TOT` Straggler Cut-Off):** Workers act autonomously inside `BOUNDS` and return typed deltas only (`<=800c`). If `N-1` finish and 1 straggler stalls past `TOT`, cancel/park straggler and log gap in `UNRESOLVED`. Run `hotel` read-only IG on merged output -> `SHACK` -> `BLUF:`.

## BD-4: Accounting & Quantitative Tie-Out (`india` / HQ Direct) — *SoT: Chunked Symbolism*
1. **Turn 1 (Parallel):** Read all ledger/invoice/TB files in ONE batch (zero source edits). Keep scratchpad purely symbolic (`DR = CR`, exact `Decimal`).
2. **Turn 2:** Run ONE deterministic Python `decimal.Decimal` script verifying `Debits == Credits` & `variance == 0.00` (`SHACK`), writing `tie_out.json` + report.
3. **Turn 3 (`SHACK-STOP`):** Verify output schema & source integrity -> emit `TIE-OUT` `BLUF:` immediately.

## BD-5: Multi-Wave Long-Horizon Research (`juliet` + `JOKER` -> `BINGO`) — *SoT: Conceptual Chaining*
1. **Wave `k`:** Ingest ONLY wave `k` shard + existing `findings_ledger.md` (NEVER re-read completed wave shards). Keep `EMCON-VISUAL` active (delegate bulk/late images) and set `NotificationTimeoutSeconds: 180` on finite `>2–3m` commands.
2. **2-Stage Fuel Gate:**
   - **`JOKER` (`>=85k` tok):** Finish current atomic unit, stop opening new exploration branches, prepare ledger delta.
   - **`BINGO` (`>=120k` tok):** Persist 4-section `findings_ledger.md` (`VERIFIED`, `CONTRADICTIONS & UNRESOLVED`, `COMPLETED`, `NEXT`), emit `DELTA` `BLUF:`, and `/compact`.

## BD-6: Quota, Lock, or `WINCHESTER` Recovery
- **`[quota]` on `/swarm`:** `swarm{action:"model"}` (`gemini-helium-xhigh -> gemini-helium-high -> gemini-4-hydrogen-xhigh`); NEVER `kill`/re-`add`.
- **Lock conflict:** Signal `HOLD`; queue behind active `GUI-CAD`/`GUI-SIM`/`GUI-HW`/`COM` owner.
- **3 consecutive tool errors / 5 review rounds:** Signal `WINCHESTER` (`ABORT` current retry loop) + 3-line `BRAA` root-cause escalation (`FFIR`).
