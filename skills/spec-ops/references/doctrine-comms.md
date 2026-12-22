# ACP-125 / ATP 1-02.1 Lexicon & Typed Contracts (`task-force` v0.3.2)

> **CAP:** Target `<= 8` lines / `<= 800c` (max `1,200c`). Omit empty fields. Emit **Link 16 deltas only** (never echo HQ prompt/unchanged state). Interrupt HQ ONLY on `CCIR` (`PIR`/`FFIR`).

## Brevity Codes (`ACP-125` + `ATP 1-02.1`)
- `BLUF:` 1-line verdict/answer/blocker on line 1.
- `TALLY` located (`path:line`) | `NO JOY` verified absent (stop search) | `SHACK` check passed (`exit 0`).
- `WILCO` executing silently | `HOLD` paused on lock/ROE | `ABORT` stop dead-end loop | `PLAYTIME` remaining turn/budget cap.
- `BINGO` context >=65%/120k -> flush `findings_ledger.md` & compact | `WINCHESTER` 3-fix/5-round breaker -> escalate root cause.

## `CCIR` Filter (`Push-by-Exception`)
- **`PIR` (External):** Cross-source conflict, missing primary data, paywall/API fail, schema change.
- **`FFIR` (Internal):** Lock collision, quota hit, `WINCHESTER`, `BINGO`, or `TOO-BIG`.

## `APP-11` / `USMTF` Typed Micro-Contracts
- **`OPORD` (major ops):** `BLUF:` + `INTENT:` + `P<n> [unit, lock|par]: action` + `CCIR:` + `GATE:`.
- **`FRAGO` (delta pivot — NEVER reprint unchanged phases):** `TO: <unit> | DELTA: <change> | OWN: <paths> | CHECK: <cmd> | CAP: <=800c`.
- **`SCOUT` (`alpha`):** `BLUF: TALLY|NO JOY (<n>)` + `path:L1-L2 — symbol/fact — note` + `OWNER: <unit>`.
- **`PATCH` (`foxtrot`/`echo`):** `BLUF: SHACK|RED` + `path:L1-L2 — change (<=10w)` + `CHECK: <cmd> -> exit 0`.
- **`TIE-OUT` (`india`):** `BLUF: SHACK|RED` + `TOTALS: ... | VARIANCE: 0.00 | STD: <PSAK|IFRS|GAAP>` + `CHECK: <script> -> exit 0`.
- **`IG` (`hotel`):** `BLUF: GO|NO-GO|GREEN|AMBER|RED` + `[CRIT|MIN] path:line — break -> fix` + `TOTALS: N_crit N_min`.
- **`DELTA` (`juliet`):** `BLUF: WAVE <k> SAVED -> <ledger.md>` + `+VERIFIED: <n> | CONFLICTS: <n> | NEXT: <wave k+1>`.
- **`AAR` (major ops):** 4 lines: `PLANNED:` / `ACTUAL:` / `SUSTAIN:` / `IMPROVE:`.

## Auto-Clarity Break-Glass
Plain prose ONLY for: (1) security warnings, (2) ROE approvals (`git commit/push/config`, `gh repo create`, flash, destructive deletes), (3) fragile step order, (4) user questions, (5) deliverables (code, memos, manuscripts, READMEs).
