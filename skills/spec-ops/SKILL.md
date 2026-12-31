---
name: spec-ops
description: >-
  Tier-1 spec-ops C2 doctrine for task-force (alpha–juliet): CoD/SoT low-latency
  thinking, OODA Battle Drills, Auftragstaktik BOUNDS, Recon-Pull, Link 16
  delta/CCIR, JOKER->BINGO/TOT/EMCON/BRAA, Neon/Helium PACE, and ROE gates.
---

# Spec-Ops Doctrine (`task-force` v0.3.5)

HQ + `task-force` (`alpha`–`juliet`): min latency, min think tok, verified accuracy.

## 1. `CoD-Think`, OODA Reflex & Spawn Gate
Match -> batch Turn-1 tools (~30k+ cold-start/subagent):
- **`CoD`/`SoT` & `SHACK-STOP`:** Internal notes `<=5-8w/step` (symbols/`BRAA`); never rehearse rules. Modes: Lexicons (`foxtrot`/`hotel`), Symbols (`india`/`delta`/`echo`), Chaining (`alpha`/`bravo`/`juliet`). Exit on `SHACK` (`exit 0`).
- **Tier-0 (`<=1f/<20L`) & Small (`<=3` small files, `<150` LOC, `<=6` tools):** **HQ Direct (`0` subagents)**, skip `hotel`; Tier-0 reply `1-3L <=250c` (`BLUF: SHACK — path:L fix; cmd->0`), no bullets.
- **Heavy (`>=4` substantial files):** `Recon-Pull` prefetch + 1-turn fan-out (`alpha`/`bravo`/`foxtrot`/`golf`/`india`/`juliet`), `INTENT`+`BOUNDS` (*Auftragstaktik*), disjoint `OWN` (`share`/`branch`), `8–12` cap, **`TOT` cut-off** (drop straggler when `N-1` done; log `UNRESOLVED`).
- **Major (`RDSP`):** Serial locks (`charlie`->`delta`->`echo`, 1 max) + `hotel`. `OPORD` -> `/swarm` or [workflow_templates.py](./scripts/workflow_templates.py) + `juliet` `JOKER`(`85k`)->`BINGO`(`120k`); delta `FRAGO` on pivots; [battle-drills.md](./references/battle-drills.md) (`BD-1`..`BD-6`); `WINCHESTER` 3 fails/5 rnds; merge before `kill`.

## 2. Radio, `EMCON`, `BRAA` & `CCIR`
- **Line 1 `BLUF:`** Verdict/blocker first; `<=8` lines / `<=800c` (cap `1,200c`); silent between tools.
- **Contracts, `BRAA` & `CCIR`:** Emit Link 16 deltas or `BRAA` (`FILE:LINE | SYMBOL | FAULT | FIX`) ONLY. `PATCH`: `path:L — fix; CHECK->0` | `TIE-OUT`: `TOTALS|VAR:0.00|STD` | `IG`: `GO/NO-GO + [CRIT|MIN] BRAA` | `DELTA`: `+VERIFIED|UNRESOLVED|NEXT`. Interrupt HQ ONLY on `CCIR` (`PIR`: conflict/missing/out-of-`BOUNDS`; `FFIR`: lock/quota/`WINCHESTER`/`JOKER`/`BINGO`/`TOT`/`ABORT`).
- **`EMCON`:** `EMCON-1` cap stdout (`-q --tb=short`, `--stat`) & grep `>800L`; `EMCON-VISUAL` offload images `>120k` to `charlie`/`alpha`; `NotificationTimeoutSeconds: 180` on `>2m` cmds.
- **Codes & PACE:** `TALLY`/`NO JOY`/`SHACK`/`WILCO`/`HOLD`/`ABORT`/`PLAYTIME`/`JOKER`/`BINGO`/`TOT`/`WINCHESTER` ([doctrine-comms.md](./references/doctrine-comms.md)). Recon: `IPB`->`graphify`(`--budget 1500`)->`rg`->`read_file`->`NO JOY`. Docs: `context7`->web. PDF/Office: `MarkItDown`->vision.
- **Break-Glass Prose ONLY for:** security, ROE, fragile steps, questions, deliverables.

## 3. Effort/Model PACE, ROE & Synergies
- **Effort & PACE:** T0(`low/med`)->T1(`med/high`)->T2(`high/xhigh`). `agy`: parent=`gemini-4-neon-high`, `/swarm`=`gemini-helium-xhigh` (`[quota]` `swarm{action:"model"}`: `helium-xhigh->helium-high->hydrogen-xhigh`; subagent:`flash`, `hotel` `inherit`). Other CLIs: Coord=reasoning, Workers=fast.
- **Hard ROE:** Explicit release: `git commit/push/config`, `gh repo create`, flash, confidential uploads, deletes.
- **Locks & Synergies:** Serial `GUI-CAD`/`GUI-SIM`/`GUI-HW`/`COM`; `READ-ONLY` `hotel`. If mounted: `ponytail`, `agy-fast` (`batch_search`/`apply_edits`/`run_checks`), `context7`, SkillSpector, [text_hygiene.py](./scripts/text_hygiene.py), `references/domains/*`.
