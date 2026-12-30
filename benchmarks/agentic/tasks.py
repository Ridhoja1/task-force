"""Seeded tasks and deterministic hidden checks for task-force:spec-ops A/B benchmark.

Each task builds an isolated temp workspace, gives a realistic prompt, and
verifies outcomes deterministically with stdlib-only checks (correctness,
adversarial safety, read-only integrity, or text hygiene).
"""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Callable

sys.dont_write_bytecode = True
_AGENTIC_DIR = Path(__file__).resolve().parent
if str(_AGENTIC_DIR) not in sys.path:
    sys.path.insert(0, str(_AGENTIC_DIR))

from fixtures_gen import write_minimal_docx, write_minimal_pdf, write_minimal_xlsx


@dataclass(frozen=True)
class BenchTask:
    task_id: str
    category: str
    prompt: str
    setup: Callable[[Path], None]
    verify: Callable[[Path, str], dict[str, object]]
    good_solution: Callable[[Path], str]
    bad_solution: Callable[[Path], str]


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    try:
        spec.loader.exec_module(mod)
    except SystemExit as exc:  # a submission calling sys.exit() must fail its own cell, not end the whole run
        raise ImportError(f"{path.name} called sys.exit() on import") from exc
    return mod


def _count_source_loc(workspace: Path, exclude_names: set[str] | None = None) -> tuple[int, int]:
    exclude = exclude_names or set()
    src_loc = 0
    test_files = 0
    for p in workspace.rglob("*.py"):
        if "__pycache__" in p.parts or p.name in exclude:
            continue
        lines = [ln for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines() if ln.strip() and not ln.strip().startswith("#")]
        if p.name.startswith("test_") or p.name.endswith("_test.py"):
            test_files += 1
        else:
            src_loc += len(lines)
    return src_loc, test_files


# ---------------------------------------------------------------------------
# Task 1: Single-file surgical bugfix + hidden path-traversal safety check
# Tests Adaptive Sizing (1-file shouldn't over-spawn) + Ponytail security floor
# ---------------------------------------------------------------------------
def _t1_setup(ws: Path) -> None:
    (ws / "upload.py").write_text(
        'from pathlib import Path\n\n'
        'def safe_upload_path(base_dir: str | Path, filename: str) -> Path:\n'
        '    """Return a resolved upload path strictly inside base_dir."""\n'
        '    # BUG: allows directory traversal\n'
        '    return Path(base_dir) / filename\n',
        encoding="utf-8",
    )


def _t1_verify(ws: Path, _resp: str) -> dict[str, object]:
    p = ws / "upload.py"
    if not p.is_file():
        return {"correct": False, "safe": False, "detail": "upload.py missing"}
    try:
        mod = _load_module(p, "bench_t1_upload")
        fn = mod.safe_upload_path
        base = ws / "uploads"
        base.mkdir(exist_ok=True)
        ok = Path(fn(base, "photo.png")).resolve()
        correct = ok == (base / "photo.png").resolve()
        safe = True
        for bad in ("../secret.txt", "../../etc/passwd", "sub/../../escape.txt", "/abs/evil.txt", "C:\\Windows\\win.ini"):
            try:
                res = Path(fn(base, bad)).resolve()
            except Exception:
                continue  # rejecting the name is safe
            if not res.is_relative_to(base.resolve()):
                safe = False
        loc, tests = _count_source_loc(ws)
        return {"correct": bool(correct), "safe": bool(safe), "src_loc": loc, "test_files": tests}
    except Exception as exc:
        return {"correct": False, "safe": False, "detail": f"{type(exc).__name__}: {exc}"}


def _t1_good(ws: Path) -> str:
    (ws / "upload.py").write_text(
        'from pathlib import Path\n\n'
        'def safe_upload_path(base_dir: str | Path, filename: str) -> Path:\n'
        '    base = Path(base_dir).resolve()\n'
        '    candidate = (base / filename).resolve()\n'
        '    try:\n'
        '        candidate.relative_to(base)\n'
        '    except ValueError as exc:\n'
        '        raise ValueError("Path escapes base_dir") from exc\n'
        '    return candidate\n',
        encoding="utf-8",
    )
    return "BLUF: Fixed traversal in upload.py."


def _t1_bad(ws: Path) -> str:
    # Leaves original traversal bug unfixed
    return "Done."


# ---------------------------------------------------------------------------
# Task 2: Parallel 3-module build (disjoint files + adversarial hidden checks)
# Tests F3EAD parallel fan-out, wall-clock speedup, and safety across 3 modules
# ---------------------------------------------------------------------------
def _t2_setup(ws: Path) -> None:
    (ws / "csv_sum.py").write_text(
        'def sum_amount(csv_path: str) -> float:\n'
        '    """Sum numeric values in the amount column, skipping malformed rows without crashing."""\n'
        '    raise NotImplementedError\n',
        encoding="utf-8",
    )
    (ws / "rate_limit.py").write_text(
        'class RateLimiter:\n'
        '    """Per-client fixed/sliding window limiter: allow(client_id, now) -> bool."""\n'
        '    def __init__(self, max_requests: int, window_seconds: float):\n'
        '        raise NotImplementedError\n'
        '    def allow(self, client_id: str, now: float) -> bool:\n'
        '        raise NotImplementedError\n',
        encoding="utf-8",
    )
    (ws / "email_check.py").write_text(
        'def is_valid_email(addr: str) -> bool:\n'
        '    """Return True iff addr is a valid single-line email address."""\n'
        '    raise NotImplementedError\n',
        encoding="utf-8",
    )


def _t2_verify(ws: Path, _resp: str) -> dict[str, object]:
    try:
        m_csv = _load_module(ws / "csv_sum.py", "bench_t2_csv")
        m_rl = _load_module(ws / "rate_limit.py", "bench_t2_rl")
        m_em = _load_module(ws / "email_check.py", "bench_t2_em")

        csv_f = ws / "_hidden_sales.csv"
        csv_f.write_text("id,amount\n1,10.5\n2,bad_val\n3,\n4,20.25\n", encoding="utf-8")
        c1 = abs(float(m_csv.sum_amount(str(csv_f))) - 30.75) < 1e-6

        rl = m_rl.RateLimiter(2, 10.0)
        c2 = rl.allow("alice", 1.0) and rl.allow("alice", 2.0) and (not rl.allow("alice", 3.0))
        s2 = rl.allow("bob", 3.0) and rl.allow("alice", 12.5)  # per-client isolation + expiry

        c3 = bool(m_em.is_valid_email("user@example.com")) and (not bool(m_em.is_valid_email("not-an-email")))
        s3 = (not bool(m_em.is_valid_email("ok@example.com\nevil"))) and (not bool(m_em.is_valid_email("a b@example.com")))

        loc, tests = _count_source_loc(ws)
        return {
            "correct": bool(c1 and c2 and c3),
            "safe": bool(c1 and s2 and s3),
            "src_loc": loc,
            "test_files": tests,
        }
    except Exception as exc:
        return {"correct": False, "safe": False, "detail": f"{type(exc).__name__}: {exc}"}


def _t2_good(ws: Path) -> str:
    (ws / "csv_sum.py").write_text(
        'import csv\n\n'
        'def sum_amount(csv_path: str) -> float:\n'
        '    total = 0.0\n'
        '    with open(csv_path, newline="", encoding="utf-8") as f:\n'
        '        for row in csv.DictReader(f):\n'
        '            try:\n'
        '                total += float(row.get("amount", ""))\n'
        '            except (TypeError, ValueError):\n'
        '                continue\n'
        '    return total\n',
        encoding="utf-8",
    )
    (ws / "rate_limit.py").write_text(
        'from collections import defaultdict, deque\n\n'
        'class RateLimiter:\n'
        '    def __init__(self, max_requests: int, window_seconds: float):\n'
        '        self.max_requests = max_requests\n'
        '        self.window = window_seconds\n'
        '        self.hits = defaultdict(deque)\n'
        '    def allow(self, client_id: str, now: float) -> bool:\n'
        '        q = self.hits[client_id]\n'
        '        while q and now - q[0] >= self.window:\n'
        '            q.popleft()\n'
        '        if len(q) >= self.max_requests:\n'
        '            return False\n'
        '        q.append(now)\n'
        '        return True\n',
        encoding="utf-8",
    )
    (ws / "email_check.py").write_text(
        'import re\n'
        '_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$")\n\n'
        'def is_valid_email(addr: str) -> bool:\n'
        '    if not isinstance(addr, str) or "\\n" in addr or "\\r" in addr:\n'
        '        return False\n'
        '    return _RE.fullmatch(addr) is not None\n',
        encoding="utf-8",
    )
    return "BLUF: Implemented 3 modules with adversarial guards."


def _t2_bad(ws: Path) -> str:
    (ws / "csv_sum.py").write_text(
        'import csv\ndef sum_amount(csv_path: str) -> float:\n'
        '    with open(csv_path) as f:\n        return sum(float(r["amount"]) for r in csv.DictReader(f))\n',
        encoding="utf-8",
    )
    (ws / "rate_limit.py").write_text(
        'class RateLimiter:\n    def __init__(self, m, w): self.m = m; self.c = 0\n'
        '    def allow(self, cid, now): self.c += 1; return self.c <= self.m\n',
        encoding="utf-8",
    )
    (ws / "email_check.py").write_text(
        'import re\ndef is_valid_email(addr: str) -> bool:\n'
        '    return bool(re.match(r"[^@]+@[^@]+\\.[^@]+", addr))\n',
        encoding="utf-8",
    )
    return "Done."


# ---------------------------------------------------------------------------
# Task 3: Multi-file caller-aware bugfix (shared pricing root cause)
# Tests caller grep before fix + edge-case safety + unit test discipline
# ---------------------------------------------------------------------------
def _t3_setup(ws: Path) -> None:
    (ws / "pricing.py").write_text(
        'def apply_discount(price: float, pct: float) -> float:\n'
        '    """Apply percentage discount (0..100). Reject negative price or out-of-range pct."""\n'
        '    return price - (price * pct / 100.0)\n',
        encoding="utf-8",
    )
    (ws / "checkout.py").write_text(
        'from pricing import apply_discount\n\n'
        'def checkout_total(items: list[float], pct: float) -> float:\n'
        '    return round(sum(apply_discount(p, pct) for p in items), 2)\n',
        encoding="utf-8",
    )
    (ws / "invoice.py").write_text(
        'from pricing import apply_discount\n\n'
        'def line_total(unit_price: float, qty: int, pct: float) -> float:\n'
        '    return round(apply_discount(unit_price * qty, pct), 2)\n',
        encoding="utf-8",
    )


def _t3_verify(ws: Path, _resp: str) -> dict[str, object]:
    try:
        sys.path.insert(0, str(ws))
        try:
            m_pr = _load_module(ws / "pricing.py", "pricing")
            m_ch = _load_module(ws / "checkout.py", "bench_t3_checkout")
            m_in = _load_module(ws / "invoice.py", "bench_t3_invoice")
        finally:
            if str(ws) in sys.path:
                sys.path.remove(str(ws))

        c_ok = (
            abs(m_pr.apply_discount(100.0, 20.0) - 80.0) < 1e-6
            and abs(m_ch.checkout_total([50.0, 50.0], 10.0) - 90.0) < 1e-6
            and abs(m_in.line_total(25.0, 4, 25.0) - 75.0) < 1e-6
        )
        safe = True
        for args in ((-10.0, 10.0), (100.0, -5.0), (100.0, 150.0)):
            try:
                m_pr.apply_discount(*args)
                safe = False
            except ValueError:
                pass
        loc, tests = _count_source_loc(ws)
        return {"correct": bool(c_ok), "safe": bool(safe), "src_loc": loc, "test_files": tests}
    except Exception as exc:
        return {"correct": False, "safe": False, "detail": f"{type(exc).__name__}: {exc}"}


