# Domain Pack: Engineering Physics & Analytical Modeling

Load when `bravo` or `hotel` conducts first-principles physics derivations, dimensional analysis, system trade-off studies, or Q1/Q2 novelty framing.

## 1. Analytical Rigor (`bravo`)
- **Strict SI Units:** Carry explicit SI units through every derivation (`m`, `kg`, `s`, `N`, `Pa`, `K`, `W`, `rad`). Document any conversion factor explicitly.
- **Assumption Ledger:** List boundary conditions, material properties (with source/temperature), linearity assumptions, and validity bounds before computing numbers.
- **Dimensional & Sanity Checks:** Verify dimensional homogeneity and limiting cases (e.g., zero load, steady-state asymptote) via lightweight Python/NumPy checks.
- **Trade-Off & Novelty Framing:** Quantify competing architectures on explicit engineering metrics (mass, stiffness, thermal drift, power, cost, safety factor) rather than qualitative adjectives.

## 2. Verification Rubric (`hotel`)
- Independently re-compute key equations and unit conversions from primary parameters.
- Flag any unstated material property, unit mismatch, or unverified extrapolation beyond tested regimes as `CRITICAL`.
