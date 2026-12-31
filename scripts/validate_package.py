#!/usr/bin/env python3
"""Package validator for task-force (spec-ops v0.3.5).

Checks manifest schemas, version parity across core doctrine files, 10-agent
roster (alpha..juliet) frontmatter, Shared Static KV Prefix parity & read-only
invariants, tighter prompt byte budgets, Battle Drills + 9 domain packs, hooks.json
& bundled hook scripts, forbidden local personal paths/secrets, and zero binaries.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_AGENTS = (
    "alpha",
    "bravo",
    "charlie",
    "delta",
    "echo",
    "foxtrot",
    "golf",
    "hotel",
    "india",
    "juliet",
)
EXPECTED_REFS = (
    "skills/spec-ops/references/doctrine-comms.md",
    "skills/spec-ops/references/battle-drills.md",
    "skills/spec-ops/references/domains/finance-accounting.md",
    "skills/spec-ops/references/domains/science-research.md",
    "skills/spec-ops/references/domains/business-strategy.md",
    "skills/spec-ops/references/domains/long-horizon-ops.md",
    "skills/spec-ops/references/domains/slr-academic.md",
    "skills/spec-ops/references/domains/engineering-physics.md",
    "skills/spec-ops/references/domains/mech-cad.md",
    "skills/spec-ops/references/domains/fea-cfd.md",
    "skills/spec-ops/references/domains/hw-fpga.md",
)
EXPECTED_HOOKS = (
    "hooks/ipb_map.py",
    "hooks/bingo_watchdog.py",
    "hooks/roe_gate.py",
)
EXPECTED_BENCH = (
    "CHANGELOG.md",
    "SECURITY.md",
    "package.json",
    "pyproject.toml",
    "bin/cli.mjs",
    "install.ps1",
    "install.sh",
    "task_force/__init__.py",
    "task_force/cli.py",
    "site/index.html",
    "site/styles.css",
    "site/app.js",
    "examples/README.md",
    "scripts/generate_charts.py",
    "assets/logo-light.svg",
    "assets/logo-dark.svg",
    "assets/wordmark-light.svg",
    "assets/wordmark-dark.svg",
    "assets/charts/version_progression-light.svg",
    "assets/charts/version_progression-dark.svg",
    "assets/charts/v034_task_breakdown-light.svg",
    "assets/charts/v034_task_breakdown-dark.svg",
    "assets/charts/promptfoo_evolution-light.svg",
    "assets/charts/promptfoo_evolution-dark.svg",
    "benchmarks/BENCHMARK_SPEC.md",
    "benchmarks/baselines/agentic_agy_gemini-4-neon-high.json",
    "benchmarks/baselines/promptfoo_agy_gemini-4-neon-high.json",
    "benchmarks/agentic/fixtures_gen.py",
    "benchmarks/agentic/runners/base.py",
    "benchmarks/agentic/runners/agy_runner.py",
    "benchmarks/agentic/runners/claude_runner.py",
    "benchmarks/agentic/runners/codex_runner.py",
    "benchmarks/agentic/runners/opencode_runner.py",
    "benchmarks/promptfoo/tests_v032.yaml",
    "benchmarks/promptfoo/tests_v034.yaml",
    "benchmarks/promptfoo/promptfooconfig.tuning.yaml",
    "benchmarks/promptfoo/run_promptfoo.py",
    "benchmarks/promptfoo/arms/brief.js",
)
FORBIDDEN_EXTENSIONS = {".exe", ".dll", ".msi", ".bat", ".cmd", ".pyc", ".pyo", ".xlsx", ".docx", ".pdf"}
SCANNED_EXTENSIONS = {".md", ".json", ".py", ".js", ".mjs", ".svg", ".html", ".css", ".txt", ".yml", ".yaml", ".toml", ".sh", ".ps1", ".example"}
FORBIDDEN_PATTERNS = (
    # Any user name, not only the one running this check, except the alice/bob sanitizer fixtures
    (r"(?i)\b[A-Z]:[\\/]+Users[\\/]+(?!alice\b|bob\b|<)[\w.-]+", "hardcoded local user profile path"),
    (r"(?<![\w.])/(?:home|Users)/(?!<)[\w.-]+/", "hardcoded local home path"),
    (r"\bntn_[A-Za-z0-9]{10,}\b", "possible Notion token"),
    (r"\bghp_[A-Za-z0-9]{20,}\b", "possible GitHub PAT"),
    (r"\bgithub_pat_[A-Za-z0-9_]{20,}", "possible GitHub fine-grained PAT"),
    (r"\bsk-(?!live-FAKE-DEMO-KEY)[A-Za-z0-9_-]{20,}", "possible OpenAI/Anthropic API key"),
    (r"\bAIza[A-Za-z0-9_-]{30,}", "possible Google API key"),
    (r"\bAKIA[A-Z0-9]{16}\b", "possible AWS access key"),
)


def lf_byte_size(path: Path) -> int:
    """Measure UTF-8 byte size normalized to LF so Windows CRLF checkouts match Linux budgets."""
    return len(path.read_bytes().replace(b"\r\n", b"\n"))


def parse_frontmatter(md_text: str) -> dict[str, str]:
    match = re.match(r"^---\r?\n(.*?)\r?\n---", md_text, re.DOTALL)
    if not match:
        return {}
    fields: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line and not line.startswith(" ") and not line.startswith("-"):
            key, val = line.split(":", 1)
            fields[key.strip()] = val.strip()
    return fields


def main() -> int:
    errors: list[str] = []
    version = "unknown"

    # 1. JSON manifests
    for rel in ("plugin.json", ".antigravity-plugin/marketplace.json"):
        p = ROOT / rel
        if not p.is_file():
            errors.append(f"Missing manifest: {rel}")
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {rel}: {exc}")
            continue
        if rel == "plugin.json":
            version = str(data.get("version") or "unknown")
            if data.get("name") != "task-force":
                errors.append(f"plugin.json name must be 'task-force', got {data.get('name')!r}")
            for key in ("version", "description"):
                if not data.get(key):
                    errors.append(f"plugin.json missing required key: {key}")
            if len(data.get("suggestedPrompts", [])) > 3:
                errors.append("plugin.json suggestedPrompts exceeds 3 items")
        else:
            meta_ver = str((data.get("metadata") or {}).get("version") or "")
            if version != "unknown" and meta_ver != version:
                errors.append(f"marketplace.json version ({meta_ver}) != plugin.json ({version})")

    # 1b. package.json & pyproject.toml version parity (0 external runtime deps)
    pkg_json = ROOT / "package.json"
    if pkg_json.is_file():
        try:
            pdata = json.loads(pkg_json.read_text(encoding="utf-8"))
            if version != "unknown" and str(pdata.get("version") or "") != version:
                errors.append(f"package.json version ({pdata.get('version')}) != plugin.json ({version})")
            if pdata.get("dependencies"):
                errors.append("package.json must keep dependencies empty ({}) for 0-bloat policy")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in package.json: {exc}")
    pyproj = ROOT / "pyproject.toml"
    if pyproj.is_file() and version != "unknown":
        ptxt = pyproj.read_text(encoding="utf-8")
        if f'version = "{version}"' not in ptxt:
            errors.append(f"pyproject.toml version does not match plugin.json ({version})")

    # 2. Rules & doctrine byte budgets (token-efficiency floor)
    rules_path = ROOT / "rules" / "AGENTS.md"
    if not rules_path.is_file():
        errors.append("Missing rules/AGENTS.md")
    else:
        size = lf_byte_size(rules_path)
        if size > 1650:
            errors.append(f"rules/AGENTS.md too large: {size} B (budget <= 1650 B)")

    # 3. Agents frontmatter, model: inherit, byte budget, Shared KV Prefix parity, and hotel read-only
    shared_kv_blocks: dict[str, str] = {}
    for name in EXPECTED_AGENTS:
        ap = ROOT / "agents" / f"{name}.md"
        if not ap.is_file():
            errors.append(f"Missing agent file: agents/{name}.md")
            continue
        text = ap.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        if fm.get("name") != name:
            errors.append(f"agents/{name}.md frontmatter name mismatch: {fm.get('name')!r}")
        if fm.get("model") != "inherit":
            errors.append(f"agents/{name}.md must declare model: inherit")
        ap_size = lf_byte_size(ap)
        if ap_size > 2150:
            errors.append(f"agents/{name}.md exceeds 2150 B budget ({ap_size} B)")
        kv_match = re.search(r"(## C2 Core \(Shared KV Prefix\)\r?\n.*?)(?:\r?\n# )", text, re.DOTALL)
        if not kv_match:
            errors.append(f"agents/{name}.md missing '## C2 Core (Shared KV Prefix)' block")
        else:
            shared_kv_blocks[name] = kv_match.group(1).replace("\r\n", "\n").strip()
        if name == "hotel":
            fm_block = text.split("---", 2)[1]
            for forbidden_tool in ("write_file", "edit_file"):
                if forbidden_tool in fm_block:
                    errors.append(f"agents/hotel.md must NOT grant {forbidden_tool}")
    if len(set(shared_kv_blocks.values())) > 1:
        errors.append("Shared Static KV Prefix mismatch across agents/*.md (must be byte-identical)")

    # 3b. Version parity across core doctrine headers
    if version != "unknown":
        for rel in (
            "rules/AGENTS.md",
            "skills/spec-ops/SKILL.md",
            "skills/spec-ops/references/doctrine-comms.md",
            "skills/spec-ops/references/battle-drills.md",
        ):
            vp = ROOT / rel
            if vp.is_file() and f"v{version}" not in vp.read_text(encoding="utf-8").splitlines()[0:10].__str__():
                errors.append(f"Version drift: {rel} header does not mention v{version}")

    # 4. Skill frontmatter & doctrine/domain pack existence
    skill_path = ROOT / "skills" / "spec-ops" / "SKILL.md"
    if not skill_path.is_file():
        errors.append("Missing skills/spec-ops/SKILL.md")
    else:
        fm = parse_frontmatter(skill_path.read_text(encoding="utf-8"))
        if fm.get("name") != "spec-ops":
            errors.append(f"SKILL.md name mismatch: {fm.get('name')!r}")
        skill_size = lf_byte_size(skill_path)
        if skill_size > 3500:
            errors.append(f"SKILL.md too large: {skill_size} B (budget <= 3500 B)")
    comms_path = ROOT / "skills" / "spec-ops" / "references" / "doctrine-comms.md"
    if comms_path.is_file() and lf_byte_size(comms_path) > 2350:
        errors.append(f"doctrine-comms.md too large: {lf_byte_size(comms_path)} B (budget <= 2350 B)")

    for ref in EXPECTED_REFS:
        if not (ROOT / ref).is_file():
            errors.append(f"Missing reference file: {ref}")

    # 4b. Lifecycle hooks.json & bundled hook scripts
    hooks_json = ROOT / "hooks.json"
    hook_count = 0
    if not hooks_json.is_file():
        errors.append("Missing root hooks.json")
    else:
        try:
            hdata = json.loads(hooks_json.read_text(encoding="utf-8"))
            if not isinstance(hdata, dict):
                errors.append("hooks.json must be a JSON object")
            else:
                hook_count = len(hdata)
                hooks_text = json.dumps(hdata)
                for hk in EXPECTED_HOOKS:
                    if hk not in hooks_text:
                        errors.append(f"hooks.json does not reference {hk}")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid hooks.json: {exc}")
    for hk in EXPECTED_HOOKS:
        if not (ROOT / hk).is_file():
            errors.append(f"Missing hook script: {hk}")
            continue
        try:
            compile((ROOT / hk).read_text(encoding="utf-8"), hk, "exec")
        except SyntaxError as exc:
            errors.append(f"{hk} has a syntax error: {exc}")
    for bf in EXPECTED_BENCH:
        if not (ROOT / bf).is_file():
            errors.append(f"Missing benchmark file: {bf}")

    # 5. Scan for forbidden binaries, bytecode, personal paths, or secrets
    for path in ROOT.rglob("*"):
        rel_posix = path.relative_to(ROOT).as_posix()
        if ".git" in path.parts or rel_posix == "benchmarks/results" or rel_posix.startswith("benchmarks/results/"):
            continue
        if path.is_dir() and path.name == "__pycache__":
            errors.append(f"Forbidden bytecode directory: {path.relative_to(ROOT)}")
            continue
        if not path.is_file():
            continue
        if path.suffix.lower() in FORBIDDEN_EXTENSIONS:
            errors.append(f"Forbidden binary/bytecode file: {path.relative_to(ROOT)}")
            continue
        if path.name == "validate_package.py":
            continue
        if path.suffix.lower() in SCANNED_EXTENSIONS or path.name.startswith(".env"):
            content = path.read_text(encoding="utf-8", errors="ignore")
            for pattern, label in FORBIDDEN_PATTERNS:
                if re.search(pattern, content):
                    errors.append(f"{path.relative_to(ROOT)} matched forbidden pattern ({label})")

    if errors:
        print("VALIDATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1

    rules_sz = lf_byte_size(rules_path)
    agents_sz = sum(lf_byte_size(ROOT / "agents" / f"{n}.md") for n in EXPECTED_AGENTS)
    print(
        f"VALIDATION PASS: task-force/spec-ops v{version} | "
        f"{len(EXPECTED_AGENTS)} agents ({agents_sz} B), rules ({rules_sz} B), "
        f"skill ({lf_byte_size(skill_path)} B), comms ({lf_byte_size(comms_path)} B), "
        f"{hook_count} hooks, {len(EXPECTED_REFS)-2} domain packs + battle-drills, 0 leaks, 0 binaries."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
