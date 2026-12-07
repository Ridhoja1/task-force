# Domain Pack: Mechanical 3D CAD & Engineering Drawings

Load when `charlie` or `hotel` handles parametric 3D CAD (Fusion 360 MCP), GD&T tolerancing, 2D engineering drawings, or STEP handoff to FEA/CFD.

## 1. Parametric Modeling & Sync (`charlie`)
- **Single Dimensional Source of Truth:** When the workspace provides a parameter config (e.g., `config/parameters.json`) and sync script (e.g., `sync_2d_3d.py`), update parameters there first rather than manually hacking derived bodies.
- **Assembly Hygiene:** Use descriptive component names, clean feature trees, and defeaturing-ready geometry before exporting `.step` for `delta` (FEA/CFD).
- **Standards & GD&T:** Apply applicable mechanical interface standards (ISO/ASME GD&T, or MIL-STD/STANAG when specified by the workspace), CTE-matched material pairs, and manufacturable DFM clearances.
- **2D Drawings:** Follow local workspace drawing rules (e.g., A3 Landscape, Third-Angle Projection, title block, revision table, high-DPI reference rendering when inspecting reference PDFs).

## 2. Mandatory Pre-Release Checks (`charlie` / `hotel`)
- Run `get_bounding_box`, `check_interference`, and `get_physical_properties` before releasing `.step` / `.f3d` / `.dxf` deliverables.
- Confirm `GUI-CAD` lock is released cleanly before `delta` starts ANSYS.
