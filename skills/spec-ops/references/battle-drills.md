# Battle Drills (`FM 3-21.8` / OODA `Orient -> Act` Reflexes — `task-force` v0.3.2)

Load ONLY when coordinating multi-step operations. Execute matched drill immediately with batched Turn-1 tool calls — zero `MDMP` deliberation over skipped paths.

## BD-1: Surgical Code Fix (`<= 3` files, `< 150` LOC)
1. **Turn 1 (Parallel):** Read target file(s) + grep all callers (`rg`/`Select-String`) in one batch.
2. **Turn 2:** Apply minimal `edit_file` diff (Ponytail: reuse codebase -> stdlib -> dep) + 1 small assert/test.
3. **Turn 3:** Run test (`exit 0` -> `SHACK`); emit `PATCH` `BLUF:`. Zero subagents; skip `hotel`.

## BD-2: Strict Read-Only Audit (`hotel` / HQ Direct)
1. **Turn 1:** Bounded `read_file` on target(s) (or `MarkItDown` for binary docs); zero file mutations.
2. **Turn 2:** Emit `IG` contract (`BLUF: GREEN|AMBER|RED` + `[CRIT|MIN] path:line — break -> fix` + `TOTALS`). Stop; zero essays.

## BD-3: Heavy Parallel Fan-Out (`>= 4` substantial disjoint files/streams)
1. **Turn 1:** Issue compact `OPORD` + spawn lock-free units (`alpha`/`foxtrot`/`india`/`juliet`) in ONE parallel turn (`OWNED PATHS` disjoint; `/swarm` workers on `gemini-helium-xhigh`).
2. **Wave Close:** Units return typed deltas only (`<= 800c`). HQ runs `hotel` read-only IG on merged output -> `SHACK` -> `BLUF:`.

## BD-4: Accounting & Quantitative Tie-Out (`india` / HQ Direct)
1. **Turn 1 (Parallel):** Read all ledger/invoice/TB files in ONE batch (zero source edits).
2. **Turn 2:** Run 1 deterministic Python `decimal.Decimal` script verifying `Debits == Credits` & `variance == 0.00` (`SHACK`), writing `tie_out.json` + report.
3. **Turn 3:** Verify output schema & source integrity -> emit `TIE-OUT` `BLUF:`.

## BD-5: Multi-Wave Long-Horizon Research (`juliet` + `BINGO`)
1. **Wave `k`:** Ingest ONLY wave `k` shard + existing `findings_ledger.md` (NEVER re-read completed wave shards).
2. **Checkpoint (`BINGO` at `>= 65%` / `120k` tok):** Persist 4-section `findings_ledger.md` (`VERIFIED`, `CONTRADICTIONS`, `COMPLETED`, `NEXT`) and emit `DELTA` `BLUF:`.

## BD-6: Quota, Lock, or 3-Fail Recovery
- **`[quota]` on `/swarm`:** `swarm{action:"model"}` (`gemini-helium-xhigh -> gemini-helium-high -> gemini-4-hydrogen-xhigh`); NEVER `kill`/re-`add`.
- **Lock conflict:** Signal `HOLD`; queue behind active `GUI-CAD`/`GUI-SIM`/`GUI-HW`/`COM` owner.
- **3 failed fixes / 5 review rounds:** Signal `WINCHESTER` (`ABORT` current loop) + 3-line root-cause escalation.
