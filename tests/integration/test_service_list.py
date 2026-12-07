from collections import Counter
from datetime import date
from pathlib import Path

from kyc_tracker.service import evaluate
from kyc_tracker.status import Status
from kyc_tracker.store import load_customers

DATA = Path(__file__).resolve().parents[2] / "data" / "customers.json"
REF = date(2026, 12, 8)


def rows_by_id():
    rows = evaluate(load_customers(DATA), REF)
    return {r.document.document_id: r for r in rows}


def test_one_row_per_document():
    customers = load_customers(DATA)
    total = sum(len(c.documents) for c in customers)
    assert len(evaluate(customers, REF)) == total == 15


def test_boundary_documents_at_2026_12_08():
    rows = rows_by_id()
    assert rows["D003"].status is Status.EXPIRED        # day -1
    assert rows["D004"].status is Status.EXPIRING_SOON  # day 0
    assert rows["D005"].status is Status.EXPIRING_SOON  # day 30
    assert rows["D006"].status is Status.VALID          # day 31


def test_status_totals():
    counts = Counter(r.status for r in evaluate(load_customers(DATA), REF))
    assert counts == {Status.EXPIRED: 4, Status.EXPIRING_SOON: 5, Status.VALID: 6}


def test_rows_carry_customer():
    assert rows_by_id()["D001"].customer.name == "Alice Exampleton"


def test_result_depends_only_on_reference_date():
    customers = load_customers(DATA)
    assert evaluate(customers, REF) == evaluate(customers, REF)
    later = {r.document.document_id: r.status for r in evaluate(customers, date(2027, 1, 15))}
    assert later["D004"] is Status.EXPIRED
