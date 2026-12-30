# Playbook 02: Finance & Accounting Tie-Out (`india` + `hotel`)

## Scenario
Reconcile a multi-sheet Q4 trial balance CSV against bank settlement exports under PSAK/IFRS rules using exact `Decimal` arithmetic (`0.00` variance tolerance), then verify totals independently.

### Prompt
```text
/task-force:spec-ops Reconcile data/gl_q4.csv against data/bank_q4.csv using exact Decimal math, flag unmatched voucher IDs, and write audit_reconcile.py.
```

### Expected C2 Behavior
1. **Domain Pack:** Automatically loads `skills/spec-ops/references/domains/finance-accounting.md` (`0` base token overhead on unrelated tasks).
2. **Execution (`india`):** Uses `decimal.Decimal` (never binary floats), writes deterministic verification script `audit_reconcile.py`, executes once, stops on `SHACK`.
3. **Expected Output (`TIE-OUT` Contract):**
```text
BLUF: SHACK. Reconciled 142 ledger entries against bank statements; 2 timing variances isolated.
TOTALS: GL=1,482,910.00 | BANK=1,478,410.00 | TIMING=4,500.00 (VCH-088, VCH-091) | VARIANCE: 0.00 | STD: PSAK/IFRS
CHECK: python -B audit_reconcile.py -> exit 0
```
