# Domain Pack — Long-Horizon & Multi-Wave Operations (`juliet` / `bravo` / `hotel` / HQ)

Load ONLY when task spans multi-hour deep research, `>= 10` heterogeneous sources, or multi-wave execution vulnerable to context compaction, token drift, or quota exhaustion.

## Multi-Wave Execution Protocol
1. **Wave Partitioning:** Break multi-hour work into bounded waves (`Wave 1: Discovery -> Wave 2: Deep Analysis/Quant -> Wave 3: Triangulation -> Wave 4: Synthesis & Audit`), each completing in `<= 20` turns with explicit artifact handoff.
2. **Persistent `BINGO` Ledger (`juliet` owns `findings_ledger.md`):**
   - Never keep raw multi-file evidence solely in chat history.
   - At the end of every wave (or whenever context reaches ~65% capacity -> signal `BINGO`), persist a compact structured ledger with 4 sections:
     1. `VERIFIED FACTS` (`id | claim | exact metric | source path:line or URL`)
     2. `CONTRADICTIONS & UNRESOLVED` (`id | source A vs source B | resolution status`)
     3. `COMPLETED WAVES & ARTIFACTS` (exact file paths so later waves NEVER re-read raw sources unnecessarily!)
     4. `NEXT WAVE QUEUE` (exact remaining targets + owner)
3. **Zero Re-Read Rule:** Later waves read `findings_ledger.md` FIRST; reopen raw source files ONLY to resolve a logged contradiction or verify a specific line for `hotel` IG.
4. **Model & Quota Pacing:** Keep HQ coordinator on `gemini-4-neon-high` and high-volume parallel wave workers on `gemini-helium-xhigh` (`/swarm`). On `[quota]` warning, switch waiting workers cleanly via `swarm{action:"model"}` (`gemini-helium-xhigh -> gemini-helium-high -> gemini-4-hydrogen-xhigh`) without killing conversation history.
5. **Stall & Crash Recovery:** Pair long `/swarm` ops with `monitor` (if available); checkpoint partial outputs to disk every wave so a server restart loses `<= 1` wave.
