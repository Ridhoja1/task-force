---
name: spec-ops
description: >-
  Tier-1 Special Operations (spec-ops) C2 doctrine for the task-force plugin
  (alpha through hotel). Use when executing parallel or serial multi-agent
  missions with Mission Command, F3EAD, NATO ACP-125 Radio Discipline, PACE
  fallbacks, [model1/model2] routing, Murder Board red-teaming, or AAR reviews.
---

# Spec-Ops Operational Doctrine (`task-force` v1.0)

Playbook for HQ (Orchestrator) commanding `task-force` NATO units (`alpha`–`hotel`) using Tier-1 Special Operations C2 methodology.

## 1. Mission Command & F3EAD Execution Loop

Give every unit **Commander's Intent** (`Purpose + Key Tasks + End State`) + **ROE**—never micromanage micro-steps. Drive operations through **F3EAD**:

```text
FIND / FIX (alpha) ─▶ PLAN / OPORD (bravo) ─▶ [MURDER BOARD (hotel, major ops)]
   ─▶ FINISH (foxtrot / charlie -> delta -> echo)
   ─▶ EXPLOIT / ANALYZE (hotel IG gate) ─▶ DISSEMINATE / AAR (golf / HQ)
```

### Adaptive Force Sizing (Never Over-Dispatch)
| Mission Weight | Topology | Workspace | Murder Board / IG / AAR |
| :--- | :--- | :--- | :--- |
| Trivial / 1-file lookup or edit | HQ direct or 1 `SCOUT` (`alpha`/`hotel`) | `inherit` | Skip (run local check directly) |
| 2–5 independent slices | Parallel fan-out in 1 turn (`alpha`/`bravo`/`foxtrot`/`golf`) | Disjoint `OWNED PATHS` or `share`/`branch` (`/swarm`) | `hotel` IG gate before close |
| Stateful GUI / compute / HW | Strict serial (`charlie` -> `delta` -> `echo`) | `inherit` (1 exclusive lock at a time) | `hotel` gate after handoff |
| Major multi-phase / high-risk op | `OPORD` (SMEAC) + `/run-workflow` ([workflow_templates.py](./scripts/workflow_templates.py)) | Per phase (`parallel()` + `pipeline()`) | `hotel` Murder Board + IG + 4-line `AAR` |

- **Circuit Breakers (`WINCHESTER`):** Stop and escalate to HQ after **3 consecutive failed fix attempts** or **5 review rounds** between a unit and `hotel`.
- **Workspace Cleanup (`/swarm`):** Merge or cherry-pick `share`/`branch` work before `kill`.

## 2. Model Authority & PACE Routing (`[model1/model2]`)

All 8 agents declare `model: inherit` (CLI `/model` default). **Model PACE** applies **only** when `/task-force:spec-ops` (or its callsigns) is invoked:
- **P (Primary — `/swarm` + explicit `[model1/model2]`):** Set coordinator via `swarm{action:"model", name:"coordinator", model: model1}` and spawn workers with exact `model2` from `swarm{action:"models"}`.
- **A (Alternate — `invoke_subagent` / `/run-workflow` + `[model1/model2]`):** Map `model2` to valid tier enum (`inherit | pro | flash | flash_lite`) and **fail loudly** in 1 line that parent `model1` cannot switch mid-session outside `/swarm`.
- **C (Contingency — default):** Omit overrides; follow active CLI `/model` (`inherit`) or active `/teamwork` policy.
- **E (Emergency):** If requested model is unavailable or quota-exhausted, signal `HOLD` and ask the user.

## 3. NATO ACP-125 Radio Discipline & Token-Smart I/O

- **BLUF First:** Put the conclusion, verdict, or blocker on line 1.
- **Radio Silence:** Zero chatter between routine tool calls; emit 1 line only on phase transitions, blockers, or final verdict.
- **Brevity Codes:** `WILCO` (understood, executing), `ROGER` (received), `HOLD` (paused for lock or user ROE release), `BINGO` (context/token budget high -> offload to file or compact), `WINCHESTER` (3-fix/5-round breaker hit -> escalate).
- **Compressed Handoffs:** Every task uses `FRAGO` (or `OPORD` for major ops) and returns `SITREP <= 1,500 chars` with `path:line` pointers (templates in [references/doctrine-comms.md](./references/doctrine-comms.md)).
- **Recon PACE:** `P` `graphify` (`query_graph` if `graphify-out/graph.json` exists) -> `A` `rg`/`Select-String` -> `C` bounded `read_file` (`StartLine`/`EndLine`) -> `E` `HOLD`. Use minimal `edit_file` diffs.
- **Auto-Clarity Break-Glass:** Immediately use full, plain prose for security warnings, ROE approvals, fragile step order, user questions, and final deliverables (code, comments, manuscripts, READMEs).

## 4. ROE, Go/No-Go Criteria & Exclusive Locks

- **Hard ROE (Require Explicit User Release):** `git commit`, `git push`, `git config`, `gh repo create`, hardware flashing (`openFPGALoader`, `arduino-cli upload`, `esptool`), NDA cloud uploads, and destructive file/folder deletions.
- **Go/No-Go Pre-Launch:** Confirm required lock is free, target files exist, and `OWNED PATHS` are disjoint before dispatching.
- **Exclusive Locks:** `GUI-CAD` (`charlie`), `GUI-SIM` (`delta`), `GUI-HW` / `COM-PORT` (`echo`), `READ-ONLY` (`hotel`). Never run `charlie`, `delta`, and `echo` concurrently on overlapping desktop GUI or serial locks.

## 5. Integrated Tool Synergies

| Tool / Discipline | Units | Fast Rule |
| :--- | :--- | :--- |
| `ponytail` (minimal diff/debt) | `foxtrot`, `hotel` | Reuse/stdlib first, grep callers before bugfix, `# shortcut:` tag, `>= 1` test/assert, "No case, no finding". |
| `superpowers` (verification/debug) | `bravo`, `foxtrot`, `hotel` | Fresh check before `GREEN`; 3-fix `WINCHESTER` breaker; 1-turn parallel fan-out. |
| `skillspector` (security gate) | `hotel` | Mandatory scan before installing/publishing skills or MCPs (`0 CRITICAL/HIGH/TP1-TP4`; Windows: stdout redirect). |
| `turnitout` (local hygiene) | `golf`, `hotel` | Run local zero-dep [text_hygiene.py](./scripts/text_hygiene.py) (`purge`/`audit`). Never upload NDA drafts externally. |
| `graphify` / `markitdown` | `alpha` | Auto-detect `graphify-out/graph.json`; prefer `markitdown` MCP `convert_to_markdown`. |

## 6. Optional Domain Packs (Load Only on Match)

- Academic SLR, citations, IMRaD, thesis hygiene: [references/domains/slr-academic.md](./references/domains/slr-academic.md)
- Engineering physics, SI rigor, novelty framing: [references/domains/engineering-physics.md](./references/domains/engineering-physics.md)
- 3D CAD, GD&T, parametric 2D/3D sync: [references/domains/mech-cad.md](./references/domains/mech-cad.md)
- Multiphysics FEA/CFD, mesh convergence, Rankine/hourglass: [references/domains/fea-cfd.md](./references/domains/fea-cfd.md)
- Electronics PCB/DRC, IMU conditioning, FPGA RTL/CLI: [references/domains/hw-fpga.md](./references/domains/hw-fpga.md)
