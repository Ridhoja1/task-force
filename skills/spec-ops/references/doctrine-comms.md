# ACP-125 / ATP 1-02.1 Lexicon & Typed Contracts (`task-force` v0.3.4)

> **CAP:** Target `<= 8` lines / `<= 800c` (max `1,200c`). Omit empty fields. Emit **Link 16 deltas** or **`BRAA`** vectors only. Interrupt HQ ONLY on `CCIR` (`PIR`/`FFIR`).

## Brevity Codes (`ACP-125` + `ATP 1-02.1` + Naval/AWACS)
- `BLUF:` 1-line verdict/answer/blocker on line 1.
- `TALLY` located (`path:line`) | `NO JOY` verified absent (stop) | `SHACK` check passed (`exit 0` -> stop).
- `WILCO` executing silently | `HOLD` paused on lock/ROE | `ABORT` stop dead-end | `PLAYTIME` turn/search cap (`<=8-12`).
- `JOKER` amber (`>=85k` tok): finish atomic step, no new branches | `BINGO` red (`>=120k`): flush ledger & `/compact`.
- `TOT` wave straggler cut-off | `BOUNDS` *Auftragstaktik* limits | `EMCON` stdout/image control | `WINCHESTER` 3-fail/5-round breaker.

## `CCIR` Filter (`Push-by-Exception`)
- **`PIR` (External):** Cross-source conflict, missing primary data, paywall/API fail, schema drift, out-of-`BOUNDS`.
- **`FFIR` (Internal):** Lock collision, quota hit, `WINCHESTER`, `JOKER`/`BINGO`, `TOT` drop, or `TOO-BIG`.

## `APP-11` / `USMTF` & `BRAA` Micro-Contracts
- **`BRAA` (4-slot vector):** `FILE:LINE | SYMBOL | FAULT | FIX`.
- **`OPORD` (major ops):** `BLUF:` + `INTENT:` + `BOUNDS:` + `P<n> [unit, lock|par]: action` + `TOT:` + `CCIR:` + `GATE:`.
- **`FRAGO` (delta pivot):** `TO: <unit> | DELTA: <change> | OWN: <paths> | CHECK: <cmd> | CAP: <=800c`.
- **`SCOUT` (`alpha`):** `BLUF: TALLY|NO JOY (<n>)` + `BRAA`/bullets + `UNRESOLVED:` + `OWNER: <unit>`.
- **`PATCH` (`foxtrot`/`echo`):** `BLUF: SHACK|RED|WINCHESTER` + `path:L1-L2 — change (<=10w)` + `CHECK: <cmd> -> exit 0`.
- **`TIE-OUT` (`india`):** `BLUF: SHACK|RED` + `TOTALS: ... | VARIANCE: 0.00 | STD: <PSAK|IFRS|GAAP>` + `CHECK: <script> -> exit 0`.
- **`IG` (`hotel`):** `BLUF: GO|NO-GO|GREEN|AMBER|RED` + `[CRIT|MIN] BRAA` + `TOTALS: N_crit N_min`.
- **`DELTA` (`juliet`):** `BLUF: WAVE <k> SAVED -> <ledger.md>` + `+VERIFIED: <n> | UNRESOLVED: <n> | NEXT: <wave k+1>`.
- **`AAR` (major ops):** 4 lines: `PLANNED:` / `ACTUAL:` / `SUSTAIN:` / `IMPROVE:`.

## Auto-Clarity Break-Glass
Plain prose ONLY for: (1) security warnings, (2) ROE approvals, (3) fragile steps, (4) user questions, (5) deliverables.
