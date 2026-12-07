"""Reference /run-workflow F3EAD templates for task-force (spec-ops v1.0).

Copy and adapt into an Antigravity `run_workflow` script. Uses only the
documented workflow primitives (`agent`, `parallel`, `pipeline`, `phase`) and
enforces parallel fan-out for lock-free units vs sequential pipelines for
hardware/GUI-locked units, plus optional Murder Board and IG gates.
"""

F3EAD_PARALLEL_BUILD_TEMPLATE = '''
# Example 1: F3EAD parallel Find/Fix + OPORD -> Finish (foxtrot) -> IG Gate (hotel)
# Valid worker_model enum: "inherit", "pro", "flash", "flash_lite".
worker_model = args.get("worker_model", "inherit")

HOTEL_SCHEMA = {
    "type": "object",
    "properties": {
        "bluf": {"type": "string"},
        "status": {"type": "string", "enum": ["GREEN", "AMBER", "RED"]},
        "findings": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["bluf", "status", "findings"],
}

with phase("F3EAD Phase 1: Parallel Find/Fix & OPORD"):
    intel, opord = parallel(
        agent(
            "FRAGO TO: ALPHA. INTENT: Find/Fix exact target paths & symbols. Return SCOUT hits.",
            type_name="alpha",
            model=worker_model,
        ),
        agent(
            "FRAGO TO: BRAVO. INTENT: Draft minimal OPORD with Go/No-Go checks and disjoint slices.",
            type_name="bravo",
            model=worker_model,
        ),
    )

with phase("F3EAD Phase 2: Finish (Minimal-Diff Implementation)"):
    impl = agent(
        f"FRAGO TO: FOXTROT. INTENT: Implement minimal diff + >=1 test; WINCHESTER after 3 failed fixes.\\nIntel: {intel}\\nOPORD: {opord}",
        type_name="foxtrot",
        model=worker_model,
    )

with phase("F3EAD Phase 3: Exploit/Analyze (Hotel IG Gate)"):
    audit = agent(
        f"FRAGO TO: HOTEL. LOCK: READ-ONLY. Verify tests, diff quality, and ROE compliance.\\nSITREP: {impl}",
        type_name="hotel",
        model="inherit",
        schema=HOTEL_SCHEMA,
    )

result = {"audit": audit, "impl": impl}
'''.strip()


F3EAD_SERIAL_HARDWARE_TEMPLATE = '''
# Example 2: Strict sequential hardware/GUI pipeline (Murder Board -> charlie -> delta -> foxtrot -> hotel)
worker_model = args.get("worker_model", "inherit")

with phase("Pre-Flight Murder Board"):
    go_check = agent(
        "FRAGO TO: HOTEL. MURDER BOARD: Stress-test CAD->FEA lock sequence and Go/No-Go checks.",
        type_name="hotel",
        model="inherit",
    )

with phase("Serial Hardware & Simulation Pipeline"):
    step_cad, step_sim, step_plots, step_ig = pipeline(
        lambda _: agent(
            f"FRAGO TO: CHARLIE. LOCK: GUI-CAD. Update params, check interference, export STEP, release lock.\\nMurder Board: {go_check}",
            type_name="charlie",
            model=worker_model,
        ),
        lambda cad_out: agent(
            f"FRAGO TO: DELTA. LOCK: GUI-SIM. Run >=3-level mesh convergence (<2%) and export SI CSV.\\nCAD: {cad_out}",
            type_name="delta",
            model=worker_model,
        ),
        lambda sim_out: agent(
            f"FRAGO TO: FOXTROT. LOCK: NONE. Build 300+ DPI plots from SI CSV.\\nSIM: {sim_out}",
            type_name="foxtrot",
            model=worker_model,
        ),
        lambda plot_out: agent(
            f"FRAGO TO: HOTEL. LOCK: READ-ONLY. Audit convergence, units, and figures.\\nPLOTS: {plot_out}",
            type_name="hotel",
            model="inherit",
        ),
    )

result = {"murder_board": go_check, "cad": step_cad, "sim": step_sim, "plots": step_plots, "ig": step_ig}
'''.strip()


if __name__ == "__main__":
    print("Available templates: F3EAD_PARALLEL_BUILD_TEMPLATE, F3EAD_SERIAL_HARDWARE_TEMPLATE")
