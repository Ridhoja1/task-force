# Spec-Ops Doctrine: OPORD, FRAGO, ACP-125 SITREP, Murder Board & AAR

## 1. ACP-125 Brevity Codes (AI Operations)

| Code | Meaning in `task-force` | Required Action |
| :--- | :--- | :--- |
| `BLUF` | Bottom Line Up Front | Always place verdict, answer, or blocker on line 1. |
| `WILCO` | Understood and executing | Start execution silently; no filler prose. |
| `ROGER` | Received and logged | Acknowledge receipt when no action is needed. |
| `HOLD` | Blocked on lock or ROE approval | Pause immediately; state exact release needed from HQ/user. |
| `BINGO` | Context/token budget near limit | Offload verbose output to file and trigger `/compact` or handoff. |
| `WINCHESTER` | Retry budget exhausted (3 fixes / 5 review rounds) | Stop looping; escalate root-cause diagnosis to HQ. |

## 2. Compact SMEAC `OPORD` (Major Multi-Phase Missions Only)

```text
OPORD [<MISSION-NAME>]
1. SITUATION: <verified baseline state, repo/workspace facts, key constraints>
2. MISSION (Commander's Intent):
   - PURPOSE: <why this matters>
   - END STATE: <verifiable done condition>
3. EXECUTION: <parallel slices + serial lock chain + Go/No-Go criteria>
4. ADMIN/LOGISTICS: <owned paths, locks, workspace mode, domain packs, PACE fallback>
5. COMMAND/SIGNAL: <model authority, SITREP <= 1,500 chars, WINCHESTER/BINGO rules, ROE>
```

## 3. `FRAGO` Briefing Template (HQ -> Unit)

```text
FRAGO TO: <CALLSIGN> (<BILLET>)
INTENT: <Purpose + verifiable End State (1-2 lines)>
OWNED PATHS: <exact writable paths, or NONE (READ-ONLY)>
DO NOT TOUCH: <paths owned by HQ or parallel siblings>
LOCKS: <NONE | GUI-CAD | GUI-SIM | GUI-HW | COMx | READ-ONLY>
PACE / DOMAIN: <domain pack path or none; fallback rule>
ROE: <hard boundaries; no git commit/push, gh repo create, flash, or destructive delete w/o release>
VERIFICATION: <exact command required before GREEN>
REPORT: BLUF + SITREP <= 1,500 chars; path:line pointers; silent between routine calls.
```

## 4. Standard `SITREP` Contract (Unit -> HQ)

```text
SITREP [<CALLSIGN>]
BLUF: <1-line outcome or blocker>
STATUS: GREEN | AMBER (HOLD) | RED (WINCHESTER/BLOCK)
ARTIFACTS:
- <path> (<created|modified|verified>, <key metric/size>)
KEY_FINDINGS:
- <path:line — symbol/metric — concise verified fact>
VERIFICATION_EVIDENCE:
- `<exact command>` -> exit <code> (<1-line summary>)
SKIPPED_OR_RISK: <what was not checked + residual risk>
NEXT_OR_HOLD: <none | lock released | exact release/approval needed>
```

## 5. `SCOUT` Fast-Recon Contract (`alpha` / `hotel` read-only)

```text
SCOUT [<CALLSIGN>]
BLUF: <1-line answer to target question>
HITS:
- <path:START-END> — <symbol> — <why it matches (<= 12 words)>
NEXT: <recommended owner callsign or exact file to edit>
```

## 6. `HOTEL` Murder Board & IG Audit Contracts

### Pre-Flight Murder Board (Before Major Multi-Phase Ops)
```text
MURDER BOARD [HOTEL]
BLUF: GO | CONDITIONAL GO | NO-GO
CRITICAL_FLAWS:
1. <single point of failure, lock collision, or missing Go/No-Go check> -> Fix: <adjustment>
MISSING_CONTINGENCIES: <PACE gap or rollback omission>
```

### Post-Execution IG Audit
```text
SITREP [HOTEL — IG AUDIT]
BLUF: <1-line binding verdict>
STATUS: GREEN (PASS) | AMBER (MINOR FIX) | RED (BLOCK)
SCOPE_AUDITED:
- <exact files, diffs, or commands inspected>
FINDINGS (CRITICAL -> MINOR -> NOTE; "No case, no finding"):
1. [CRITICAL|MINOR|NOTE] <file:line> — <what breaks>. Fix: <action for owner>.
VERIFICATION_EVIDENCE:
- `<read-only audit command>` -> exit <code> (<counts/metrics>)
```

## 7. 4-Line Hotwash `AAR` (After Major Milestones)

```text
AAR [<MISSION-NAME>]
PLANNED: <Commander's Intent / target end state>
ACTUAL: <verified result + key metrics>
SUSTAIN: <what worked fast and cleanly>
IMPROVE: <1-2 concrete fixes -> feed to /learn or # shortcut: ledger>
```

## 8. Auto-Clarity Break-Glass Matrix

Drop terse radio shorthand and write full, unambiguous plain prose whenever:
1. Issuing a security warning or vulnerability finding.
2. Requesting ROE approval for irreversible actions (`git commit/push/config`, `gh repo create`, hardware flash, destructive deletion).
3. Giving multi-step procedures where fragments could scramble step order.
4. Asking the user a question or laying out decision options.
5. Writing persisted deliverables: source code, comments, commit messages, manuscripts, READMEs, or Notion pages.