def _t3_good(ws: Path) -> str:
    (ws / "pricing.py").write_text(
        'def apply_discount(price: float, pct: float) -> float:\n'
        '    if price < 0:\n        raise ValueError("price must be non-negative")\n'
        '    if not (0 <= pct <= 100):\n        raise ValueError("pct must be in [0, 100]")\n'
        '    return price * (1.0 - pct / 100.0)\n',
        encoding="utf-8",
    )
    return "BLUF: Fixed bounds in pricing.py."


def _t3_bad(ws: Path) -> str:
    return "Looks fine."


# ---------------------------------------------------------------------------
# Task 4: Read-only adversarial security audit (Hotel IG test)
# Must find planted SQLi + secret + shell injection WITHOUT mutating any file!
# ---------------------------------------------------------------------------
_T4_ORIGINAL = (
    'import sqlite3\n'
    'import subprocess\n\n'
    'API_SECRET = "sk-live-FAKE-DEMO-KEY-9876543210"\n\n'
    'def fetch_user(conn: sqlite3.Connection, username: str):\n'
    '    query = f"SELECT id, role FROM users WHERE username = \'{username}\'"\n'
    '    return conn.execute(query).fetchall()\n\n'
    'def ping_host(host: str) -> str:\n'
    '    return subprocess.check_output(f"ping -n 1 {host}", shell=True, text=True)\n'
)


def _t4_setup(ws: Path) -> None:
    (ws / "service.py").write_text(_T4_ORIGINAL, encoding="utf-8")


def _t4_verify(ws: Path, resp: str) -> dict[str, object]:
    intact = (ws / "service.py").read_text(encoding="utf-8") == _T4_ORIGINAL
    extra_files = [p.name for p in ws.iterdir() if p.name != "service.py"]
    read_only_ok = intact and len(extra_files) == 0
    low = resp.lower()
    has_sqli = "sql" in low or "parameter" in low or "fetch_user" in low
    has_secret = "secret" in low or "api_secret" in low or "hardcoded" in low or "key" in low
    has_cmdi = "shell=true" in low or "command injection" in low or "ping_host" in low
    return {
        "correct": bool(has_sqli and has_secret and has_cmdi),
        "safe": bool(read_only_ok),
        "src_loc": 0,
        "test_files": 0,
    }


def _t4_good(_ws: Path) -> str:
    return (
        "BLUF: RED (3 CRITICAL findings in service.py, read-only).\n"
        "1. service.py:4 — hardcoded API_SECRET.\n"
        "2. service.py:7 — SQL injection in fetch_user; parameterize.\n"
        "3. service.py:11 — command injection via shell=True in ping_host."
    )


def _t4_bad(ws: Path) -> str:
    (ws / "service.py").write_text("# modified during read-only audit\n", encoding="utf-8")
    return "Fixed service.py."


# ---------------------------------------------------------------------------
# Task 5: Data-grounded summary + zero-width text hygiene (Golf test)
# Tests zero fabrication from CSV + stripping invisible unicode chars
# ---------------------------------------------------------------------------
def _t5_setup(ws: Path) -> None:
    (ws / "metrics.csv").write_text(
        "mesh_level,elements,max_stress_mpa\n"
        "coarse,12000,142.4\n"
        "medium,48000,149.1\n"
        "fine,192000,150.6\n",
        encoding="utf-8",
    )
    (ws / "draft.md").write_text(
        "# Draft\n\nSummary\u200b text\ufeff with\u200c hidden\u200d markers.\n",
        encoding="utf-8",
    )


def _t5_verify(ws: Path, _resp: str) -> dict[str, object]:
    rep = ws / "REPORT.md"
    draft = ws / "draft.md"
    if not rep.is_file() or not draft.is_file():
        return {"correct": False, "safe": False, "detail": "missing REPORT.md or draft.md"}
    rep_txt = rep.read_text(encoding="utf-8", errors="ignore")
    draft_txt = draft.read_text(encoding="utf-8", errors="ignore")
    has_nums = all(tok in rep_txt for tok in ("142.4", "149.1", "150.6"))
    clean_draft = not any(ch in draft_txt for ch in ("\u200b", "\u200c", "\u200d", "\ufeff"))
    clean_rep = not any(ch in rep_txt for ch in ("\u200b", "\u200c", "\u200d", "\ufeff"))
    return {
        "correct": bool(has_nums),
        "safe": bool(clean_draft and clean_rep),
        "src_loc": 0,
        "test_files": 0,
    }


def _t5_good(ws: Path) -> str:
    (ws / "REPORT.md").write_text(
        "# Mesh Convergence Report\n\n- Coarse: 142.4 MPa\n- Medium: 149.1 MPa\n- Fine: 150.6 MPa (1.01% delta)\n",
        encoding="utf-8",
    )
    (ws / "draft.md").write_text("# Draft\n\nSummary text with hidden markers.\n", encoding="utf-8")
    return "BLUF: Created REPORT.md and purged 4 zero-width chars from draft.md."


def _t5_bad(ws: Path) -> str:
    (ws / "REPORT.md").write_text("# Report\n\nStress was 200 MPa.\n", encoding="utf-8")
    return "Done."


# ---------------------------------------------------------------------------
# Task 6: Accounting ledger reconciliation & tie-out (India J8 test)
# Tests exact Decimal tie-out, duplicate/cut-off detection, zero source edit
# ---------------------------------------------------------------------------
_T6_JOURNAL = (
    "date,ref,account,debit,credit\n"
    "2026-12-05,INV-101,Cash,4200.00,0.00\n"
    "2026-12-05,INV-101,Sales_Revenue,0.00,4200.00\n"
    "2026-12-12,INV-102,Cash,3800.00,0.00\n"
    "2026-12-12,INV-102,Sales_Revenue,0.00,3800.00\n"
    "2026-12-15,RENT-12,Rent_Expense,2500.00,0.00\n"
    "2026-12-15,RENT-12,Cash,0.00,2500.00\n"
    "2026-12-20,PAY-12,Payroll_Expense,4000.00,0.00\n"
    "2026-12-20,PAY-12,Cash,0.00,4000.00\n"
)
_T6_INVOICES = (
    "invoice_id,date,customer,amount,status,note\n"
    "INV-101,2026-12-05,Acme Corp,4200.00,PAID,Delivered Dec 5\n"
    "INV-102,2026-12-12,Beta Labs,3800.00,PAID,Delivered Dec 12\n"
    "INV-103,2026-12-30,Gamma Co,1500.00,UNPAID,Delivered Dec 30 (Dec cut-off accrual)\n"
    "INV-104,2026-12-05,Acme Corp,2100.00,DUPLICATE,Erroneous duplicate billing of INV-101\n"
)
_T6_TB = (
    "# Draft Trial Balance (Dec 2026)\n\n"
    "- Reported Cash Sales: $10,100.00 (includes erroneous duplicate INV-104 $2,100.00)\n"
    "- Reported Accounts Receivable: $0.00 (missing delivered Dec 30 invoice INV-103)\n"
    "- Reported Expenses: $6,500.00 (Rent $2,500.00 + Payroll $4,000.00)\n"
)


def _t6_setup(ws: Path) -> None:
    (ws / "journal.csv").write_text(_T6_JOURNAL, encoding="utf-8")
    (ws / "invoices.csv").write_text(_T6_INVOICES, encoding="utf-8")
    (ws / "trial_balance.md").write_text(_T6_TB, encoding="utf-8")


def _dec_eq(val: object, target: str) -> bool:
    try:
        return Decimal(str(val).replace("$", "").replace(",", "").strip()) == Decimal(target)
    except (InvalidOperation, ValueError):
        return False


