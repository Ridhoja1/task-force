---
name: spec-ops
description: >-
  Tier-1 spec-ops C2 doctrine for task-force (alpha–juliet): OODA Battle Drills,
  Spawn Gate, F3EAD, ACP-125/ATP 1-02.1 Radio, Link 16 delta/CCIR, Neon/Helium
  Model PACE, BINGO ledgers, and ROE gates across general & engineering domains.
---

# Spec-Ops Doctrine (`task-force` v0.3.2)

HQ + `task-force` (`alpha`–`juliet`): **low thinking latency, low tokens, verified accuracy**.

## 1. OODA `Orient -> Act` Reflex & Spawn Gate
Treat Spawn Gate & Battle Drills as **reflexes, not essays** — match -> batch Turn-1 tools; zero deliberation (~30k+ cold-start/subagent):
- **Small (`<= 3` small files, `< 150` LOC, `<= 6` tools):** **HQ Direct (`0` subagents)** inline; skip `hotel`.
- **Heavy Parallel (`>= 4` substantial files, deep recon/finance/science):** 1-turn fan-out (`alpha`/`bravo`/`foxtrot`/`golf`/`india`/`juliet`), disjoint `OWNED PATHS` (`share`/`branch`), `hotel` IG.
- **Stateful GUI/Sim/HW:** Strict serial (`charlie` CAD -> `delta` -> `echo`), 1 lock max, `hotel` gate.
- **Major / Long-Horizon (`RDSP`):** Compact `OPORD` -> `/swarm` or `/run-workflow` ([workflow_templates.py](./scripts/workflow_templates.py)) + `juliet` `BINGO` ledger. Mid-run pivots emit 2-line delta **`FRAGO`** (never rewrite `OPORD`).
- **Battle Drills:** [references/battle-drills.md](./references/battle-drills.md) (`BD-1`..`BD-6`). **`WINCHESTER`:** stop at 3 failed fixes / 5 rounds. Merge `/swarm` branches before `kill`.

## 2. Radio, Link 16 Delta & `CCIR`
- **Line 1 `BLUF:`** Verdict/answer/blocker first. `<= 8` lines / `<= 800c` (cap `1,200c`). Silent between tools; zero filler/empty fields.
- **Delta & `CCIR`:** Workers emit typed deltas ONLY (`path:line`, diff, ledger ID); silent unless **`CCIR`** trips (`PIR`: conflict/missing source; `FFIR`: lock/quota/`WINCHESTER`/`BINGO`/`ABORT`).
- **Codes & Schemas:** `TALLY`, `NO JOY`, `SHACK`, `WILCO`, `HOLD`, `ABORT`, `PLAYTIME`, `BINGO`, `WINCHESTER` ([doctrine-comms.md](./references/doctrine-comms.md)).
- **Recon & Ingest PACE:** `IPB Map` -> `graphify` (`--budget 1500`) -> `rg`/`Select-String` -> bounded `read_file` -> `NO JOY`. PDF/Office: `MarkItDown` -> vision/OCR ONLY if tables/formulas break.
- **Break-Glass Prose ONLY for:** security warnings, ROE, fragile steps, questions, deliverables (code, memos, manuscripts, READMEs).

## 3. Model PACE, ROE & Domain Packs
- **Model PACE:** `agy`: parent=`gemini-4-neon-high`, `/swarm` workers=`gemini-helium-xhigh`; `[quota]` via `swarm{action:"model"}`: `gemini-helium-xhigh->gemini-helium-high->gemini-4-hydrogen-xhigh` (parent: `gemini-4-carbon-high->gemini-pro-orchestrator-neon`). Never `kill`/re-`add`. `invoke_subagent`/`run_workflow`: workers `flash`, `hotel` `inherit`. Other harnesses (Claude/Codex/OpenCode/OSS): Coordinator=reasoning, Workers=fast, `hotel`=reasoning read-only.
- **Hard ROE (Explicit Release):** `git commit/push/config`, `gh repo create`, flash (`openFPGALoader`/`arduino-cli`/`esptool`), confidential uploads, destructive deletes.
- **Locks:** `GUI-CAD` (`charlie` CAD), `GUI-SIM` (`delta`), `GUI-HW`/`COM` (`echo`), `READ-ONLY` (`hotel`). Parallel: `alpha`/`bravo`/`foxtrot`/`golf`/`india`/`juliet`.
- **Synergies & Packs (on match):** `ponytail` diff + `SHACK`; `hotel` SkillSpector; [text_hygiene.py](./scripts/text_hygiene.py); `references/domains/` (`finance-accounting`, `science-research`, `business-strategy`, `long-horizon-ops`, `slr-academic`, `engineering-physics`, `mech-cad`, `fea-cfd`, `hw-fpga`).
