# Domain Pack — Finance, Accounting & Audit (`india` / `hotel` / `golf`)

Load ONLY when task involves bookkeeping, financial statements, reconciliation, budgeting, valuation, tax, or audit tie-outs.

## Non-Negotiable Accounting Invariants
1. **Zero Mental Arithmetic:** Compute EVERY sum, ratio, variance, DCF, tax, and reconciliation via Python (`decimal.Decimal` for currency — never binary `float`!).
2. **Double-Entry & Statement Tie-Out:**
   - Verify `Debits == Credits` on every journal batch (`diff == 0.00`).
   - Verify Balance Sheet equation (`Assets == Liabilities + Equity`) and cross-statement ties (Net Income -> Retained Earnings -> Cash Flow Operating start; Ending Cash on CF == Cash on BS).
3. **Standard & Currency Explicitness:** State framework (**PSAK / IFRS / US GAAP**), reporting currency (`IDR`/`USD`), period, and basis (accrual vs cash). Never mix periods or nominal vs real figures silently.
4. **Audit Trail:** Link every derived figure back to exact source row (`file.csv:L42` or `invoice_id`). Flag missing receipts, unrecorded accruals, cut-off errors, or negative-sign inversions explicitly.
5. **No Fabrication:** If tax rate, discount rate (WACC), or covenant terms are absent, mark as explicit assumption and run sensitivity bounds (`base / bear / bull`) rather than inventing authoritative numbers.

## Go/No-Go Checks (`hotel` IG)
- Re-run independent Python tie-out script on raw CSV/ledger files; verify `0.00` unexplained variance.
- Confirm executive memo (`golf`) numbers match `india`'s verified CSV/JSON 100% verbatim.
