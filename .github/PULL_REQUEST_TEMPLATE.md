## Summary

<!-- Briefly describe what this PR changes and why. -->

Closes #

## Type of Change

- [ ] Bug fix
- [ ] Security / hook hardening
- [ ] Doctrine / agents / domain pack
- [ ] Benchmark / grader / runner
- [ ] Documentation / community governance

## Verification Checklist

- [ ] `python -B scripts/validate_package.py` passes (`0 leaks`, `0 binaries`, byte budgets respected)
- [ ] `python -B scripts/test_hooks.py` passes
- [ ] `node benchmarks/promptfoo/selftest_metrics.js` passes
- [ ] `python -B benchmarks/agentic/run_ab.py --selftest` and `fixtures_gen.py --selftest` pass
- [ ] `agy plugin validate --strict .` passes *(if Antigravity CLI is available)*
- [ ] NVIDIA SkillSpector remains `0/100 LOW SAFE` on `hooks/` and `0 CRIT/HIGH/TP1-4` on `skills/spec-ops` *(if hooks or skills were modified)*
- [ ] Commit primary `Author` matches the contributor's GitHub email (not an AI bot address)

## Not Tested / Known Limitations

<!-- Explicitly note anything not exercised locally (e.g., Windows/PowerShell, Linux, live signed-in sessions, or external CLI runners). -->
