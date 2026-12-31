# Playbook 03: Heavy Multi-Wave Literature Synthesis (`/swarm`)

## Scenario
Synthesize 20+ peer-reviewed papers (2020+ IEEE/ScienceDirect/arXiv) with cross-paper contradictions, persistent `findings_ledger.md` checkpointing, and `TOT` straggler cut-off.

### Prompt
```text
/task-force:spec-ops [gemini-4-neon-high/gemini-helium-xhigh] /swarm Synthesize all papers in corpus/ (2020+ only), resolve conflicting latency claims, and maintain findings_ledger.md across waves.
```

### Expected C2 Behavior
1. **`SessionStart` (`ipb-map`):** Detects `>=4` files and `>=15 KB` (`substantial -> parallel eligible`), unlocking `/swarm` fan-out.
2. **`Auftragstaktik` (`OPORD` + `BOUNDS` + `TOT`):**
   - `alpha` (`SCOUT`): extracts metadata, DOIs, and verified numeric claims under `PLAYTIME <= 8-12` searches.
   - `juliet` (`DELTA`): triangulates contradictions and flushes verified rows into `findings_ledger.md` before `JOKER` (`85k`) -> `BINGO` (`120k`).
   - `TOT` Cut-Off: if `N-1` workers finish and one stalls past `TOT`, HQ drops the straggler, logs `UNRESOLVED`, and advances.
   - `golf`: renders the final Break-Glass clean academic prose report from verified ledger rows only.
3. **Expected Wave Handoff (`DELTA` Contract):**
```text
BLUF: WAVE 1 SAVED -> findings_ledger.md (18 papers indexed, 2 pre-2020 excluded).
+VERIFIED: 16 | UNRESOLVED: 2 (contradiction on Paper-07 vs Paper-14 p95 latency) | NEXT: wave 2 primary-table check
```
