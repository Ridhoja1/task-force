# Security and Privacy Policy

This document describes current repository behavior on `main`. Published release tags can lag source; verify the exact tag you install when organizational policy depends on a fixed version.

---

## 1. Supported Versions & Response Policy

Only the latest `v0.3.x` release line on `main` receives security fixes:

| Component | Supported Line | Security Fixes |
| :--- | :--- | :---: |
| Antigravity plugin (`rules/`, `agents/`, `skills/spec-ops/`, `hooks/`) | `v0.3.5` (latest `v0.3.x`) | Yes |
| Multi-agent installers (`bin/cli.mjs`, `install.ps1`, `install.sh`, `@ridhoja1/task-force`) | `v0.3.5` (latest `v0.3.x`) | Yes |
| Python CLI & SDK (`task-force-c2`, `task_force/`) | `v0.3.5` (latest `v0.3.x`) | Yes |
| Releases older than `v0.3.5` (`v0.2.0`..`v0.3.4`) | Deprecated | No (upgrade to latest) |

Response targets for private reports sent through GitHub Security Advisories:
- Initial acknowledgement within **3 business days** (72 hours).
- Fix or mitigation for a confirmed critical vulnerability targeted within **30 days**, followed by a coordinated advisory and regression test.

These are good-faith policy targets for a small open-source maintainer team, not a contractual SLA.

---

## 2. Reporting a Vulnerability

**Do not open a public GitHub issue, discussion, or pull request** for suspected `roe_gate.py` bypasses, indirect prompt injection, path traversal, privilege escalation on read-only agents, or credential leakage.

Report vulnerabilities privately through GitHub's built-in **Private Vulnerability Reporting**:

