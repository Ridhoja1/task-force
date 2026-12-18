# ACP-125 Wire Lexicon (`task-force` v0.3.1)

> **HARD CEILING:** Target `<= 8` lines / `<= 800 chars` (absolute max `1,200 chars`). Omit empty fields. NEVER echo unused headers, blank fields, or ceremony.

## Brevity Codes
- `BLUF:` 1-line verdict/answer/blocker on line 1.
- `WILCO` executing silently | `ROGER` logged | `HOLD` paused on lock/ROE release.
- `BINGO` context high -> offload state to `juliet` ledger file and compact | `WINCHESTER` 3-fix/5-round breaker hit -> escalate root cause.

## Wire Formats (Use Shortest Applicable; Omit Empty Keys)
- **Plan (`OPORD` — major ops only):** `BLUF:` + 1-line `INTENT` + bullets `P<n> [<units>, <lock|parallel>]: <action>` + `GATE: <check>`.
- **Dispatch (`FRAGO` — subagent only):** `TO: <unit> | INTENT: <end state> | OWN: <paths> | LOCK: <lock> | CHECK: <cmd> | CAP: <=800c`.
- **Report (`SITREP`):** `BLUF:` + `STATUS: GREEN|AMBER|RED` + bullets (`path:line — fact/fix`, `cmd -> exit 0`) + `HOLD:` (only if blocked).
- **Recon (`SCOUT`):** `BLUF:` + bullets `path:L1-L2 — symbol — why` + `OWNER: <unit>`.
- **Ledger (`BINGO` — long-horizon wave handoff):** `BLUF: WAVE <k> SAVED -> <ledger.md>` + `VERIFIED: <n>` + `CONFLICTS: <n>` + `NEXT: <wave k+1>`.
- **Audit (`IG` / `MURDER BOARD`):** `BLUF: GO|NO-GO|GREEN|AMBER|RED` + numbered `[CRIT|MIN] path:line — break -> fix` ("No case, no finding").
- **Hotwash (`AAR` — major ops only):** 4 lines: `PLANNED:` / `ACTUAL:` / `SUSTAIN:` / `IMPROVE:`.

## Auto-Clarity Break-Glass
Switch to clean plain prose ONLY for: (1) security warnings, (2) ROE release requests (`git commit/push/config`, `gh repo create`, hardware flash, destructive deletes), (3) fragile step order, (4) user questions, (5) final deliverables (code, comments, memos, manuscripts, READMEs).
