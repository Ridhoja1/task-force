# Task Force (`task-force` v0.3) — Spec-Ops C2 Plugin

General-purpose **NATO C2 multi-agent plugin (`task-force`)** executing **Tier-1 Special Operations (`spec-ops`)** doctrine for Antigravity CLI.

- **Plugin (the unit):** `task-force` — 8 NATO phonetic specialists (`alpha` through `hotel`) + standing rules.
- **Skill (the doctrine):** `spec-ops` — invoked via `/task-force:spec-ops`.

## Billet Architecture

| Callsign | Billet | Core Mission | Lock / Authority |
| :--- | :--- | :--- | :--- |
| `alpha` | J2 ISR / Recon | Codebase/doc/web recon (`Find/Fix`), `SCOUT` lookup, citations, `graphify`/`markitdown` | Parallel |
| `bravo` | J5 Plans / Architect | Mission planning (`OPORD`), first-principles modeling, trade-offs, slice decomposition | Parallel |
| `charlie` | J4 Design / Visual | Parametric 3D CAD, drawings, or visual/brand assets (Fusion 360 / Canva / Figma MCP) | `GUI-CAD` (excl.) |
| `delta` | J4 Sim / Benchmark | Heavy compute, multiphysics FEA/CFD, convergence & profiling | `GUI-SIM` (excl.) |
| `echo` | J6 HW / Signals | Schematics, PCB/DRC, FPGA/RTL, firmware, serial/COM hardware | `GUI-HW` / `COM` |
| `foxtrot` | J6 Assault / Dev | Minimal-diff code, scripts, plots, test harnesses, CI automation | Parallel (disjoint) |
| `golf` | J3 Comms / Docs | Technical reports, IMRaD papers, READMEs, diagrams, local text hygiene | Parallel (docs) |
| `hotel` | IG / Red-Team | Independent verification gate, Murder Board, diff/security/claim audit | **STRICT READ-ONLY** |

## Tier-1 Spec-Ops Doctrine Built In

1. **Mission Command (Commander's Intent):** HQ issues Purpose + End State + ROE (`OPORD` / `FRAGO`) so operators exercise disciplined initiative without micromanagement chatter.
2. **F3EAD Operational Cycle:** `Find` -> `Fix` -> `Finish` -> `Exploit/Analyze` -> `Disseminate`.
3. **NATO ACP-125 Strict Radio + Spawn Gate:** Direct HQ execution for small tasks (`<= 3` small files / `< 150` LOC) to avoid subagent token overhead; `BLUF` on line 1, wire-terse `<= 800` chars (hard cap `1,200` chars), zero empty template ceremony, standard codes (`WILCO`, `ROGER`, `HOLD`, `BINGO`, `WINCHESTER`), and **Auto-Clarity Break-Glass** for safety, approvals, and final deliverables.
4. **PACE Fallback Plans:** Pre-defined `Primary -> Alternate -> Contingency -> Emergency` fallbacks for recon tools and model routing.
5. **ROE & Go/No-Go Gates:** Explicit release authority for irreversible actions (`git commit/push`, `gh repo create`, hardware flash, destructive deletes) and hardware locks.
6. **Murder Board & 4-Line AAR (Major Ops):** Pre-flight red-team plan review by `hotel` before expensive parallel runs, plus a 4-line post-mission *After Action Review* (`Planned / Actual / Sustain / Improve`).
7. **Flexible Model Authority:** All 8 agents default to `model: inherit` (CLI `/model`). Explicit `[model1/model2]` overrides apply when `/task-force:spec-ops` is invoked (with fail-loudly reporting outside `/swarm`).

## Install (Antigravity CLI)

```powershell
agy plugin validate /path/to/task-force
agy plugin install /path/to/task-force
```

Invoke on demand with `/task-force:spec-ops` (type `/spec` + Enter in CLI autocomplete). Optional domain packs live under `skills/spec-ops/references/domains/`.

## Version History

- **v0.1 (Alpha Prototype):** Initial multi-agent C2 prototype (`research-taskforce`) establishing NATO specialist roles and hardware locks.
- **v0.2 (Alpha Spec-Ops Baseline):** General-purpose `task-force` / `/task-force:spec-ops` F3EAD + ACP-125 rewrite. Initial live A/B benchmarks revealed subagent over-dispatch on small multi-file tasks and output bloat from verbose ASCII templates.
- **v0.3 (First Verified Release):** Added strict Subagent Spawn Gate (`<= 3` small files / `< 150` LOC run direct in HQ), compressed ACP-125 wire lexicon (`<= 800c` target, `1,200c` hard cap, `-59%` comms size), and clean isolated baseline benchmarks. Verified **100% pass rate (6/6)**, **-67% output chars**, **-10% to -12.5% completion tokens**, and **-27.3% agentic wall-clock time** vs isolated baseline — see [benchmarks/BENCHMARK_REPORT_v0.3.md](./benchmarks/BENCHMARK_REPORT_v0.3.md).

## Validation

```powershell
python -B scripts/validate_package.py
python -B skills/spec-ops/scripts/text_hygiene.py --self-test
```

## License

MIT — see `LICENSE`.
