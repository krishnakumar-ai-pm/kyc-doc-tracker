import json
from datetime import date, timedelta
from pathlib import Path

from kyc_tracker.status import Status, classify
from kyc_tracker.store import load_customers

DATA = Path(__file__).resolve().parents[2] / "data" / "customers.json"
REF = date(2026, 12, 8)


def test_marked_fictional():
    assert json.loads(DATA.read_text(encoding="utf-8"))["fictional"] is True


def test_loads_cleanly():
    customers = load_customers(DATA)
    assert 5 <= len(customers) <= 20
    assert all(c.documents for c in customers)


def test_numbers_are_masked_in_file():
    raw = json.loads(DATA.read_text(encoding="utf-8"))
    for c in raw["customers"]:
        for d in c["documents"]:
            n = d["number_masked"]
            assert set(n[:-4]) <= {"*"}, n
            assert len(n) >= 4


def test_covers_boundaries_and_all_types():
    docs = [d for c in load_customers(DATA) for d in c.documents]
    offsets = {(d.expiry_date - REF).days for d in docs}
    assert {-1, 0, 30, 31} <= offsets
    assert {d.type for d in docs} == {"passport", "driving_licence", "national_id"}
    assert any(len(c.documents) > 1 for c in load_customers(DATA))
    assert {classify(d.expiry_date, REF) for d in docs} == set(Status)
