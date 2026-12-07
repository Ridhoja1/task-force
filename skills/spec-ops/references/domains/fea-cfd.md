# Domain Pack: Multiphysics Simulation (FEA / CFD)

Load when `delta` or `hotel` handles ANSYS Mechanical (structural/modal/transient/thermal), ANSYS Fluent (CFD/heat transfer), or STOP optical-structural pipelines.

## 1. Solver & Convergence Standards (`delta`)
- **Geometry & Units:** Import verified `.step` from `charlie`; confirm SI unit consistency (`m`, `Pa`, `K`, `N`, `s`) and document all contact formulations, bolt preloads, and boundary conditions.
- **Mesh Independence:** Run `>= 3` mesh refinement levels and demonstrate `< 2%` delta on the primary Quantity of Interest (QoI) for publication-grade studies.
- **Failure Criteria:**
  - Brittle materials (ceramics, optical crystals/glass/IR optics): evaluate **Rankine Maximum Principal Stress** (not von Mises alone).
  - Ductile metals: evaluate **von Mises** yield/safety factor.
- **Explicit Dynamics & CFD Sanity:**
  - Explicit transient shock: verify hourglass energy `< 5%` of internal energy and stable mass scaling.
  - CFD: verify scaled residuals, global mass/energy imbalance (`< 1%`), and monitor-point steady convergence.
- **Handoff Exports:** Export structured CSV/JSON result summaries (with units in headers) and high-res contour screenshots for `foxtrot` and `golf`.

## 2. IG Simulation Audit (`hotel`)
- Verify mesh convergence table (`>= 3` levels, `< 2%`), failure criterion match, hourglass/imbalance bounds, and zero unverified extrapolation.
- Confirm `GUI-SIM` lock is released after solve completion.
