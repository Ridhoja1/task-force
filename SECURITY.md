# Security Policy

## Supported Versions

Only the latest `v0.3.x` release line on `main` receives security fixes:

| Version | Supported |
| :--- | :---: |
| `v0.3.3` *(current)* | Yes |
| `< v0.3.3` | No |

---

## Reporting a Vulnerability

**Please do not report security vulnerabilities through public GitHub issues, discussions, or Pull Requests.**

Report vulnerabilities privately using GitHub's built-in **Private Vulnerability Reporting**:

- **[Report a vulnerability via GitHub Security Advisories](https://github.com/Ridhoja1/task-force/security/advisories/new)**

Please include:
1. Affected file(s) and version/commit SHA.
2. Minimal reproduction command, hook stdin JSON payload, or prompt/tool input.
3. Expected guardrail behavior vs. observed bypass or leak.
4. Any suggested remediation or regression test case.

Maintainers aim to acknowledge private reports within **72 hours** and coordinate disclosure once a fix and regression test are merged.

---

## Security Scope & Threat Model

### In Scope
- **`hooks/roe_gate.py` bypasses or regressions:** Commands matching irreversible Rules of Engagement actions (`git commit/push/config/reset --hard/clean -f`, `gh repo create/delete`, hardware flashers, recursive force-deletes, or `manage_task` stdin) that evade `decision: "force_ask"`, fail open on error, or trigger ReDoS exceeding the `5 s` hook timeout.
- **Indirect prompt injection via hooks:** Untrusted filenames, paths, or workspace artifacts injected into `SessionStart` / `PreInvocation` system messages (`hooks/ipb_map.py`, `hooks/bingo_watchdog.py`).
- **Agent privilege escalation:** Unauthorized file-mutation tools granted to read-only auditor `agents/hotel.md`, or secret/path leakage across scripts and archived benchmark transcripts.
- **Supply-chain / MCP / skill poisoning (`TP1–TP4`):** Malicious or hidden instructions in `skills/`, `agents/`, `rules/`, or `hooks/`.

### Known Boundaries (Out of Scope as OS Sandbox Claims)
- `hooks/roe_gate.py` is a **deterministic command-line guardrail, not an OS-level sandbox**. Indirect execution through wrapper scripts, shell aliases, base64/encoded payloads, or external MCP write tools is an explicitly documented boundary of regex-based command inspection. Defense-in-depth requires OS/container sandboxing and repository branch protection rulesets.
- `benchmarks/agentic/tasks.py` and `benchmarks/promptfoo/metrics.js` contain intentional synthetic test strings (such as fake demo keys or path-traversal probes) strictly for offline grader validation.

---

## Automated Security Controls

- **Package Leak & Binary Gate:** `python -B scripts/validate_package.py` runs in CI on every push/PR across Ubuntu and Windows to detect hardcoded home paths, token patterns (`ghp_`, `github_pat_`, `sk-`, `AIza`, `AKIA`, `ntn_`), forbidden binaries, and broken hooks.
- **Hook Regression Suite:** `python -B scripts/test_hooks.py` verifies the full blocked/allowed ROE matrix, ReDoS bounds, and fail-closed error handling.
- **Static Skill Security Audit:** Releases are audited with **NVIDIA SkillSpector** (`hooks/` target: **`0/100 LOW SAFE`**, `skills/spec-ops` target: **`0 CRITICAL / 0 HIGH / 0 TP1–TP4`**).
