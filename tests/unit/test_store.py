import json

import pytest

from kyc_tracker.store import DataError, load_customers


def write(tmp_path, customers):
    p = tmp_path / "customers.json"
    p.write_text(json.dumps({"fictional": True, "customers": customers}), encoding="utf-8")
    return p


def doc(i="D1", t="passport", n="SECRET12345678", e="2027-01-01"):
    return {"document_id": i, "type": t, "number_masked": n, "expiry_date": e}


def cust(docs, cid="C1", name="Test Person"):
    return {"customer_id": cid, "name": name, "documents": docs}


def test_valid_file_loads_and_masks(tmp_path):
    customers = load_customers(write(tmp_path, [cust([doc()])]))
    d = customers[0].documents[0]
    assert d.number_masked == "**********5678"
    assert str(d.expiry_date) == "2027-01-01"
    assert customers[0].name == "Test Person"


@pytest.mark.parametrize(
    "customers, fragment",
    [
        ([cust([doc("D1"), doc("D1")])], "D1"),
        ([cust([doc("D1")]), cust([doc("D1")], cid="C2")], "D1"),
        ([cust([doc(t="visa")])], "type"),
        ([cust([doc(e="2027-13-45")])], "expiry"),
        ([cust([doc(e="01/01/2027")])], "expiry"),
        ([cust([])], "documents"),
        ([cust([doc()]), cust([doc("D2")], cid="C1")], "C1"),
    ],
)
def test_invalid_data_raises_clear_error(tmp_path, customers, fragment):
    with pytest.raises(DataError) as exc:
        load_customers(write(tmp_path, customers))
    assert fragment in str(exc.value)
    assert "SECRET12345678" not in str(exc.value)


def test_missing_file_raises_data_error(tmp_path):
    with pytest.raises(DataError):
        load_customers(tmp_path / "nope.json")


def test_malformed_json_raises_data_error(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text("{not json", encoding="utf-8")
    with pytest.raises(DataError):
        load_customers(p)
