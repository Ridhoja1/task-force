# Contributing to `task-force` (`spec-ops` C2 Doctrine)

Thank you for your interest in contributing to **`task-force`**. Contributions — including security audits, hook hardening, cross-platform CLI runners, domain packs, benchmark tasks, and documentation improvements — are welcome via Pull Request.

For full architectural orientation and AI-agent-assisted development details, also see [`HANDOFF_FOR_AI_AGENTS.md`](./HANDOFF_FOR_AI_AGENTS.md) and [`benchmarks/BENCHMARK_SPEC.md`](./benchmarks/BENCHMARK_SPEC.md).

---

## 1. Workflow & Branch Policy

1. Fork the repository (or create a feature branch if you are a collaborator) from the latest `main`:
   ```bash
   git fetch origin main
   git checkout -b fix/short-description origin/main
   ```
2. Keep changes focused, minimal, and free of unrelated edits or binaries.
3. Never push directly to `main` — branch rulesets require Pull Requests with passing CI.
4. **Git Author Attribution (Especially When Using AI Coding Assistants):** Ensure your commits carry **your verified GitHub email** (for example `<id>+<username>@users.noreply.github.com`) as the primary Git `Author` so GitHub credits your account in the repository's Contributors list. You may optionally keep a `Co-Authored-By:` trailer for AI assistance.

---

## 2. Hard Repository Invariants

Every Pull Request must preserve these invariants (enforced automatically by CI on `ubuntu-latest` and `windows-latest`):

- **LF Byte Budgets:**
  - `rules/AGENTS.md <= 1,650 B`
  - `skills/spec-ops/SKILL.md <= 3,500 B`
  - `skills/spec-ops/references/doctrine-comms.md <= 2,350 B`
  - Every `agents/*.md <= 2,150 B`
- **Agent Schema & Safety:**
  - All 10 agents (`agents/alpha.md`..`agents/juliet.md`) MUST declare `model: inherit`.
  - `agents/hotel.md` MUST remain strictly **READ-ONLY** (no `write_file` or `edit_file`).
- **Lifecycle Hooks (`hooks/` & `hooks.json`):**
  - Pure Python standard library only (`0` external dependencies), `< 100 ms` execution, toggleable via `TF_HOOKS=off` and `scripts/toggle_hooks.py`.
  - `hooks/roe_gate.py` MUST return `decision: "force_ask"` (never plain `"ask"`) and fail closed on unexpected internal errors.
  - Keep destructive regression test vectors in `scripts/test_hooks.py` (outside `hooks/`) so static security scanners (`SkillSpector`) audit only runtime hook code (`0/100 LOW SAFE`).
- **Zero Leaks & Zero Binaries:**
  - Never commit `.pyc`, `__pycache__/`, `.xlsx`, `.docx`, `.pdf`, `.env`, API keys, or local home paths. Always run Python with `python -B` (and generate Office/PDF test fixtures dynamically via `benchmarks/agentic/fixtures_gen.py`).
  - Keep LF line endings per `.gitattributes`.

---

## 3. Required Local Pre-PR Verification

Run the offline verification suite (zero LLM calls, zero API keys) before opening a PR:

```bash
python -B scripts/validate_package.py
python -B scripts/test_hooks.py
python -B scripts/toggle_hooks.py status
node benchmarks/promptfoo/selftest_metrics.js
python -B benchmarks/agentic/fixtures_gen.py --selftest
python -B benchmarks/agentic/run_ab.py --selftest
python -B benchmarks/agentic/run_marathon.py --selftest
python -B benchmarks/archive_cleanup.py --selftest
```

If Antigravity CLI (`agy`) is installed locally, also verify:

```bash
agy plugin validate --strict .
```

If you modified `skills/spec-ops/` or `hooks/`, run NVIDIA SkillSpector (when available) and confirm `0 CRITICAL`, `0 HIGH`, and `0 TP1–TP4` findings (`hooks/` must remain `0/100 LOW SAFE`).

---

## 4. Benchmark & Reporting Honesty

When proposing performance claims or adding benchmark results, follow [`benchmarks/BENCHMARK_SPEC.md`](./benchmarks/BENCHMARK_SPEC.md):
- Always report **complete task totals** without silently dropping outliers or failed runs.
- Clearly label `n=1` runs as **provisional**; release-grade speed/token claims require `--runs >= 3 --rotate` with isolated baselines and the `brief` control arm.
- Explicitly disclose what was **not** tested in your PR description (e.g., OS/shell coverage, live sessions, or external runners).

---

## 5. Reporting Bugs, Security Issues & Community Standards

- **General bugs & feature requests:** Use the structured forms under [GitHub Issues](https://github.com/Ridhoja1/task-force/issues/new/choose).
- **Security vulnerabilities (e.g., `roe-gate` bypasses or tool poisoning):** Do **not** open a public issue — follow [`SECURITY.md`](./SECURITY.md).
- **Code of Conduct:** All contributors are expected to follow [`CODE_OF_CONDUCT.md`](./CODE_OF_CONDUCT.md).