- **[Open a private GitHub Security Advisory](https://github.com/Ridhoja1/task-force/security/advisories/new)**

Please include:
1. Affected file(s) and release tag or commit SHA.
2. Minimal reproduction steps (command line, hook stdin JSON payload, or installer arguments).
3. Expected guardrail behavior versus observed bypass or leak.
4. Optional suggested fix or regression test case.

Never include real API keys, tokens, private customer data, or production credentials in a report.

---

## 3. Data-Flow & Privacy Summary

**Task Force is 100% local-only.** It requires no account, runs no background proxy or cloud service, makes zero outbound network calls at runtime, and collects **0% telemetry** (neither opt-in nor opt-out).

| Surface | Account Required | Network Access | Telemetry | Where Data Goes |
| :--- | :---: | :---: | :---: | :--- |
| Doctrine & agent prompts (`rules/`, `skills/`, `agents/`) | No | None | None | Read locally by your host AI coding agent into your normal model session. |
| `hooks/ipb_map.py` (`SessionStart`) | No | None | None | Reads local workspace filenames and top-level symbol names only; emits a compact text scope message to the local host agent. |
| `hooks/bingo_watchdog.py` (`PreInvocation`) | No | None | None | Reads tail of the local session transcript (`<= 8 MB`) for token count, idle duration, and error streaks; writes integer debounce counters to `<artifactDir>/scratch/.tf_bingo_state.json`. Never logs prompts or file contents. |
| `hooks/roe_gate.py` (`PreToolUse`) | No | None | None | Inspects tool command string in memory via stdin/stdout JSON; zero disk I/O and zero network I/O. |
| Python CLI & SDK (`task-force-c2`) | No | None | None | Local stdlib execution only (`check-roe`, `ipb`, `sanitize`, `status`). |
| Benchmarks (`benchmarks/`) | No | Host CLI only | None | Invokes your already-authenticated local CLI (`agy`, `claude`, `codex`, `opencode`) in isolated temp directories. Auto-archiver runs `sanitize_text()` to scrub home paths and token patterns before writing `benchmarks/history/*.md`. |
| Installers (`bin/cli.mjs`, `install.ps1`, `install.sh`) | No | GitHub release tag only (when run outside a local clone) | None | Copies clean runtime files into your local agent config directory. Supports `--dry-run` preview and `--uninstall`. |

---

## 4. Hook File-System & Execution Surface Inventory

All 3 lifecycle hooks in [`hooks.json`](./hooks.json) use pure Python stdlib (`0` external packages), complete in `< 12 ms`, and can be disabled globally (`TF_HOOKS=off`) or individually:

| Hook | Lifecycle Event | Read Surface | Write Surface | Hard Ceilings & Fail Mode | Kill-Switch |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `hooks/ipb_map.py` | `SessionStart` | Workspace directory (excludes `.git`, `node_modules`, `.venv`, hidden dotfiles) | None (read-only) | Max `300` files, depth `3`, `16 KB` head per code file, `1,400` chars output; fail-open `{}` on parse error | `TF_HOOK_IPB=0` (`TF_IPB_MODE=compact\|full`) |
| `hooks/bingo_watchdog.py` | `PreInvocation` | `transcriptPath` tail only (`64 KB` default, dynamic max `8 MB`) | `<artifactDir>/scratch/.tf_bingo_state.json` (max `48` integer keys) | Pure JSON tail scan; fail-open `{}` on parse error | `TF_HOOK_BINGO=0`, `TF_HOOK_WINCHESTER=0` |
| `hooks/roe_gate.py` | `PreToolUse` | Stdin JSON `toolCall` arguments only | None (0 disk I/O) | Anti-ReDoS bounded regex (`< 1 s` on 2,000-token adversarial input); **fail-closed** (`decision: "force_ask"`) on malformed JSON or runtime error | `TF_HOOK_ROE=0` |

---

## 5. Security Scope & Threat Model

### In Scope
- **`hooks/roe_gate.py` bypasses or regressions:** Commands matching irreversible Rules of Engagement actions (`git commit/push/config/reset --hard/clean -f`, `gh repo create/delete`, hardware flashers, recursive force-deletes, or `manage_task` stdin) that evade `decision: "force_ask"`, fail open on error, or trigger excessive regex latency.
- **Indirect prompt injection via hooks:** Untrusted filenames, paths, or workspace artifacts injected into `SessionStart` or `PreInvocation` system messages (`hooks/ipb_map.py` sanitizes filenames to single-line safe characters `[^\w.@+\- ]` capped at 60 chars).
- **Agent privilege escalation & leak prevention:** Unauthorized file-mutation tools granted to read-only auditor `agents/hotel.md`, or personal path / credential leakage across scripts, docs, or archived transcripts.
- **Supply-chain / skill poisoning (`TP1-TP4`):** Hidden or malicious instructions in `skills/`, `agents/`, `rules/`, `hooks/`, or installers.

### Known Boundaries (Explicit Non-Claims)
- **`hooks/roe_gate.py` is a deterministic command-line guardrail, not an OS-level sandbox.** Indirect execution through wrapper scripts, shell aliases, base64-encoded payloads, or external MCP write tools is an explicitly documented boundary of regex command inspection. Defense-in-depth requires OS/container sandboxing and repository branch protection rulesets.
- **Git tag immutability:** Standard GitHub tags can be moved by repository administrators; high-assurance environments should pin by commit SHA or verify `SHA256SUMS.txt` attached to each GitHub Release.

---

## 6. Install & Supply-Chain Integrity

- **Inspection-first installation (recommended for strict environments):** Clone a pinned release tag, inspect files locally, run `--dry-run`, and install from the local checkout with zero remote script piping:
  ```bash
  git clone --branch v0.3.5 --depth 1 https://github.com/Ridhoja1/task-force.git
  cd task-force
  node bin/cli.mjs --dry-run --target auto
  ```
- **Offline checksummed bundles:** Every tagged release (`v0.3.5+`) publishes `task-force-<tag>.tar.gz`, `task-force-<tag>.zip`, and `SHA256SUMS.txt` via `.github/workflows/release-packages.yml` so air-gapped teams can verify SHA-256 integrity before extracting.
- **GitHub Packages provenance:** `@ridhoja1/task-force` is published directly from GitHub Actions (`npm.pkg.github.com`) with `"dependencies": {}` (`0` third-party npm packages) and a strict `"files"` allowlist excluding benchmarks and transcripts.
- **Branch protection & automated CI:** `main` requires pull requests with passing cross-platform GitHub Actions CI (`ubuntu-latest` and `windows-latest`) running `scripts/validate_package.py`, `scripts/test_hooks.py`, and all offline selftests.

---

## 7. Known Scanner Warnings & False-Positive Disclosures

Security scanners inspect static patterns aggressively. To prevent surprises during enterprise vetting, the following expected findings are documented transparently:

- **NVIDIA SkillSpector (`hooks/` = `0/100 LOW SAFE`, `skills/spec-ops` = `15/100 LOW SAFE`):**
  - `hooks/` passes with **`0` issues (`0/100`)**.
  - `skills/spec-ops` carries two low-severity informational notices (`15/100 LOW SAFE`, `0 CRITICAL`, `0 HIGH`, `0 TP1-TP4`) caused by references to operational shell verification commands and text-hygiene script documentation inside `SKILL.md` / `references/`.
- **Synthetic destructive test vectors in test files:**
  - `scripts/test_hooks.py` contains 27 intentional destructive command strings (such as `rm -rf x`, `git reset --hard HEAD~1`) passed purely as in-memory test inputs to verify `hooks/roe_gate.py` blocks them. None of these strings are executed by a shell.
  - `benchmarks/agentic/tasks.py` and `benchmarks/promptfoo/metrics.js` contain intentional fake demo keys (`sk-live-FAKE-DEMO-KEY`) and path-traversal test inputs strictly for offline security-grader validation.
- **Windows Defender / SmartScreen notices on `install.ps1`:**
  - Generic endpoint scanners can warn when running downloaded PowerShell scripts or writing to agent config folders (`~/.gemini/config/plugins/`). Use the inspection-first local clone route (`git clone --branch v0.3.5` + `-DryRun`) if your policy restricts remote scripts.
- **Automated leak & binary verification:**
  - `python -B scripts/validate_package.py` runs on every PR/push in CI to block hardcoded user paths, credential prefixes (`ghp_`, `github_pat_`, `sk-`, `AIza`, `AKIA`, `ntn_`), compiled bytecode (`__pycache__`, `.pyc`), and forbidden binaries.
