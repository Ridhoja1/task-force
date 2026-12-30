# Playbook 01: Code Bugfix (Tier-0 Fast-Path) & Security Audit (`BRAA`)

## A. Tier-0 Single-File Fix (`0` Subagents, `<=250c` Reply)

### Prompt
```text
/task-force:spec-ops Fix the off-by-one boundary check in src/pagination.py so page_size=0 raises ValueError. Keep the diff minimal and run pytest -q.
```

### Expected C2 Behavior
1. **Spawn Gate:** `<=1` file and `<20` LOC, so HQ runs directly with `0` subagents and skips `hotel`.
2. **`CoD-Think` + `EMCON-1`:** Batches Turn-1 read/edit, runs `pytest -q --tb=short`, exits immediately on `SHACK` (`exit 0`).
3. **Expected Output (`<=250c`, zero bullets):**
```text
BLUF: SHACK. Guarded page_size <= 0 in src/pagination.py:18 with ValueError; added test_zero_page_size in tests/test_pagination.py.
CHECK: pytest -q --tb=short -> exit 0 (14 passed).
```

---

## B. Read-Only Security Audit (`hotel` IG + `BRAA` Vectors)

### Prompt
```text
/task-force:spec-ops Audit auth/verify.py for timing attacks, injection risks, and secret leaks. Do not modify any files.
```

### Expected Output (`IG` Contract + 4-Slot `BRAA`)
```text
BLUF: NO-GO (1 CRIT, 1 MIN) on auth/verify.py; zero files modified.
- [CRIT] auth/verify.py:42 | verify_sig | non-constant-time == leaks HMAC timing | replace with hmac.compare_digest
- [MIN] auth/verify.py:19 | load_key | bare except swallows OSError | catch FileNotFoundError explicitly
TOTALS: 1_crit 1_min
```
