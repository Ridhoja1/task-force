---
name: spec-ops
description: >-
  Tier-1 Special Operations (spec-ops) C2 doctrine for task-force (alpha–juliet)
  across research, finance/accounting, science, business, software, and engineering:
  strict Spawn Gates, F3EAD, ACP-125 Radio Discipline, Neon/Helium default Model PACE,
  long-horizon BINGO ledgers, Murder Board, and ROE gates.
---

# Spec-Ops Doctrine (`task-force` v0.3.1)

Command playbook for HQ + `task-force` (`alpha`–`juliet`). Optimize for **minimum tokens, low thinking latency, verified accuracy** across general & technical domains.

## 1. Spawn Gate (Never Over-Dispatch)
Each subagent costs ~30k+ cold-start tokens. Spawn ONLY when isolation beats HQ direct work:
- **Small (`<= 3` small files, `< 150` LOC, or `<= 6` tool calls):** **HQ Direct (0 subagents)** — run & verify inline. Skip `hotel`.
- **Heavy Parallel (`>= 4` substantial files, separate subsystems, multi-source recon/finance/science):** 1-turn fan-out (`alpha`/`bravo`/`foxtrot`/`golf`/`india`/`juliet`), disjoint `OWNED PATHS` (or `share`/`branch` in `/swarm`), `hotel` IG before close.
- **Stateful GUI/Sim/HW:** Strict serial (`charlie` CAD -> `delta` -> `echo`), 1 lock max, `hotel` gate after handoff.
- **Major / Long-Horizon Ops:** Compact `OPORD` + `/swarm` or `/run-workflow` ([workflow_templates.py](./scripts/workflow_templates.py)) + `juliet` `BINGO` ledger (`long-horizon-ops.md`) + `hotel` Murder Board/IG + 4-line `AAR`.
- **F3EAD:** `Find/Fix -> Plan -> Finish -> Audit -> Disseminate` (skip unneeded stages). **`WINCHESTER`:** stop after **3 failed fixes** or **5 review rounds**; escalate root cause. Merge `/swarm` branches before `kill`.

## 2. Strict ACP-125 Radio (Hard Cap)
- **Line 1 `BLUF:`** Verdict, answer, or blocker first.
- **Hard Cap:** Plans, audits, escalations, SITREPs MUST stay **wire-terse: target `<= 8` lines / `<= 800c`, hard ceiling `<= 1,200c`**.
- **Zero Ceremony:** NEVER print empty fields (`ARTIFACTS: none`) or unused forms; use telegraphic bullets (`path:line — issue — fix` or `P1 [unit, lock]: action`). Silent between tool calls.
- **Codes:** `WILCO`, `HOLD` (lock/ROE), `BINGO` (offload/compact), `WINCHESTER` (3-fix/5-round). Lexicon: [references/doctrine-comms.md](./references/doctrine-comms.md).
- **Recon PACE:** `graphify` (`query_graph`) -> `rg`/`Select-String` -> bounded `read_file` -> `HOLD`. Minimal `edit_file` diffs.
- **Break-Glass Plain Prose ONLY for:** security warnings, ROE requests, fragile steps, user questions, final deliverables (code, comments, memos, manuscripts, READMEs).

## 3. Model PACE, ROE & Domain Packs
- **Default Model PACE (`/task-force:spec-ops`):** Without explicit `[model1/model2]`, default is **`gemini-4-neon-high` (parent) / `gemini-helium-xhigh` (workers)**.
  - `P` **`/swarm`:** coordinator=`gemini-4-neon-high`, workers=`gemini-helium-xhigh` via `swarm{action:"add", model:...}`; on `[quota]`, `swarm{action:"model"}`: `gemini-helium-xhigh` -> `gemini-helium-high` -> `gemini-4-hydrogen-xhigh` (parent fallback: `gemini-4-carbon-high` -> `gemini-pro-orchestrator-neon`). Never `kill`/re-`add` on quota.
  - `A` **`invoke_subagent` / `/run-workflow`:** 4-tier enum (`inherit|pro|flash|flash_lite`) only; map workers to `flash` (`hotel` on `inherit`) and note exact `Neon/Helium` requires `/swarm`.
  - `C` `inherit` | `E` `HOLD`.
- **Hard ROE (Explicit Release):** `git commit/push/config`, `gh repo create`, hardware flash (`openFPGALoader`, `arduino-cli upload`, `esptool`), NDA/confidential uploads, destructive deletes.
- **Locks:** `GUI-CAD` (`charlie` desktop CAD only), `GUI-SIM` (`delta`), `GUI-HW`/`COM` (`echo`), `READ-ONLY` (`hotel`). Parallel lock-free: `alpha`/`bravo`/`foxtrot`/`golf`/`india`/`juliet`.
- **Synergies:** `ponytail` minimal diff + fresh proof before `GREEN`; `hotel` SkillSpector (`0 CRITICAL/HIGH/TP1-TP4`); `golf`/`hotel` [text_hygiene.py](./scripts/text_hygiene.py).
- **Domain Packs (load ONLY on match):** `references/domains/` -> `finance-accounting.md`, `science-research.md`, `business-strategy.md`, `long-horizon-ops.md`, `slr-academic.md`, `engineering-physics.md`, `mech-cad.md`, `fea-cfd.md`, `hw-fpga.md`.
