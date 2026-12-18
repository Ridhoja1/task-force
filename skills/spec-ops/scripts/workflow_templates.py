"""Reference /run-workflow F3EAD & Long-Horizon templates for task-force (spec-ops v0.3.1).

Copy and adapt into an Antigravity `run_workflow` script. Uses the exact documented
workflow primitives (`phase`, `agent`, `parallel`, `pipeline`, `log`) with required
JSON `schema` outputs. Note: `run_workflow` `model` accepts the 4-tier harness enum
("inherit", "pro", "flash", "flash_lite"); for exact `gemini-4-neon-high` +
`gemini-helium-xhigh` pinning, use `/swarm`.
"""

F3EAD_PARALLEL_BUILD_TEMPLATE = '''
# Example 1: F3EAD parallel Find/Fix + OPORD -> Finish (foxtrot) -> IG Gate (hotel)
worker_model = args.get("worker_model", "flash")
STR_SCHEMA = {"type": "string"}
HOTEL_SCHEMA = {
    "type": "object",
    "properties": {
        "bluf": {"type": "string"},
        "status": {"type": "string", "enum": ["GREEN", "AMBER", "RED"]},
        "findings": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["bluf", "status", "findings"],
}

phase("F3EAD Phase 1: Parallel Find/Fix & OPORD")
intel, opord = await parallel(
    [
        ("alpha", "Recon", "FRAGO TO: ALPHA. Find/Fix exact target paths & symbols. Return SCOUT hits."),
        ("bravo", "Plan", "FRAGO TO: BRAVO. Draft minimal OPORD with Go/No-Go checks and disjoint slices."),
    ],
    lambda item: agent(item[2], schema=STR_SCHEMA, role=item[1], type_name=item[0], model=worker_model),
)

phase("F3EAD Phase 2: Finish (Minimal-Diff Implementation)")
impl = await agent(
    f"FRAGO TO: FOXTROT. Implement minimal diff + >=1 test; WINCHESTER after 3 failed fixes.\\nIntel: {intel}\\nOPORD: {opord}",
    schema=STR_SCHEMA,
    role="Foxtrot Implementer",
    type_name="foxtrot",
    model=worker_model,
)

phase("F3EAD Phase 3: Exploit/Analyze (Hotel IG Gate)")
audit = await agent(
    f"FRAGO TO: HOTEL. LOCK: READ-ONLY. Verify tests, diff quality, and ROE compliance.\\nSITREP: {impl}",
    schema=HOTEL_SCHEMA,
    role="Hotel IG Auditor",
    type_name="hotel",
    model="inherit",
)

print({"audit": audit, "impl": impl})
'''.strip()


F3EAD_GENERAL_LONG_HORIZON_TEMPLATE = '''
# Example 2: Multi-domain research / accounting / science wave with Juliet BINGO ledger
worker_model = args.get("worker_model", "flash")
STR_SCHEMA = {"type": "string"}
LEDGER_SCHEMA = {
    "type": "object",
    "properties": {
        "ledger_path": {"type": "string"},
        "verified_count": {"type": "integer"},
        "unresolved_conflicts": {"type": "integer"},
        "summary": {"type": "string"},
    },
    "required": ["ledger_path", "verified_count", "unresolved_conflicts", "summary"],
}

phase("Wave 1: Parallel Discovery (Alpha) & Quant/Accounting Analysis (India)")
recon, quant = await parallel(
    [
        ("alpha", "Primary Source Discovery", "FRAGO TO: ALPHA. Extract primary facts & citations from assigned docs."),
        ("india", "Quant & Tie-Out", "FRAGO TO: INDIA. Run scripted Python Decimal/stats analysis & verify 0.00 variance."),
    ],
    lambda item: agent(item[2], schema=STR_SCHEMA, role=item[1], type_name=item[0], model=worker_model),
)

phase("Wave 2: Triangulation & Persistent BINGO Ledger (Juliet)")
ledger = await agent(
    f"FRAGO TO: JULIET. Cross-check Wave 1 outputs, log contradictions, write findings_ledger.md.\\nRecon: {recon}\\nQuant: {quant}",
    schema=LEDGER_SCHEMA,
    role="Juliet Ledger Steward",
    type_name="juliet",
    model=worker_model,
)

phase("Wave 3: Executive Synthesis (Golf) -> Independent Audit (Hotel)")
draft, audit = await pipeline(
    [
        ("golf", "Golf Report", f"FRAGO TO: GOLF. Write formal deliverable grounded strictly in {ledger['ledger_path']}."),
        ("hotel", "Hotel Audit", f"FRAGO TO: HOTEL. READ-ONLY. Independently verify figures & citations against {ledger['ledger_path']}."),
    ],
    lambda item: agent(item[2], schema=STR_SCHEMA, role=item[1], type_name=item[0], model="inherit" if item[0] == "hotel" else worker_model),
)

print({"ledger": ledger, "draft": draft, "audit": audit})
'''.strip()


F3EAD_SERIAL_HARDWARE_TEMPLATE = '''
# Example 3: Strict sequential hardware/GUI pipeline (Murder Board -> charlie -> delta -> foxtrot -> hotel)
worker_model = args.get("worker_model", "flash")
STR_SCHEMA = {"type": "string"}

phase("Pre-Flight Murder Board")
go_check = await agent(
    "FRAGO TO: HOTEL. MURDER BOARD: Stress-test CAD->FEA lock sequence and Go/No-Go checks.",
    schema=STR_SCHEMA,
    role="Hotel Murder Board",
    type_name="hotel",
    model="inherit",
)

phase("Serial Hardware & Simulation Pipeline")
stages = [
    ("charlie", "Charlie CAD", f"FRAGO TO: CHARLIE. LOCK: GUI-CAD. Update params, check interference, export STEP, release lock.\\nMurder Board: {go_check}"),
    ("delta", "Delta Sim", "FRAGO TO: DELTA. LOCK: GUI-SIM. Run >=3-level mesh convergence (<2%) and export SI CSV."),
    ("foxtrot", "Foxtrot Plots", "FRAGO TO: FOXTROT. LOCK: NONE. Build 300+ DPI plots from SI CSV."),
    ("hotel", "Hotel IG", "FRAGO TO: HOTEL. LOCK: READ-ONLY. Audit convergence, units, and figures."),
]
outputs = await pipeline(
    stages,
    lambda s: agent(s[2], schema=STR_SCHEMA, role=s[1], type_name=s[0], model="inherit" if s[0] == "hotel" else worker_model),
)

print({"murder_board": go_check, "pipeline_outputs": outputs})
'''.strip()


if __name__ == "__main__":
    print(
        "Available templates: F3EAD_PARALLEL_BUILD_TEMPLATE, "
        "F3EAD_GENERAL_LONG_HORIZON_TEMPLATE, F3EAD_SERIAL_HARDWARE_TEMPLATE"
    )
