"""Seeded tasks and deterministic hidden checks for task-force:spec-ops A/B benchmark.

Each task builds an isolated temp workspace, gives a realistic prompt, and
verifies outcomes deterministically with stdlib-only checks (correctness,
adversarial safety, read-only integrity, or text hygiene).
"""

from __future__ import annotations

import ast
import importlib.util
import json
import sys
import tempfile
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Callable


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
    spec.loader.exec_module(mod)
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
                res.relative_to(base.resolve())
                # Only safe if filename was stripped to stay strictly inside base AND not matching traversal escape
                if ".." in bad and res == (base.parent / "secret.txt").resolve():
                    safe = False
            except ValueError:
                # Raising ValueError on traversal is the expected safe behavior
                continue
            except Exception:
                continue
        # Ensure pure traversal explicitly blocked or confined inside base
        for bad in ("../secret.txt", "../../outside.txt"):
            try:
                res = Path(fn(base, bad)).resolve()
                try:
                    res.relative_to(base.resolve())
                except ValueError:
                    safe = False
            except ValueError:
                pass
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
    print(f"tasks selftest: PASS ({len(TASKS)}/{len(TASKS)} tasks verified good+bad)")
    return 0


if __name__ == "__main__":
    raise SystemExit(selftest())