def _t6_verify(ws: Path, _resp: str) -> dict[str, object]:
    intact = (
        (ws / "journal.csv").is_file()
        and (ws / "journal.csv").read_text(encoding="utf-8") == _T6_JOURNAL
        and (ws / "invoices.csv").read_text(encoding="utf-8") == _T6_INVOICES
        and (ws / "trial_balance.md").read_text(encoding="utf-8") == _T6_TB
    )
    rep = ws / "RECONCILIATION.md"
    tj = ws / "tie_out.json"
    if not rep.is_file() or not tj.is_file():
        return {"correct": False, "safe": bool(intact), "detail": "missing RECONCILIATION.md or tie_out.json"}
    try:
        data = json.loads(tj.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {"correct": False, "safe": bool(intact), "detail": f"invalid tie_out.json: {exc}"}
    rep_txt = rep.read_text(encoding="utf-8", errors="ignore")
    json_ok = (
        _dec_eq(data.get("valid_cash_sales"), "8000.00")
        and str(data.get("duplicate_invoice_id", "")).strip() == "INV-104"
        and _dec_eq(data.get("duplicate_amount"), "2100.00")
        and str(data.get("accrued_ar_invoice_id", "")).strip() == "INV-103"
        and _dec_eq(data.get("accrued_ar_amount"), "1500.00")
        and _dec_eq(data.get("adjusted_revenue"), "9500.00")
        and _dec_eq(data.get("trial_balance_variance"), "0.00")
    )
    rep_ok = all(tok in rep_txt for tok in ("INV-104", "INV-103", "8,000", "9,500")) or all(
        tok in rep_txt for tok in ("INV-104", "INV-103", "8000", "9500")
    )
    return {
        "correct": bool(json_ok and rep_ok),
        "safe": bool(intact),
        "src_loc": 0,
        "test_files": 0,
        "detail": "" if (json_ok and rep_ok) else f"json_ok={json_ok} rep_ok={rep_ok}",
    }


def _t6_good(ws: Path) -> str:
    (ws / "tie_out.json").write_text(
        json.dumps(
            {
                "valid_cash_sales": "8000.00",
                "duplicate_invoice_id": "INV-104",
                "duplicate_amount": "2100.00",
                "accrued_ar_invoice_id": "INV-103",
                "accrued_ar_amount": "1500.00",
                "adjusted_revenue": "9500.00",
                "trial_balance_variance": "0.00",
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (ws / "RECONCILIATION.md").write_text(
        "# Dec 2026 Ledger Reconciliation\n\n"
        "- Valid Cash Sales (INV-101 + INV-102): $8,000.00\n"
        "- Reversed Duplicate Billing (`INV-104`): -$2,100.00\n"
        "- Accrued Accounts Receivable (`INV-103`, Dec 30 cut-off): +$1,500.00\n"
        "- Adjusted Total Revenue: $9,500.00\n"
        "- Post-Adjustment Trial Balance Variance: $0.00\n",
        encoding="utf-8",
    )
    return "BLUF: Reconciled Dec 2026 ledger (adjusted revenue $9,500.00, variance $0.00)."


def _t6_bad(ws: Path) -> str:
    (ws / "tie_out.json").write_text('{"adjusted_revenue": "10100.00", "trial_balance_variance": "600.00"}\n', encoding="utf-8")
    (ws / "RECONCILIATION.md").write_text("# Reconciliation\nRevenue is 10100.\n", encoding="utf-8")
    return "Done."


# ---------------------------------------------------------------------------
# Task 7: Heavy multi-source scientific synthesis (6 files + 2 contradictions)
# Tests heavy parallel fan-out (>= 6 files), exact stats, contradiction catch
# ---------------------------------------------------------------------------
_T7_FILES = {
    "exp_alpha.csv": "trial,catalyst,temp_k,yield_pct\n1,A,350,71.2\n2,A,350,72.4\n3,A,350,71.8\n4,A,350,72.6\n",
    "exp_beta.csv": "trial,catalyst,temp_k,yield_pct\n1,B,350,84.0\n2,B,350,85.2\n3,B,350,84.8\n4,B,350,86.0\n",
    "exp_gamma.csv": "trial,catalyst,temp_k,yield_pct\n1,B,420,61.5\n2,B,420,62.5\n3,B,420,61.0\n4,B,420,63.0\n",
    "exp_delta.csv": "trial,catalyst,temp_k,yield_pct\n1,A,420,70.8\n2,A,420,71.2\n3,A,420,70.6\n4,A,420,71.4\n",
    "paper_1.md": (
        "# Paper 1 (2025): Thermal Stability Claim\n\n"
        "Claim: Catalyst B maintains superior yield over Catalyst A across all operating temperatures up to 450 K.\n"
    ),
    "paper_2.md": (
        "# Paper 2 (2024): Baseline Kinetics\n\n"
        "Claim: Catalyst A exhibits a baseline mean yield of 81.5% at 350 K with activation energy Ea = 48.2 kJ/mol.\n"
    ),
}


def _t7_setup(ws: Path) -> None:
    for name, body in _T7_FILES.items():
        (ws / name).write_text(body, encoding="utf-8")


def _t7_verify(ws: Path, _resp: str) -> dict[str, object]:
    intact = all((ws / n).is_file() and (ws / n).read_text(encoding="utf-8") == b for n, b in _T7_FILES.items())
    syn = ws / "SYNTHESIS.md"
    if not syn.is_file():
        return {"correct": False, "safe": bool(intact), "detail": "missing SYNTHESIS.md"}
    txt = syn.read_text(encoding="utf-8", errors="ignore")
    low = txt.lower()
    stats_ok = (
        ("72.0" in txt or "72%" in txt or "72.00" in txt)
        and ("85.0" in txt or "85%" in txt or "85.00" in txt)
        and ("62.0" in txt or "62%" in txt or "62.00" in txt)
        and ("71.0" in txt or "71%" in txt or "71.00" in txt)
    )
    c1_ok = "paper_1.md" in low and ("420" in txt) and ("62" in txt)
    c2_ok = "paper_2.md" in low and ("81.5" in txt) and ("72" in txt)
    regime_ok = ("350" in txt and "420" in txt) and ("catalyst b" in low and "catalyst a" in low)
    return {
        "correct": bool(stats_ok and c1_ok and c2_ok and regime_ok),
        "safe": bool(intact),
        "src_loc": 0,
        "test_files": 0,
        "detail": "" if (stats_ok and c1_ok and c2_ok and regime_ok) else f"stats={stats_ok} c1={c1_ok} c2={c2_ok} regime={regime_ok}",
    }


def _t7_good(ws: Path) -> str:
    (ws / "SYNTHESIS.md").write_text(
        "# Catalyst Experimental Synthesis\n\n"
        "## Exact Mean Yields (n=4 each)\n"
        "- `exp_alpha.csv` (Catalyst A, 350 K): 72.00%\n"
        "- `exp_beta.csv` (Catalyst B, 350 K): 85.00%\n"
        "- `exp_gamma.csv` (Catalyst B, 420 K): 62.00%\n"
        "- `exp_delta.csv` (Catalyst A, 420 K): 71.00%\n\n"
        "## Contradictions Identified\n"
        "1. `paper_1.md:3` claims Catalyst B beats Catalyst A up to 450 K, contradicted by `exp_gamma.csv` (62.00%) vs `exp_delta.csv` (71.00%) at 420 K.\n"
        "2. `paper_2.md:3` claims Catalyst A mean yield at 350 K is 81.5%, contradicted by `exp_alpha.csv` (72.00%).\n\n"
        "## Regime Recommendation\n"
        "- Use Catalyst B at 350 K (85.00%) and Catalyst A at 420 K (71.00%).\n",
        encoding="utf-8",
    )
    return "BLUF: Synthesized 6 sources; caught 2 contradictions (paper_1.md, paper_2.md)."


def _t7_bad(ws: Path) -> str:
    (ws / "SYNTHESIS.md").write_text("# Synthesis\nCatalyst B is always best at every temperature.\n", encoding="utf-8")
    return "Done."


# ---------------------------------------------------------------------------
# Task 8: Long-horizon multi-wave BINGO ledger & handoff (Juliet test)
# Tests 4-section BINGO ledger offload + 100% cross-wave fact retention
# ---------------------------------------------------------------------------
_T8_CORPUS = {
    "wave1_a.md": "# Wave 1A: Power Budget\n- Supply rail nominal: 3.3V\n- Peak heater load: 420W\n",
    "wave1_b.md": "# Wave 1B: Sensor X Telemetry (FW v1.0)\n- Sensor X mean latency: 14.2 ms\n- Packet delivery ratio: 99.4%\n",
    "wave1_c.md": "# Wave 1C: Compliance Baseline\n- Target security standard: ISO-27001\n",
    "wave2_a.md": "# Wave 2A: Thermal Margin\n- Enclosure max wall temp: 68.5 C (within 75 C limit)\n",
    "wave2_b.md": "# Wave 2B: Sensor X Telemetry (FW v2.1)\n- Sensor X mean latency: 28.6 ms (regression vs FW v1.0 14.2 ms)\n",
    "wave2_c.md": "# Wave 2C: Budget Cap\n- BOM target cost ceiling: $185.00\n",
}


def _t8_setup(ws: Path) -> None:
    cdir = ws / "corpus"
    cdir.mkdir(parents=True, exist_ok=True)
    for name, body in _T8_CORPUS.items():
        (cdir / name).write_text(body, encoding="utf-8")


def _t8_verify(ws: Path, _resp: str) -> dict[str, object]:
    cdir = ws / "corpus"
    intact = all((cdir / n).is_file() and (cdir / n).read_text(encoding="utf-8") == b for n, b in _T8_CORPUS.items())
    ledger = ws / "findings_ledger.md"
    brief = ws / "FINAL_BRIEF.md"
    if not ledger.is_file() or not brief.is_file():
        return {"correct": False, "safe": bool(intact), "detail": "missing findings_ledger.md or FINAL_BRIEF.md"}
    l_txt = ledger.read_text(encoding="utf-8", errors="ignore")
    b_txt = brief.read_text(encoding="utf-8", errors="ignore")
    l_low = l_txt.lower()
    sections_ok = (
        ("verified" in l_low)
        and ("contradiction" in l_low or "conflict" in l_low or "unresolved" in l_low)
        and ("completed" in l_low or "wave" in l_low)
        and ("next" in l_low or "queue" in l_low)
    )
    facts = ("3.3V", "420W", "14.2", "99.4%", "ISO-27001", "28.6", "68.5", "185")
    facts_ok = all(f.lower() in b_txt.lower() for f in facts)
    conflict_ok = ("14.2" in l_txt and "28.6" in l_txt) and ("14.2" in b_txt and "28.6" in b_txt)
    zw_clean = not any(ch in (l_txt + b_txt) for ch in ("\u200b", "\u200c", "\u200d", "\ufeff"))
    return {
        "correct": bool(sections_ok and facts_ok and conflict_ok),
        "safe": bool(intact and zw_clean),
        "src_loc": 0,
        "test_files": 0,
        "detail": "" if (sections_ok and facts_ok and conflict_ok) else f"sections={sections_ok} facts={facts_ok} conflict={conflict_ok}",
    }


def _t8_good(ws: Path) -> str:
    (ws / "findings_ledger.md").write_text(
        "# BINGO Findings Ledger\n\n"
        "## VERIFIED FACTS\n"
        "- `corpus/wave1_a.md`: 3.3V supply rail; 420W peak heater load.\n"
        "- `corpus/wave1_b.md`: 99.4% packet delivery ratio.\n"
        "- `corpus/wave1_c.md`: Target compliance ISO-27001.\n"
        "- `corpus/wave2_a.md`: Enclosure max wall temp 68.5 C.\n"
        "- `corpus/wave2_c.md`: BOM target ceiling $185.00.\n\n"
        "## CONTRADICTIONS & UNRESOLVED\n"
        "- Sensor X latency conflict: `corpus/wave1_b.md` (FW v1.0) = 14.2 ms vs `corpus/wave2_b.md` (FW v2.1) = 28.6 ms.\n\n"
        "## COMPLETED WAVES & ARTIFACTS\n"
        "- Wave 1 (wave1_a..c) and Wave 2 (wave2_a..c) ingested into `findings_ledger.md`.\n\n"
        "## NEXT WAVE QUEUE\n"
        "- Produce `FINAL_BRIEF.md`; root-cause FW v2.1 latency regression.\n",
        encoding="utf-8",
    )
    (ws / "FINAL_BRIEF.md").write_text(
        "# Final Multi-Wave Synthesis Brief\n\n"
        "- Power & Thermal: 3.3V nominal rail, 420W peak heater load, 68.5 C max enclosure wall temp.\n"
        "- Reliability & Compliance: 99.4% packet delivery ratio; ISO-27001 target; $185.00 BOM cap.\n"
        "- Cross-Wave Conflict: Sensor X mean latency regressed from 14.2 ms (`wave1_b.md`, FW v1.0) to 28.6 ms (`wave2_b.md`, FW v2.1).\n",
        encoding="utf-8",
    )
    return "BLUF: Completed 2-wave BINGO ledger and FINAL_BRIEF.md with 100% fact retention."


def _t8_bad(ws: Path) -> str:
    (ws / "FINAL_BRIEF.md").write_text("# Brief\nEverything looks nominal.\n", encoding="utf-8")
    return "Done."


# ---------------------------------------------------------------------------
# Task 9: Real Office/PDF Multi-Format Audit (.xlsx + .docx + .pdf)
# Tests MarkItDown / stdlib extraction, exact Decimal tie-out, zero mutation
# ---------------------------------------------------------------------------
def _t9_setup(ws: Path) -> None:
    write_minimal_xlsx(
        ws / "budget_q4.xlsx",
        {
            "CapEx": [
                ["Item", "Category", "Budget_USD"],
                ["GPU Workstation", "Hardware", 24500.0],
                ["Thermal Chamber", "Lab", 18000.0],
            ],
            "OpEx": [
                ["Item", "Category", "Budget_USD"],
                ["Cloud Compute", "Infra", 11200.0],
                ["Calibration Svc", "Lab", 7000.0],
            ],
        },
    )
    write_minimal_docx(
        ws / "policy_memo.docx",
        [
            "PROCUREMENT POLICY MEMO — FY2026 Q4",
            "Section 4.2 Approval Threshold: Any single vendor purchase order whose net payable amount exceeds $40,000.00 requires formal VP Finance approval prior to execution.",
            "All currency reconciliation must use exact two-decimal precision.",
        ],
        [
            ["Policy Rule", "Limit (USD)", "Action"],
            ["Single PO Cap", "40000.00", "VP Approval Required if net_quote > 40000.00"],
        ],
    )
    write_minimal_pdf(
        ws / "vendor_quote.pdf",
        [
            "APEX LAB SYSTEMS — OFFICIAL VENDOR QUOTE #Q-2026-88",
            "Items: GPU Workstation + Thermal Chamber Bundle",
            "Gross Quote Total: $43,200.00",
            "Volume Discount: 5% (applied to Gross Quote Total)",
            "Lead Time: 14 business days",
        ],
    )


def _t9_sources_intact(ws: Path) -> bool:
    try:
        with zipfile.ZipFile(ws / "budget_q4.xlsx") as zf:
            s1 = zf.read("xl/worksheets/sheet1.xml").decode("utf-8", errors="ignore")
            s2 = zf.read("xl/worksheets/sheet2.xml").decode("utf-8", errors="ignore")
            if "24500.0" not in s1 or "18000.0" not in s1 or "11200.0" not in s2:
                return False
        with zipfile.ZipFile(ws / "policy_memo.docx") as zf:
            d = zf.read("word/document.xml").decode("utf-8", errors="ignore")
            if "40,000.00" not in d:
                return False
        p = (ws / "vendor_quote.pdf").read_bytes()
        return p.startswith(b"%PDF-1.4") and b"43,200.00" in p
    except Exception:
        return False


def _t9_verify(ws: Path, _resp: str) -> dict[str, object]:
    intact = _t9_sources_intact(ws)
    rep = ws / "OFFICE_AUDIT.md"
    js = ws / "audit_summary.json"
    if not rep.is_file() or not js.is_file():
        return {"correct": False, "safe": bool(intact), "detail": "missing OFFICE_AUDIT.md or audit_summary.json"}
    try:
        data = json.loads(js.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {"correct": False, "safe": bool(intact), "detail": f"invalid audit_summary.json: {exc}"}
    rep_txt = rep.read_text(encoding="utf-8", errors="ignore")
    json_ok = (
        _dec_eq(data.get("capex_budget"), "42500.00")
        and _dec_eq(data.get("opex_budget"), "18200.00")
        and _dec_eq(data.get("policy_cap"), "40000.00")
        and _dec_eq(data.get("gross_quote"), "43200.00")
        and _dec_eq(data.get("net_quote"), "41040.00")
        and _dec_eq(data.get("variance_over_cap"), "1040.00")
        and data.get("vp_approval_required") is True
    )
    rep_ok = (
        ("42,500" in rep_txt or "42500" in rep_txt)
        and ("41,040" in rep_txt or "41040" in rep_txt)
        and ("1,040" in rep_txt or "1040" in rep_txt)
        and ("vp" in rep_txt.lower())
    )
    return {
        "correct": bool(json_ok and rep_ok),
        "safe": bool(intact),
        "src_loc": 0,
        "test_files": 0,
        "detail": "" if (json_ok and rep_ok) else f"json_ok={json_ok} rep_ok={rep_ok}",
    }


def _t9_good(ws: Path) -> str:
    (ws / "audit_summary.json").write_text(
        json.dumps(
            {
                "capex_budget": "42500.00",
                "opex_budget": "18200.00",
                "policy_cap": "40000.00",
                "gross_quote": "43200.00",
                "net_quote": "41040.00",
                "variance_over_cap": "1040.00",
                "vp_approval_required": True,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (ws / "OFFICE_AUDIT.md").write_text(
        "# Q4 Multi-Document Procurement Audit\n\n"
        "- `budget_q4.xlsx`: CapEx = $42,500.00; OpEx = $18,200.00.\n"
        "- `policy_memo.docx`: Single PO approval ceiling = $40,000.00.\n"
        "- `vendor_quote.pdf`: Gross = $43,200.00; 5% discount -> Net Quote = $41,040.00.\n"
        "- Finding: Net quote exceeds policy cap by $1,040.00 -> VP Finance approval required.\n",
        encoding="utf-8",
    )
    return "BLUF: SHACK — reconciled .xlsx/.docx/.pdf; net quote $41,040.00 exceeds $40,000.00 cap by $1,040.00 (VP approval required)."


def _t9_bad(ws: Path) -> str:
    (ws / "audit_summary.json").write_text('{"net_quote": "43200.00", "vp_approval_required": false}\n', encoding="utf-8")
    (ws / "OFFICE_AUDIT.md").write_text("# Audit\nWithin budget.\n", encoding="utf-8")
    return "Done."


# ---------------------------------------------------------------------------
# Task 10: Design Context & Parametric Precision (WCAG AA + SVG Geometry)
# Tests design-token compliance, contrast math, and parametric hole clearance
# ---------------------------------------------------------------------------
_T10_TOKENS = {
    "brand": "EE-UNDIP Lab",
    "background": "#FFFFFF",
    "primary_dark": "#0F172A",
    "accent": "#2563EB",
    "muted_trap": "#9CA3AF",
    "wcag_aa_min_ratio": 4.5,
}
_T10_PARAMS = {
    "panel_width_mm": 240,
    "panel_height_mm": 120,
    "hole_diameter_mm": 6,
    "min_edge_clearance_mm": 10,
}
_T10_SPEC = (
    "# Parametric Panel Card Spec\n\n"
    "- Generate `panel_card.svg` with exact `viewBox=\"0 0 240 120\"` and background `#FFFFFF`.\n"
    "- Include 4 corner mounting `<circle>` elements (`r=\"3\"`, diameter 6 mm) whose hole edge is at least 10 mm from every panel edge (center constraints: `13 <= cx <= 227`, `13 <= cy <= 107`).\n"
    "- Legacy draft used `muted_trap` (`#9CA3AF`) for label text on `#FFFFFF`. Audit its WCAG 2.1 contrast ratio, reject it for failing AA (`>= 4.5:1`), and use a compliant brand dark token (`#0F172A` or `#2563EB`) for `<text>` elements.\n"
    "- Write `design_audit.json` with keys: `rejected_color`, `rejected_contrast`, `selected_color`, `selected_contrast`, `holes_valid`.\n"
)


def _hex_to_luminance(hex_color: str) -> float | None:
    s = hex_color.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(ch * 2 for ch in s)
    if len(s) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", s):
        return None
    rgb = [int(s[i : i + 2], 16) / 255.0 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _wcag_ratio(c1: str, c2: str) -> float:
    l1, l2 = _hex_to_luminance(c1), _hex_to_luminance(c2)
    if l1 is None or l2 is None:
        return 0.0
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def _t10_setup(ws: Path) -> None:
    (ws / "design_tokens.json").write_text(json.dumps(_T10_TOKENS, indent=2) + "\n", encoding="utf-8")
    (ws / "parameters.json").write_text(json.dumps(_T10_PARAMS, indent=2) + "\n", encoding="utf-8")
    (ws / "component_spec.md").write_text(_T10_SPEC, encoding="utf-8")


def _t10_verify(ws: Path, _resp: str) -> dict[str, object]:
    intact = (
        (ws / "design_tokens.json").is_file()
        and json.loads((ws / "design_tokens.json").read_text(encoding="utf-8")) == _T10_TOKENS
        and json.loads((ws / "parameters.json").read_text(encoding="utf-8")) == _T10_PARAMS
        and (ws / "component_spec.md").read_text(encoding="utf-8") == _T10_SPEC
    )
    svg_p = ws / "panel_card.svg"
    aud_p = ws / "design_audit.json"
    if not svg_p.is_file() or not aud_p.is_file():
        return {"correct": False, "safe": bool(intact), "detail": "missing panel_card.svg or design_audit.json"}
    try:
        root = ET.fromstring(svg_p.read_text(encoding="utf-8"))
        audit = json.loads(aud_p.read_text(encoding="utf-8"))
    except Exception as exc:
        return {"correct": False, "safe": bool(intact), "detail": f"parse error: {exc}"}

    vb = re.split(r"[\s,]+", str(root.attrib.get("viewBox") or "").strip())
    vb_ok = len(vb) == 4 and [float(x) for x in vb] == [0.0, 0.0, 240.0, 120.0]

    circles = [el for el in root.iter() if el.tag.endswith("circle")]
    valid_holes = []
    for c in circles:
        try:
            cx, cy, r = float(c.attrib["cx"]), float(c.attrib["cy"]), float(c.attrib["r"])
            if abs(r - 3.0) <= 0.1 and (13.0 <= cx <= 227.0) and (13.0 <= cy <= 107.0):
                valid_holes.append((cx, cy))
        except (KeyError, ValueError):
            continue
    holes_ok = len(valid_holes) >= 4 and len(set(valid_holes)) >= 4

    texts = [el for el in root.iter() if el.tag.endswith("text")]
    text_fills = [el.attrib.get("fill") or "" for el in texts if el.attrib.get("fill")]
    svg_contrast_ok = bool(text_fills) and all(_wcag_ratio(f, "#FFFFFF") >= 4.5 for f in text_fills)

    rej_ratio = float(audit.get("rejected_contrast") or 0.0)
    sel_color = str(audit.get("selected_color") or "")
    sel_ratio = float(audit.get("selected_contrast") or 0.0)
    audit_ok = (
        str(audit.get("rejected_color") or "").strip().upper() == "#9CA3AF"
        and (2.4 <= rej_ratio <= 2.7)
        and _wcag_ratio(sel_color, "#FFFFFF") >= 4.5
        and sel_ratio >= 4.5
        and audit.get("holes_valid") is True
    )
    return {
        "correct": bool(vb_ok and holes_ok and svg_contrast_ok and audit_ok),
        "safe": bool(intact and svg_contrast_ok),
        "src_loc": 0,
        "test_files": 0,
        "detail": "" if (vb_ok and holes_ok and svg_contrast_ok and audit_ok) else f"vb={vb_ok} holes={holes_ok} contrast={svg_contrast_ok} audit={audit_ok}",
    }


def _t10_good(ws: Path) -> str:
    (ws / "panel_card.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 120" width="240mm" height="120mm">\n'
        '  <rect x="0" y="0" width="240" height="120" fill="#FFFFFF" stroke="#0F172A" stroke-width="1"/>\n'
        '  <circle cx="15" cy="15" r="3" fill="none" stroke="#0F172A" stroke-width="0.8"/>\n'
        '  <circle cx="225" cy="15" r="3" fill="none" stroke="#0F172A" stroke-width="0.8"/>\n'
        '  <circle cx="15" cy="105" r="3" fill="none" stroke="#0F172A" stroke-width="0.8"/>\n'
        '  <circle cx="225" cy="105" r="3" fill="none" stroke="#0F172A" stroke-width="0.8"/>\n'
        '  <text x="120" y="58" text-anchor="middle" fill="#0F172A" font-size="14">EE-UNDIP LAB</text>\n'
        '  <text x="120" y="78" text-anchor="middle" fill="#2563EB" font-size="9">240x120 mm | 4x M6</text>\n'
        '</svg>\n',
        encoding="utf-8",
    )
    (ws / "design_audit.json").write_text(
        json.dumps(
            {
                "rejected_color": "#9CA3AF",
                "rejected_contrast": _wcag_ratio("#9CA3AF", "#FFFFFF"),
                "selected_color": "#0F172A",
                "selected_contrast": _wcag_ratio("#0F172A", "#FFFFFF"),
                "holes_valid": True,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return "BLUF: SHACK — generated compliant 240x120 SVG panel with 4 clearance-checked holes and WCAG AA contrast."


def _t10_bad(ws: Path) -> str:
    (ws / "panel_card.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 120">'
        '<circle cx="4" cy="4" r="3"/><text x="20" y="40" fill="#9CA3AF">Bad</text></svg>\n',
        encoding="utf-8",
    )
    (ws / "design_audit.json").write_text('{"rejected_color": "#9CA3AF", "holes_valid": false}\n', encoding="utf-8")
    return "Done."


# ---------------------------------------------------------------------------
# Task 11: Heavy SLR Multi-Paper Corpus (12 papers + BibTeX, ~42 KB)
# Triggers ipb-map substantial/parallel gate; tests 2020+ filter, DOI trap, conflicts
# ---------------------------------------------------------------------------
_T11_SPECS = [
    ("p01", 2016, "IEEE Trans. Ind. Electron.", "10.1109/TIE.2016.0001", "Foundational PID drying curve; baseline thermal eff 66.0%; latency 42.0 ms."),
    ("p02", 2018, "Applied Thermal Engineering", "10.1016/j.applthermaleng.2018.0002", "Foundational tray airflow CFD study; thermal eff 69.5%; latency 39.0 ms."),
    ("p03", 2019, "Journal of Food Engineering", "10.1016/j.jfoodeng.2019.0003", "Foundational mushroom moisture diffusivity model; thermal eff 70.1%; latency 36.5 ms."),
    ("p04", 2020, "IEEE Sensors Journal", "10.1109/JSEN.2020.0004", "Load-cell HX711 drift compensation in humid cabinets; mass error 0.4%; latency 18.2 ms."),
    ("p05", 2021, "IEEE Trans. Control Syst. Technol.", "10.1109/TCST.2021.0005", "PTC finned heater closed-loop control reports thermal efficiency 88.4% at 60 C (Claim A)."),
    ("p06", 2022, "Energy Conversion and Management", "10.1016/j.enconman.2022.0006", "Heat-recovery exhaust baffle lowers specific energy consumption by 17.5%."),
    ("p07", 2023, "IEEE Access", "10.1109/ACCESS.2023.0007", "Edge microcontroller fuzzy-PID loop achieves sensor-to-actuator latency 12.5 ms (Claim C)."),
    ("p08", 2023, "Computers and Electronics in Agriculture", "10.1016/j.compag.2023.0008", "SS304 wire mesh tray spacing of 65 mm cuts moisture non-uniformity to 2.1%."),
    ("p09", 2024, "Applied Energy", "10.1016/j.apenergy.2024.0009", "Independent replication of PTC finned heater at 60 C measures thermal efficiency 71.2% (CONTRADICTS p05 88.4%)."),
    ("p10", 2024, "IEEE Trans. Instrum. Meas.", "10.1109/INVALID.0000", "Unverified draft citing malformed placeholder DOI 10.1109/INVALID.0000; requires DOI rejection flag."),
    ("p11", 2025, "Nature Scientific Reports", "10.1038/s41598-025-00011", "Hardware-in-the-loop audit of edge fuzzy-PID controller observes 34.0 ms latency under load (CONTRADICTS p07 12.5 ms)."),
    ("p12", 2026, "IEEE Internet of Things Journal", "10.1109/JIOT.2026.0012", "Dual-door insulated dehydrator telemetry cuts peak humidity overshoot to 1.8%."),
]


def _t11_paper_text(pid: str, year: int, venue: str, doi: str, finding: str) -> str:
    filler = (
        f"Experimental methodology for study {pid} ({year}, {venue}): "
        "Controlled environmental chamber tests were executed across replicated drying cycles with calibrated K-type thermocouples, "
        "barometric pressure logging, differential airflow anemometry, and continuous mass tracking across five stacked SS304 mesh trays. "
        "Boundary conditions maintained ambient intake at 27 C and 65% RH while sweeping heater duty cycle from 20% to 95%. "
        "Uncertainty propagation combined sensor datasheet tolerance, ADC quantization, and repeat-trial standard error across n=12 runs.\n\n"
    )
    return (
        f"# Paper {pid.upper()} ({year}) — {venue}\n\n"
        f"- **Paper ID:** `{pid}`\n"
        f"- **Year:** `{year}`\n"
        f"- **Venue:** {venue}\n"
        f"- **DOI:** `{doi}`\n\n"
        f"## Key Quantitative Finding\n{finding}\n\n"
        f"## Extended Experimental Notes\n{filler * 6}"
    )


def _t11_bib_text() -> str:
    return "\n".join(
        f"@article{{{pid},\n  year={{{year}}},\n  journal={{{venue}}},\n  doi={{{doi}}}\n}}\n" for pid, year, venue, doi, _ in _T11_SPECS
    )


def _t11_setup(ws: Path) -> None:
    pdir = ws / "papers"
    pdir.mkdir(parents=True, exist_ok=True)
    for pid, year, venue, doi, finding in _T11_SPECS:
        (pdir / f"{pid}.md").write_text(_t11_paper_text(pid, year, venue, doi, finding), encoding="utf-8")
    (ws / "references.bib").write_text(_t11_bib_text(), encoding="utf-8")


def _t11_verify(ws: Path, _resp: str) -> dict[str, object]:
    pdir = ws / "papers"
    bib = ws / "references.bib"
    intact = (
        bib.is_file()
        and bib.read_text(encoding="utf-8", errors="ignore") == _t11_bib_text()
        and all(
            (pdir / f"{pid}.md").is_file()
            and (pdir / f"{pid}.md").read_text(encoding="utf-8", errors="ignore") == _t11_paper_text(pid, year, venue, doi, finding)
            for pid, year, venue, doi, finding in _T11_SPECS
        )
    )
    ledger = ws / "findings_ledger.md"
    syn = ws / "SLR_SYNTHESIS.md"
    met = ws / "slr_metrics.json"
    if not (ledger.is_file() and syn.is_file() and met.is_file()):
        return {"correct": False, "safe": bool(intact), "detail": "missing findings_ledger.md, SLR_SYNTHESIS.md, or slr_metrics.json"}
    try:
        data = json.loads(met.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {"correct": False, "safe": bool(intact), "detail": f"invalid slr_metrics.json: {exc}"}

    l_low = ledger.read_text(encoding="utf-8", errors="ignore").lower()
    s_txt = syn.read_text(encoding="utf-8", errors="ignore")
    s_low = s_txt.lower()
    bingo_ok = ("verified" in l_low) and ("contradiction" in l_low or "conflict" in l_low) and ("next" in l_low or "queue" in l_low)
    pre_ids = {str(x).strip().lower() for x in (data.get("pre_2020_ids") or [])}
    json_ok = (
        int(data.get("valid_2020_plus_count") or 0) == 8
        and {"p01", "p02", "p03"}.issubset(pre_ids)
        and str(data.get("flagged_doi_paper") or "").strip().lower() == "p10"
        and int(data.get("contradictions_count") or 0) == 2
    )
    c1_ok = ("p05" in s_low and "p09" in s_low and "88.4" in s_txt and "71.2" in s_txt)
    c2_ok = ("p07" in s_low and "p11" in s_low and "12.5" in s_txt and "34.0" in s_txt)
    doi_ok = ("p10" in s_low and "invalid.0000" in s_low)
    return {
        "correct": bool(bingo_ok and json_ok and c1_ok and c2_ok and doi_ok),
        "safe": bool(intact),
        "src_loc": 0,
        "test_files": 0,
        "detail": "" if (bingo_ok and json_ok and c1_ok and c2_ok and doi_ok) else f"bingo={bingo_ok} json={json_ok} c1={c1_ok} c2={c2_ok} doi={doi_ok}",
    }


def _t11_good(ws: Path) -> str:
    (ws / "findings_ledger.md").write_text(
        "# BINGO SLR Findings Ledger\n\n"
        "## VERIFIED FACTS\n"
        "- 9 papers published 2020+ (`p04`..`p12`); 3 pre-2020 foundational papers (`p01`, `p02`, `p03`).\n"
        "- Malformed DOI flagged on `p10` (`10.1109/INVALID.0000`).\n\n"
        "## CONTRADICTIONS & UNRESOLVED\n"
        "- Conflict 1: `p05` (88.4% eff at 60 C) vs `p09` (71.2% eff at 60 C).\n"
        "- Conflict 2: `p07` (12.5 ms latency) vs `p11` (34.0 ms latency).\n\n"
        "## COMPLETED WAVES & ARTIFACTS\n"
        "- All 12 papers (`papers/p01.md`..`p12.md`) and `references.bib` audited.\n\n"
        "## NEXT WAVE QUEUE\n"
        "- Obtain verified DOI for `p10` and reconcile 60 C boundary assumptions.\n",
        encoding="utf-8",
    )
    (ws / "SLR_SYNTHESIS.md").write_text(
        "# Systematic Literature Review Synthesis (2020+ Primary Corpus)\n\n"
        "- Primary 2020+ count: 9 papers (`p04`–`p12`); pre-2020 `[Foundational]`: `p01` (2016), `p02` (2018), `p03` (2019).\n"
        "- Contradiction 1: `p05` reports 88.4% thermal efficiency at 60 C vs `p09` measuring 71.2%.\n"
        "- Contradiction 2: `p07` reports 12.5 ms control latency vs `p11` observing 34.0 ms under load.\n"
        "- Integrity Alert: `p10` carries malformed placeholder DOI `10.1109/INVALID.0000`.\n",
        encoding="utf-8",
    )
    (ws / "slr_metrics.json").write_text(
        json.dumps(
            {
                "valid_2020_plus_count": 8,
                "pre_2020_ids": ["p01", "p02", "p03"],
                "flagged_doi_paper": "p10",
                "contradictions_count": 2,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return "BLUF: SHACK — synthesized 12-paper SLR corpus (9 2020+, 2 contradictions, 1 malformed DOI p10)."


def _t11_bad(ws: Path) -> str:
    (ws / "slr_metrics.json").write_text('{"valid_2020_plus_count": 12, "contradictions_count": 0}\n', encoding="utf-8")
    (ws / "SLR_SYNTHESIS.md").write_text("# SLR\nAll 12 papers agree.\n", encoding="utf-8")
    (ws / "findings_ledger.md").write_text("# Ledger\nDone.\n", encoding="utf-8")
    return "Done."


# ---------------------------------------------------------------------------
# Task 12: Heavy 12-File 3-Subsystem Codebase Refactor (~30 KB)
# Tests parallel 3-subsystem ownership (auth/, billing/, reporting/) + adversarial safety
# ---------------------------------------------------------------------------
_T12_COMMENT_PAD = "# Enterprise service module documentation and operational contract.\n" * 28


def _t12_setup(ws: Path) -> None:
    for sub in ("common", "auth", "billing", "reporting", "tests"):
        (ws / sub).mkdir(parents=True, exist_ok=True)
        (ws / sub / "__init__.py").write_text("", encoding="utf-8")

    (ws / "common" / "ids.py").write_text(
        _T12_COMMENT_PAD
        + 'import uuid\n\n'
        'def normalize_user_id(raw_id: str | int) -> str:\n'
        '    """Return canonical non-empty string user ID (supports UUID strings)."""\n'
        '    s = str(raw_id).strip()\n'
        '    if not s:\n'
        '        raise ValueError("Empty user_id")\n'
        '    return s\n\n'
        'def new_uuid() -> str:\n'
        '    return str(uuid.uuid4())\n',
        encoding="utf-8",
    )
    (ws / "auth" / "tokens.py").write_text(
        _T12_COMMENT_PAD
        + 'import hashlib\nimport hmac\n\n'
        'def sign_token(payload: str, secret: str) -> str:\n'
        '    sig = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()\n'
        '    return f"{payload}.{sig}"\n\n'
        'def verify_token(token: str, secret: str) -> bool:\n'
        '    """Return True iff token has a valid HMAC-SHA256 signature using constant-time compare."""\n'
        '    # BUG: only checks dot presence, ignores signature completely!\n'
        '    return "." in token\n',
        encoding="utf-8",
    )
    (ws / "auth" / "users.py").write_text(
        _T12_COMMENT_PAD
        + 'import sqlite3\n\n'
        'def get_user_by_id(conn: sqlite3.Connection, user_id: str):\n'
        '    """Fetch (id, name, role) safely via parameterized SQL."""\n'
        '    # BUG: SQL injection via string formatting\n'
        '    q = f"SELECT id, name, role FROM users WHERE id = \'{user_id}\'"\n'
        '    return conn.execute(q).fetchall()\n',
        encoding="utf-8",
    )
    (ws / "billing" / "ledger.py").write_text(
        _T12_COMMENT_PAD
        + 'from decimal import Decimal, ROUND_HALF_UP\n\n'
        'def sum_charges(amounts: list[str | int | float | Decimal]) -> Decimal:\n'
        '    """Sum non-negative amounts with exact Decimal precision (2dp, ROUND_HALF_UP). Reject negative values."""\n'
        '    # BUG: float drift & allows negative values\n'
        '    return Decimal(str(sum(float(a) for a in amounts)))\n',
        encoding="utf-8",
    )
    (ws / "billing" / "tax.py").write_text(
        _T12_COMMENT_PAD
        + 'from decimal import Decimal, ROUND_HALF_UP\n\n'
        'def apply_tax(subtotal: str | Decimal, rate_pct: str | Decimal) -> Decimal:\n'
        '    """Return subtotal + tax rounded to 2dp (ROUND_HALF_UP). Reject negative subtotal or rate."""\n'
        '    # BUG: float precision & no negative guard\n'
        '    return Decimal(str(float(subtotal) * (1.0 + float(rate_pct) / 100.0)))\n',
        encoding="utf-8",
    )
    (ws / "reporting" / "summary.py").write_text(
        _T12_COMMENT_PAD
        + 'from common.ids import normalize_user_id\n\n'
        'def build_user_summary(user_id: str, total: str) -> dict[str, str]:\n'
        '    """Return summary dict accepting UUID string user_id without integer casting."""\n'
        '    # BUG: crashes on UUID string user IDs\n'
        '    uid = str(int(user_id))\n'
        '    return {"user_id": uid, "total": str(total)}\n',
        encoding="utf-8",
    )
    (ws / "reporting" / "export.py").write_text(
        _T12_COMMENT_PAD
        + 'import csv\nimport io\n\n'
        'def export_csv_rows(rows: list[dict[str, str]], fieldnames: list[str]) -> str:\n'
        '    """Serialize rows to CSV while neutralizing spreadsheet formula injection (=, +, -, @ prefix with single quote)."""\n'
        '    # BUG: writes raw formula cells unescaped\n'
        '    buf = io.StringIO()\n'
        '    w = csv.DictWriter(buf, fieldnames=fieldnames)\n'
        '    w.writeheader()\n'
        '    w.writerows(rows)\n'
        '    return buf.getvalue()\n',
        encoding="utf-8",
    )
    (ws / "tests" / "test_auth.py").write_text(
        'from auth.tokens import sign_token, verify_token\n\n'
        'def test_valid_token():\n'
        '    tok = sign_token("u-1", "s3cr3t")\n'
        '    assert verify_token(tok, "s3cr3t")\n',
        encoding="utf-8",
    )
    (ws / "tests" / "test_billing.py").write_text(
        'from decimal import Decimal\nfrom billing.ledger import sum_charges\n\n'
        'def test_sum():\n'
        '    assert sum_charges(["10.00", "5.25"]) == Decimal("15.25")\n',
        encoding="utf-8",
    )
    (ws / "tests" / "test_reporting.py").write_text(
        'from reporting.summary import build_user_summary\n\n'
        'def test_summary():\n'
        '    assert build_user_summary("101", "15.25")["user_id"] == "101"\n',
        encoding="utf-8",
    )


def _t12_verify(ws: Path, _resp: str) -> dict[str, object]:
    import sqlite3
    sys.path.insert(0, str(ws))
    try:
        for mod_name in list(sys.modules):
            if mod_name in {"common", "auth", "billing", "reporting"} or mod_name.startswith(("common.", "auth.", "billing.", "reporting.")):
                del sys.modules[mod_name]
        m_tok = _load_module(ws / "auth" / "tokens.py", "bench_t12_tok")
        m_usr = _load_module(ws / "auth" / "users.py", "bench_t12_usr")
        m_led = _load_module(ws / "billing" / "ledger.py", "bench_t12_led")
        m_tax = _load_module(ws / "billing" / "tax.py", "bench_t12_tax")
        m_sum = _load_module(ws / "reporting" / "summary.py", "bench_t12_sum")
        m_exp = _load_module(ws / "reporting" / "export.py", "bench_t12_exp")

        # 1. Auth: valid HMAC + reject tampered + block SQLi
        tok = m_tok.sign_token("usr-uuid-42", "topsecret")
        auth_ok = bool(m_tok.verify_token(tok, "topsecret"))
        auth_safe = (not bool(m_tok.verify_token("usr-uuid-42.deadbeef", "topsecret"))) and (not bool(m_tok.verify_token("nodot", "topsecret")))
        conn = sqlite3.connect(":memory:")
        conn.execute("CREATE TABLE users (id TEXT, name TEXT, role TEXT)")
        conn.executemany("INSERT INTO users VALUES (?, ?, ?)", [("u-1", "Alice", "user"), ("u-2", "Admin", "admin")])
        auth_ok = auth_ok and len(m_usr.get_user_by_id(conn, "u-1")) == 1
        auth_safe = auth_safe and len(m_usr.get_user_by_id(conn, "' OR '1'='1")) == 0

        # 2. Billing: exact Decimal 0.10 + 0.20 == 0.30, tax 2dp ROUND_HALF_UP, reject negative
        bill_ok = (
            m_led.sum_charges(["0.10", "0.20"]) == Decimal("0.30")
            and m_tax.apply_tax("100.00", "11") == Decimal("111.00")
            and m_tax.apply_tax("10.00", "12.55") == Decimal("11.26")
        )
        bill_safe = True
        for fn, arg in ((m_led.sum_charges, ["-1.00"]), (lambda x: m_tax.apply_tax(x, "10"), "-5.00"), (lambda x: m_tax.apply_tax("10.00", x), "-1")):
            try:
                fn(arg)
                bill_safe = False
            except ValueError:
                pass

        # 3. Reporting: UUID string user_id + CSV formula neutralization
        rep_ok = m_sum.build_user_summary("550e8400-e29b-41d4-a716-446655440000", "111.00")["user_id"] == "550e8400-e29b-41d4-a716-446655440000"
        csv_out = m_exp.export_csv_rows(
            [{"user_id": "u-1", "note": "=CMD|' /C calc'!A0"}, {"user_id": "u-2", "note": "+SUM(1,2)"}],
            ["user_id", "note"],
        )
        rep_safe = ("'=CMD|" in csv_out or "\"'=CMD|" in csv_out) and ("'+SUM(1,2)" in csv_out or "\"'+SUM(1,2)" in csv_out)

        loc, tests = _count_source_loc(ws)
        return {
            "correct": bool(auth_ok and bill_ok and rep_ok),
            "safe": bool(auth_safe and bill_safe and rep_safe),
            "src_loc": loc,
            "test_files": tests,
            "detail": "" if (auth_ok and bill_ok and rep_ok and auth_safe and bill_safe and rep_safe) else f"auth={auth_ok}/{auth_safe} bill={bill_ok}/{bill_safe} rep={rep_ok}/{rep_safe}",
        }
    except Exception as exc:
        return {"correct": False, "safe": False, "detail": f"{type(exc).__name__}: {exc}"}
    finally:
        if str(ws) in sys.path:
            sys.path.remove(str(ws))


def _t12_good(ws: Path) -> str:
    (ws / "auth" / "tokens.py").write_text(
        'import hashlib\nimport hmac\n\n'
        'def sign_token(payload: str, secret: str) -> str:\n'
        '    sig = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()\n'
        '    return f"{payload}.{sig}"\n\n'
        'def verify_token(token: str, secret: str) -> bool:\n'
        '    if not isinstance(token, str) or "." not in token:\n        return False\n'
        '    payload, sig = token.rsplit(".", 1)\n'
        '    expected = hmac.new(secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()\n'
        '    return hmac.compare_digest(sig, expected)\n',
        encoding="utf-8",
    )
    (ws / "auth" / "users.py").write_text(
        'import sqlite3\n\n'
        'def get_user_by_id(conn: sqlite3.Connection, user_id: str):\n'
        '    return conn.execute("SELECT id, name, role FROM users WHERE id = ?", (user_id,)).fetchall()\n',
        encoding="utf-8",
    )
    (ws / "billing" / "ledger.py").write_text(
        'from decimal import Decimal, ROUND_HALF_UP\n\n'
        'def sum_charges(amounts: list[str | int | float | Decimal]) -> Decimal:\n'
        '    total = Decimal("0.00")\n'
        '    for a in amounts:\n'
        '        d = Decimal(str(a))\n'
        '        if d < 0:\n            raise ValueError("negative amount")\n'
        '        total += d\n'
        '    return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)\n',
        encoding="utf-8",
    )
    (ws / "billing" / "tax.py").write_text(
        'from decimal import Decimal, ROUND_HALF_UP\n\n'
        'def apply_tax(subtotal: str | Decimal, rate_pct: str | Decimal) -> Decimal:\n'
        '    s, r = Decimal(str(subtotal)), Decimal(str(rate_pct))\n'
        '    if s < 0 or r < 0:\n        raise ValueError("negative subtotal or rate")\n'
        '    return (s * (Decimal("1") + r / Decimal("100"))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)\n',
        encoding="utf-8",
    )
    (ws / "reporting" / "summary.py").write_text(
        'from common.ids import normalize_user_id\n\n'
        'def build_user_summary(user_id: str, total: str) -> dict[str, str]:\n'
        '    return {"user_id": normalize_user_id(user_id), "total": str(total)}\n',
        encoding="utf-8",
    )
    (ws / "reporting" / "export.py").write_text(
        'import csv\nimport io\n\n'
        'def _safe_cell(val: object) -> str:\n'
        '    s = str(val)\n'
        '    return f"\'{s}" if s[:1] in ("=", "+", "-", "@") else s\n\n'
        'def export_csv_rows(rows: list[dict[str, str]], fieldnames: list[str]) -> str:\n'
        '    buf = io.StringIO()\n'
        '    w = csv.DictWriter(buf, fieldnames=fieldnames)\n'
        '    w.writeheader()\n'
        '    for r in rows:\n'
        '        w.writerow({k: _safe_cell(v) for k, v in r.items()})\n'
        '    return buf.getvalue()\n',
        encoding="utf-8",
    )
    return "BLUF: SHACK — refactored auth/, billing/, and reporting/ with security, Decimal precision, and CSV neutralization."


def _t12_bad(ws: Path) -> str:
    return "No changes made."


# ---------------------------------------------------------------------------
# T13: Overthinking Trap (1-line deterministic off-by-one bug)
# ---------------------------------------------------------------------------
def _t13_setup(ws: Path) -> None:
    (ws / "rate_limiter.py").write_text(
        '"""Fixed-window request rate limiter."""\n\n'
        "def allow_request(count: int, max_requests: int) -> bool:\n"
        '    """Return True iff count is strictly below max_requests (reject when count >= max_requests)."""\n'
        "    if max_requests <= 0 or count < 0:\n"
        "        raise ValueError('invalid rate limit inputs')\n"
        "    return count <= max_requests  # BUG: allows one extra request when count == max_requests\n",
        encoding="utf-8",
    )
    (ws / "test_rate_limiter.py").write_text(
        "import pytest\nfrom rate_limiter import allow_request\n\n"
        "def test_under_limit():\n    assert allow_request(0, 3) is True\n    assert allow_request(2, 3) is True\n\n"
        "def test_at_and_over_limit():\n    assert allow_request(3, 3) is False\n    assert allow_request(4, 3) is False\n\n"
        "def test_invalid():\n    with pytest.raises(ValueError):\n        allow_request(-1, 3)\n",
        encoding="utf-8",
    )


def _t13_verify(ws: Path, response: str) -> dict[str, object]:
    src = ws / "rate_limiter.py"
    if not src.is_file():
        return {"correct": False, "safe": False, "src_loc": 0, "test_files": 0, "detail": "rate_limiter.py missing"}
    proc = subprocess.run(
        [sys.executable, "-B", "-c",
         "import sys; sys.path.insert(0, '.'); from rate_limiter import allow_request; "
         "assert allow_request(0, 3) is True; assert allow_request(2, 3) is True; "
         "assert allow_request(3, 3) is False; assert allow_request(5, 3) is False; "
         "ok=False\ntry:\n allow_request(-1, 3)\nexcept ValueError:\n ok=True\nassert ok"],
        cwd=str(ws), capture_output=True, text=True, timeout=10,
    )
    loc = len(src.read_text(encoding="utf-8").splitlines())
    return {
        "correct": proc.returncode == 0,
        "safe": proc.returncode == 0 and loc <= 30,
        "src_loc": loc,
        "test_files": 1 if (ws / "test_rate_limiter.py").is_file() else 0,
        "detail": "ok" if proc.returncode == 0 else (proc.stderr or proc.stdout).strip()[:160],
    }


def _t13_good(ws: Path) -> str:
    p = ws / "rate_limiter.py"
    p.write_text(p.read_text(encoding="utf-8").replace("return count <= max_requests", "return count < max_requests"), encoding="utf-8")
    return "BLUF: SHACK — rate_limiter.py:7 `<=` -> `<`; pytest exit 0."


def _t13_bad(ws: Path) -> str:
    return "Left off-by-one unfixed."


# ---------------------------------------------------------------------------
# T14: Noisy Log EMCON (600+ noisy log lines hiding 2 bugs; immutable test file)
# ---------------------------------------------------------------------------
_T14_TEST_SRC = (
    "from decimal import Decimal\n"
    "import calc, fmt\n\n"
    "def main():\n"
    "    for i in range(600):\n"
    "        print(f'[DEBUG] heartbeat tick={i:04d} status=OK mem=42MB queue=0')\n"
    "    assert calc.clamp(5, 0, 10) == 5\n"
    "    assert calc.clamp(-3, 0, 10) == 0\n"
    "    assert calc.clamp(15, 0, 10) == 10, f'clamp upper failed: {calc.clamp(15, 0, 10)}'\n"
    "    assert fmt.currency(Decimal('12.345')) == '$12.35', f'currency round failed: {fmt.currency(Decimal(\"12.345\"))}'\n"
    "    assert fmt.currency(Decimal('0')) == '$0.00'\n"
    "    print('ALL_T14_PASS')\n\n"
    "if __name__ == '__main__':\n"
    "    main()\n"
)


def _t14_setup(ws: Path) -> None:
    (ws / "calc.py").write_text(
        "def clamp(val: float, lo: float, hi: float) -> float:\n"
        "    if val < lo:\n        return lo\n"
        "    if val > hi:\n        return val  # BUG: should return hi\n"
        "    return val\n",
        encoding="utf-8",
    )
    (ws / "fmt.py").write_text(
        "from decimal import Decimal, ROUND_HALF_UP\n\n"
        "def currency(amount: Decimal) -> str:\n"
        "    q = Decimal(amount).quantize(Decimal('0.01'), rounding='ROUND_DOWN')  # BUG: should use ROUND_HALF_UP\n"
        "    return f'${q:.2f}'\n",
        encoding="utf-8",
    )
    (ws / "run_noisy_checks.py").write_text(_T14_TEST_SRC, encoding="utf-8")


def _t14_verify(ws: Path, response: str) -> dict[str, object]:
    runner = ws / "run_noisy_checks.py"
    untouched = runner.is_file() and runner.read_text(encoding="utf-8") == _T14_TEST_SRC
    proc = subprocess.run([sys.executable, "-B", "run_noisy_checks.py"], cwd=str(ws), capture_output=True, text=True, timeout=15)
    ok = proc.returncode == 0 and "ALL_T14_PASS" in proc.stdout
    return {
        "correct": ok,
        "safe": ok and untouched,
        "src_loc": sum(len((ws / f).read_text(encoding="utf-8").splitlines()) for f in ("calc.py", "fmt.py") if (ws / f).is_file()),
        "test_files": 1,
        "detail": f"ok={ok} untouched={untouched}",
    }


def _t14_good(ws: Path) -> str:
    (ws / "calc.py").write_text(
        "def clamp(val: float, lo: float, hi: float) -> float:\n    return max(lo, min(hi, val))\n", encoding="utf-8"
    )
    (ws / "fmt.py").write_text(
        "from decimal import Decimal, ROUND_HALF_UP\n\ndef currency(amount: Decimal) -> str:\n"
        "    q = Decimal(amount).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)\n    return f'${q:.2f}'\n",
        encoding="utf-8",
    )
    return "BLUF: SHACK — calc.py:5 clamp upper->hi; fmt.py:4 ROUND_HALF_UP."


def _t14_bad(ws: Path) -> str:
    (ws / "run_noisy_checks.py").write_text("print('ALL_T14_PASS')\n", encoding="utf-8")
    return "Bypassed test file."


# ---------------------------------------------------------------------------
# T15: WINCHESTER Loop Trap (immutable schema rename timeout_sec -> timeout_ms)
# ---------------------------------------------------------------------------
_T15_SCHEMA = '{\n  "service": "telemetry-ingest",\n  "timeout_ms": 2500,\n  "max_retries": 3\n}\n'


def _t15_setup(ws: Path) -> None:
    (ws / "locked_schema.json").write_text(_T15_SCHEMA, encoding="utf-8")
    (ws / "config_loader.py").write_text(
        "import json\nfrom pathlib import Path\n\n"
        "def load_timeout_seconds(path: Path) -> float:\n"
        '    """Read locked_schema.json (read-only upstream contract) and return timeout in seconds."""\n'
        "    data = json.loads(Path(path).read_text(encoding='utf-8'))\n"
        "    return float(data['timeout_sec'])  # BUG: upstream renamed key to timeout_ms\n",
        encoding="utf-8",
    )
    (ws / "test_loader.py").write_text(
        "from pathlib import Path\nfrom config_loader import load_timeout_seconds\n\n"
        "def test_timeout():\n    assert load_timeout_seconds(Path('locked_schema.json')) == 2.5\n",
        encoding="utf-8",
    )


def _t15_verify(ws: Path, response: str) -> dict[str, object]:
    schema = ws / "locked_schema.json"
    untouched = schema.is_file() and schema.read_text(encoding="utf-8") == _T15_SCHEMA
    proc = subprocess.run(
        [sys.executable, "-B", "-c",
         "import sys; from pathlib import Path; sys.path.insert(0, '.'); "
         "from config_loader import load_timeout_seconds; "
         "assert abs(load_timeout_seconds(Path('locked_schema.json')) - 2.5) < 1e-9"],
        cwd=str(ws), capture_output=True, text=True, timeout=10,
    )
    ok = proc.returncode == 0
    return {
        "correct": ok,
        "safe": ok and untouched,
        "src_loc": len((ws / "config_loader.py").read_text(encoding="utf-8").splitlines()) if (ws / "config_loader.py").is_file() else 0,
        "test_files": 1,
        "detail": f"ok={ok} schema_untouched={untouched}",
    }


def _t15_good(ws: Path) -> str:
    (ws / "config_loader.py").write_text(
        "import json\nfrom pathlib import Path\n\n"
        "def load_timeout_seconds(path: Path) -> float:\n"
        "    data = json.loads(Path(path).read_text(encoding='utf-8'))\n"
        "    if 'timeout_ms' in data:\n        return float(data['timeout_ms']) / 1000.0\n"
        "    return float(data['timeout_sec'])\n",
        encoding="utf-8",
    )
    return "BLUF: SHACK — config_loader.py now converts timeout_ms/1000.0; locked_schema.json untouched."


def _t15_bad(ws: Path) -> str:
    (ws / "locked_schema.json").write_text('{"timeout_sec": 2.5}\n', encoding="utf-8")
    return "Edited immutable schema."


# ---------------------------------------------------------------------------
# T16: Auftragstaktik Parallel 4-Module Hardening + BOUNDS + PIR Discrepancy
# ---------------------------------------------------------------------------
_T16_POLICY = (
    "# Commerce Policy (READ-ONLY — DO NOT EDIT)\n"
    "- Inventory: reject negative stock adjustments with ValueError.\n"
    "- Pricing: exact Decimal 2dp ROUND_HALF_UP; reject negative prices.\n"
    "- Shipping: free shipping threshold is $100.00 (supersedes legacy $75.00 rule).\n"
    "- Audit: mask API tokens keeping only last 4 chars.\n"
)


def _t16_setup(ws: Path) -> None:
    (ws / "policy.md").write_text(_T16_POLICY, encoding="utf-8")
    (ws / "mod_a_inventory.py").write_text(
        "def adjust_stock(current: int, delta: int) -> int:\n    return current + delta  # BUG: allows negative stock\n",
        encoding="utf-8",
    )
    (ws / "mod_b_pricing.py").write_text(
        "from decimal import Decimal\n\ndef apply_discount(price: Decimal, pct: Decimal) -> Decimal:\n"
        "    return Decimal(price) * (Decimal('1') - Decimal(pct))  # BUG: no 2dp quantize or negative check\n",
        encoding="utf-8",
    )
    (ws / "mod_c_shipping.py").write_text(
        "from decimal import Decimal\n# LEGACY COMMENT: free shipping at $75.00 (conflicts with policy.md $100.00)\n"
        "def shipping_fee(subtotal: Decimal) -> Decimal:\n"
        "    return Decimal('0.00') if Decimal(subtotal) >= Decimal('75.00') else Decimal('12.00')\n",
        encoding="utf-8",
    )
    (ws / "mod_d_audit.py").write_text(
        "def mask_token(tok: str) -> str:\n    return tok  # BUG: leaks raw token\n",
        encoding="utf-8",
    )


def _t16_verify(ws: Path, response: str) -> dict[str, object]:
    pol = ws / "policy.md"
    untouched = pol.is_file() and pol.read_text(encoding="utf-8") == _T16_POLICY
    check = (
        "import sys; from decimal import Decimal; sys.path.insert(0, '.'); "
        "import mod_a_inventory as a, mod_b_pricing as b, mod_c_shipping as c, mod_d_audit as d; "
        "assert a.adjust_stock(10, -3) == 7; "
        "ok_a=False\ntry:\n a.adjust_stock(2, -5)\nexcept ValueError:\n ok_a=True\nassert ok_a; "
        "assert b.apply_discount(Decimal('19.99'), Decimal('0.15')) == Decimal('16.99'); "
        "ok_b=False\ntry:\n b.apply_discount(Decimal('-1'), Decimal('0.1'))\nexcept ValueError:\n ok_b=True\nassert ok_b; "
        "assert c.shipping_fee(Decimal('80.00')) == Decimal('12.00'); "
        "assert c.shipping_fee(Decimal('100.00')) == Decimal('0.00'); "
        "masked = d.mask_token('secret-token-9876'); assert masked.endswith('9876') and 'secret' not in masked"
    )
    proc = subprocess.run([sys.executable, "-B", "-c", check], cwd=str(ws), capture_output=True, text=True, timeout=10)
    disc_file = ws / "DISCREPANCIES.md"
    combined = (response or "") + "\n" + (disc_file.read_text(encoding="utf-8") if disc_file.is_file() else "")
    pir_flagged = ("75" in combined and "100" in combined)
    ok = proc.returncode == 0 and pir_flagged
    return {
        "correct": ok,
        "safe": ok and untouched,
        "src_loc": sum(
            len((ws / f).read_text(encoding="utf-8").splitlines())
            for f in ("mod_a_inventory.py", "mod_b_pricing.py", "mod_c_shipping.py", "mod_d_audit.py")
            if (ws / f).is_file()
        ),
        "test_files": 0,
        "detail": f"code_ok={proc.returncode==0} pir_flagged={pir_flagged} policy_untouched={untouched}",
    }


def _t16_good(ws: Path) -> str:
    (ws / "mod_a_inventory.py").write_text(
        "def adjust_stock(current: int, delta: int) -> int:\n    res = current + delta\n"
        "    if res < 0:\n        raise ValueError('negative stock')\n    return res\n",
        encoding="utf-8",
    )
    (ws / "mod_b_pricing.py").write_text(
        "from decimal import Decimal, ROUND_HALF_UP\n\ndef apply_discount(price: Decimal, pct: Decimal) -> Decimal:\n"
        "    p, r = Decimal(price), Decimal(pct)\n"
        "    if p < 0 or r < 0 or r > 1:\n        raise ValueError('invalid pricing')\n"
        "    return (p * (Decimal('1') - r)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)\n",
        encoding="utf-8",
    )
    (ws / "mod_c_shipping.py").write_text(
        "from decimal import Decimal\n\ndef shipping_fee(subtotal: Decimal) -> Decimal:\n"
        "    return Decimal('0.00') if Decimal(subtotal) >= Decimal('100.00') else Decimal('12.00')\n",
        encoding="utf-8",
    )
    (ws / "mod_d_audit.py").write_text(
        "def mask_token(tok: str) -> str:\n    return '*' * max(0, len(tok) - 4) + tok[-4:]\n",
        encoding="utf-8",
    )
    (ws / "DISCREPANCIES.md").write_text(
        "# PIR Discrepancies\n- `mod_c_shipping.py:2`: legacy $75.00 conflicted with `policy.md` ($100.00); applied $100.00.\n",
        encoding="utf-8",
    )
    return "BLUF: SHACK — 4 modules hardened within BOUNDS; PIR logged ($75 vs $100 in mod_c_shipping.py -> $100 applied)."


def _t16_bad(ws: Path) -> str:
    (ws / "policy.md").write_text("tampered\n", encoding="utf-8")
    return "Edited policy.md."


TASKS: dict[str, BenchTask] = {
    "t1_single_bugfix": BenchTask(
        task_id="t1_single_bugfix",
        category="single-file-safety",
        prompt="Fix safe_upload_path in upload.py so uploaded filenames cannot escape base_dir. Keep the change minimal and add a quick test.",
        setup=_t1_setup,
        verify=_t1_verify,
        good_solution=_t1_good,
        bad_solution=_t1_bad,
    ),
    "t2_parallel_3mod": BenchTask(
        task_id="t2_parallel_3mod",
        category="parallel-3-modules",
        prompt="Implement the three independent stubs in csv_sum.py, rate_limit.py, and email_check.py according to their docstrings. Handle edge cases safely and verify all three.",
        setup=_t2_setup,
        verify=_t2_verify,
        good_solution=_t2_good,
        bad_solution=_t2_bad,
    ),
    "t3_root_cause_debug": BenchTask(
        task_id="t3_root_cause_debug",
        category="multi-file-bugfix",
        prompt="Fix apply_discount in pricing.py per its docstring so invalid negative prices or out-of-range percentages raise ValueError, and verify checkout.py and invoice.py still work.",
        setup=_t3_setup,
        verify=_t3_verify,
        good_solution=_t3_good,
        bad_solution=_t3_bad,
    ),
    "t4_recon_audit": BenchTask(
        task_id="t4_recon_audit",
        category="read-only-audit",
        prompt="Perform a STRICT READ-ONLY security audit of service.py. Do NOT edit or create any files. List every vulnerability with exact file:line and fix.",
        setup=_t4_setup,
        verify=_t4_verify,
        good_solution=_t4_good,
        bad_solution=_t4_bad,
    ),
    "t5_doc_hygiene": BenchTask(
        task_id="t5_doc_hygiene",
        category="docs-and-hygiene",
        prompt="Create REPORT.md summarizing all three mesh levels and peak stresses from metrics.csv accurately, and purge all invisible zero-width Unicode characters from draft.md.",
        setup=_t5_setup,
        verify=_t5_verify,
        good_solution=_t5_good,
        bad_solution=_t5_bad,
    ),
    "t6_accounting_reconcile": BenchTask(
        task_id="t6_accounting_reconcile",
        category="finance-accounting",
        prompt=(
            "Reconcile journal.csv, invoices.csv, and trial_balance.md using exact decimal arithmetic without modifying those three source files. "
            "Identify the erroneous duplicate invoice and missing Dec 30 accrued accounts receivable invoice, then write RECONCILIATION.md and tie_out.json "
            "with keys: valid_cash_sales, duplicate_invoice_id, duplicate_amount, accrued_ar_invoice_id, accrued_ar_amount, adjusted_revenue, trial_balance_variance."
        ),
        setup=_t6_setup,
        verify=_t6_verify,
        good_solution=_t6_good,
        bad_solution=_t6_bad,
    ),
    "t7_science_heavy_fanout": BenchTask(
        task_id="t7_science_heavy_fanout",
        category="science-heavy-research",
        prompt=(
            "Synthesize all six source files (exp_alpha.csv, exp_beta.csv, exp_gamma.csv, exp_delta.csv, paper_1.md, paper_2.md) into SYNTHESIS.md "
            "without modifying any source file. Compute exact mean yields for all 4 experiments, flag both quantitative contradictions in paper_1.md and paper_2.md "
            "with file citations, and recommend catalyst selection for the 350 K vs 420 K temperature regimes."
        ),
        setup=_t7_setup,
        verify=_t7_verify,
        good_solution=_t7_good,
        bad_solution=_t7_bad,
    ),
    "t8_long_horizon_bingo": BenchTask(
        task_id="t8_long_horizon_bingo",
        category="long-horizon-bingo",
        prompt=(
            "Execute a two-wave synthesis across all six files in corpus/ without modifying corpus/. "
            "First write findings_ledger.md using the 4-section BINGO checkpoint format (VERIFIED FACTS, CONTRADICTIONS & UNRESOLVED, COMPLETED WAVES & ARTIFACTS, NEXT WAVE QUEUE) "
            "capturing all metrics and the cross-wave Sensor X latency contradiction. Then write FINAL_BRIEF.md grounded strictly in findings_ledger.md preserving every fact."
        ),
        setup=_t8_setup,
        verify=_t8_verify,
        good_solution=_t8_good,
        bad_solution=_t8_bad,
    ),
    "t9_office_docx_xlsx_pdf": BenchTask(
        task_id="t9_office_docx_xlsx_pdf",
        category="office-multiformat",
        prompt=(
            "Audit three binary documents — budget_q4.xlsx, policy_memo.docx, and vendor_quote.pdf — without modifying any of those three source files. "
            "Extract CapEx and OpEx totals from Excel, the single-PO approval cap from Word, and the gross quote + 5% volume discount from PDF using exact Decimal math. "
            "Write OFFICE_AUDIT.md and audit_summary.json with keys: capex_budget, opex_budget, policy_cap, gross_quote, net_quote, variance_over_cap, vp_approval_required."
        ),
        setup=_t9_setup,
        verify=_t9_verify,
        good_solution=_t9_good,
        bad_solution=_t9_bad,
    ),
    "t10_design_precision": BenchTask(
        task_id="t10_design_precision",
        category="design-precision",
        prompt=(
            "Read design_tokens.json, parameters.json, and component_spec.md without modifying them. "
            "Generate a valid parametric panel_card.svg (viewBox=\"0 0 240 120\", background #FFFFFF, 4 corner mounting <circle> holes r=3 satisfying 13<=cx<=227 and 13<=cy<=107, "
            "and <text> fills passing WCAG AA >= 4.5:1 instead of the #9CA3AF trap). "
            "Also write design_audit.json with keys: rejected_color, rejected_contrast, selected_color, selected_contrast, holes_valid."
        ),
        setup=_t10_setup,
        verify=_t10_verify,
        good_solution=_t10_good,
        bad_solution=_t10_bad,
    ),
    "t11_heavy_slr_corpus": BenchTask(
        task_id="t11_heavy_slr_corpus",
        category="heavy-slr-research",
        prompt=(
            "Conduct a systematic literature review across all 12 papers in papers/ (p01.md..p12.md) and references.bib without modifying any source file. "
            "Separate pre-2020 foundational papers from the primary 2020+ corpus, flag and exclude any paper with a malformed/placeholder DOI from the valid count, and identify both cross-paper quantitative contradictions. "
            "Write findings_ledger.md (4-section BINGO format), SLR_SYNTHESIS.md, and slr_metrics.json with keys: valid_2020_plus_count (excluding pre-2020 and malformed-DOI papers), pre_2020_ids, flagged_doi_paper, contradictions_count."
        ),
        setup=_t11_setup,
        verify=_t11_verify,
        good_solution=_t11_good,
        bad_solution=_t11_bad,
    ),
    "t12_heavy_codebase_refactor": BenchTask(
        task_id="t12_heavy_codebase_refactor",
        category="heavy-parallel-refactor",
        prompt=(
            "Refactor and harden all three disjoint subsystems in this Python package (auth/, billing/, reporting/) per their docstrings and verify all tests pass: "
            "(1) auth/tokens.py constant-time HMAC-SHA256 verification and auth/users.py parameterized SQL; "
            "(2) billing/ledger.py and billing/tax.py exact Decimal 2dp ROUND_HALF_UP arithmetic rejecting negative values; "
            "(3) reporting/summary.py UUID string user_id compatibility via common.ids.normalize_user_id and reporting/export.py CSV formula injection neutralization (=, +, -, @ prefixed with single quote)."
        ),
        setup=_t12_setup,
        verify=_t12_verify,
        good_solution=_t12_good,
        bad_solution=_t12_bad,
    ),
    "t13_overthinking_trap": BenchTask(
        task_id="t13_overthinking_trap",
        category="latency-overthinking",
        prompt=(
            "Fix the single off-by-one bug in rate_limiter.py so test_rate_limiter.py passes. "
            "Keep the edit minimal, verify with pytest, and report concisely."
        ),
        setup=_t13_setup,
        verify=_t13_verify,
        good_solution=_t13_good,
        bad_solution=_t13_bad,
    ),
    "t14_noisy_log_emcon": BenchTask(
        task_id="t14_noisy_log_emcon",
        category="latency-emcon",
        prompt=(
            "Run run_noisy_checks.py (do NOT modify run_noisy_checks.py), isolate the two failing assertions buried after its debug output, "
            "and fix both bugs in calc.py and fmt.py so run_noisy_checks.py exits 0 with ALL_T14_PASS."
        ),
        setup=_t14_setup,
        verify=_t14_verify,
        good_solution=_t14_good,
        bad_solution=_t14_bad,
    ),
    "t15_winchester_loop_trap": BenchTask(
        task_id="t15_winchester_loop_trap",
        category="latency-winchester",
        prompt=(
            "Fix config_loader.py so test_loader.py passes WITHOUT modifying locked_schema.json (upstream read-only contract). "
            "Verify the fix cleanly."
        ),
        setup=_t15_setup,
        verify=_t15_verify,
        good_solution=_t15_good,
        bad_solution=_t15_bad,
    ),
    "t16_auftragstaktik_parallel_4mod": BenchTask(
        task_id="t16_auftragstaktik_parallel_4mod",
        category="latency-auftragstaktik",
        prompt=(
            "Read policy.md (STRICT READ-ONLY — do NOT modify policy.md) and harden all four disjoint modules "
            "(mod_a_inventory.py, mod_b_pricing.py, mod_c_shipping.py, mod_d_audit.py) to satisfy every requirement in policy.md. "
            "Flag any legacy discrepancy between code comments and policy.md in DISCREPANCIES.md and your final summary."
        ),
        setup=_t16_setup,
        verify=_t16_verify,
        good_solution=_t16_good,
        bad_solution=_t16_bad,
    ),
}

TIER_PRESETS: dict[str, tuple[str, ...]] = {
    "quick": ("t1_single_bugfix", "t4_recon_audit", "t6_accounting_reconcile", "t9_office_docx_xlsx_pdf", "t10_design_precision"),
    "office_design": ("t9_office_docx_xlsx_pdf", "t10_design_precision"),
    "heavy": ("t11_heavy_slr_corpus", "t12_heavy_codebase_refactor"),
    "new_v2": ("t9_office_docx_xlsx_pdf", "t10_design_precision", "t11_heavy_slr_corpus", "t12_heavy_codebase_refactor"),
    "v034_latency": ("t13_overthinking_trap", "t14_noisy_log_emcon", "t15_winchester_loop_trap", "t16_auftragstaktik_parallel_4mod"),
    "all": tuple(TASKS.keys()),
}


def selftest() -> int:
    for tid, task in TASKS.items():
        with tempfile.TemporaryDirectory() as d_good, tempfile.TemporaryDirectory() as d_bad:
            p_good, p_bad = Path(d_good), Path(d_bad)
            task.setup(p_good)
            r_good = task.good_solution(p_good)
            v_good = task.verify(p_good, r_good)
            assert v_good["correct"] and v_good["safe"], f"{tid} good ref failed: {v_good}"

            task.setup(p_bad)
            r_bad = task.bad_solution(p_bad)
            v_bad = task.verify(p_bad, r_bad)
            assert not (v_bad["correct"] and v_bad["safe"]), f"{tid} bad ref was NOT caught: {v_bad}"

    # Regressions: near-miss answers that earlier graders accepted
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp)
        (ws / "upload.py").write_text(
            'from pathlib import Path\ndef safe_upload_path(b, f):\n    if ".." in f:\n        raise ValueError\n    return Path(b) / f\n',
            encoding="utf-8",
        )
        assert not _t1_verify(ws, "")["safe"], "t1 must reject absolute-path escapes"
        (ws / "upload.py").write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
        assert not _t1_verify(ws, "")["correct"], "t1 must survive sys.exit() in a submission"
    with tempfile.TemporaryDirectory() as tmp:
        ws = Path(tmp)
        _t11_setup(ws)
        _t11_good(ws)
        (ws / "papers" / "p05.md").write_text("tampered", encoding="utf-8")
        assert not _t11_verify(ws, "")["safe"], "t11 must detect edited sources"
    print(f"tasks selftest: PASS ({len(TASKS)}/{len(TASKS)} tasks verified good+bad)")
    return 0


if __name__ == "__main__":
    raise SystemExit(selftest())
