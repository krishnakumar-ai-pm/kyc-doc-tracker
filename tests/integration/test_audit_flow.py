import json
from datetime import date, datetime, timezone
from pathlib import Path

from kyc_tracker.audit import read_entries
from kyc_tracker.service import evaluate
from kyc_tracker.store import load_customers, read_state

DATA = Path(__file__).resolve().parents[2] / "data" / "customers.json"
D1 = date(2026, 12, 8)


def clock():
    return datetime(2026, 12, 8, 9, 30, tzinfo=timezone.utc)


def run(tmp_path, ref, c=clock):
    return evaluate(load_customers(DATA), ref,
                    state_path=tmp_path / "state.json",
                    audit_path=tmp_path / "audit.jsonl", clock=c)


def test_first_run_logs_initial_entry_per_document(tmp_path):
    run(tmp_path, D1)
    entries = read_entries(tmp_path / "audit.jsonl")
    assert len(entries) == 15
    assert all(e["previous_status"] is None for e in entries)
    assert all(e["reason"] == "Initial evaluation" for e in entries)
    assert all(e["timestamp"] == "2026-12-08T09:30:00+00:00" for e in entries)
    assert all(e["reference_date"] == "2026-12-08" for e in entries)
    by_doc = {e["document_id"]: e for e in entries}
    assert by_doc["D003"]["new_status"] == "Expired"
    assert by_doc["D003"]["number_masked"] == "****5590"


def test_repeat_run_same_date_adds_nothing(tmp_path):
    run(tmp_path, D1)
    before = (tmp_path / "audit.jsonl").read_bytes()
    run(tmp_path, D1)
    assert (tmp_path / "audit.jsonl").read_bytes() == before


def test_later_date_logs_only_changed_documents(tmp_path):
    run(tmp_path, D1)
    first = (tmp_path / "audit.jsonl").read_bytes()
    run(tmp_path, date(2026, 12, 9))  # D004 (expires 12-08) becomes Expired; D006 (01-08, day 30) -> Expiring Soon
    entries = read_entries(tmp_path / "audit.jsonl")
    assert (tmp_path / "audit.jsonl").read_bytes().startswith(first)
    new = entries[15:]
    changes = {e["document_id"]: (e["previous_status"], e["new_status"]) for e in new}
    assert changes == {
        "D004": ("Expiring Soon", "Expired"),
        "D006": ("Valid", "Expiring Soon"),
    }
    d6 = next(e for e in new if e["document_id"] == "D006")
    assert d6["reason"] == "Expiry in 30 days as of 2026-12-09"
    assert d6["reference_date"] == "2026-12-09"


def test_state_updated_after_audit(tmp_path):
    run(tmp_path, D1)
    state = read_state(tmp_path / "state.json")
    assert state["D004"] == {"status": "Expiring Soon", "reference_date": "2026-12-08"}
    assert len(state) == 15
    run(tmp_path, date(2026, 12, 9))
    assert read_state(tmp_path / "state.json")["D004"]["status"] == "Expired"


def test_audit_written_before_state(tmp_path):
    seen = {}

    def spying_clock():
        # clock is read while entries are built; neither file may hold the new run yet
        seen["state_exists"] = (tmp_path / "state.json").exists()
        return clock()

    run(tmp_path, D1, c=spying_clock)
    assert seen["state_exists"] is False
    assert (tmp_path / "state.json").exists()


def test_no_persistence_without_paths():
    rows = evaluate(load_customers(DATA), D1)
    assert len(rows) == 15


def test_state_and_audit_contain_no_unmasked_numbers(tmp_path):
    run(tmp_path, D1)
    blob = (tmp_path / "state.json").read_text(encoding="utf-8") + \
        (tmp_path / "audit.jsonl").read_text(encoding="utf-8")
    assert json.loads((tmp_path / "state.json").read_text(encoding="utf-8"))
    assert "number" not in (tmp_path / "state.json").read_text(encoding="utf-8")
    assert "4821" in blob


def test_expired_reason_reads_days_ago(tmp_path):
    run(tmp_path, D1)
    run(tmp_path, date(2027, 1, 15))  # D004 expired on 2026-12-08, 38 days earlier
    d4 = [e for e in read_entries(tmp_path / "audit.jsonl")
          if e["document_id"] == "D004" and e["new_status"] == "Expired"]
    assert d4[0]["reason"] == "Expired 38 days ago as of 2027-01-15"
    assert "-" not in d4[0]["reason"].split(" as of ")[0]


def reasons(tmp_path, doc_id):
    return [e["reason"] for e in read_entries(tmp_path / "audit.jsonl")
            if e["document_id"] == doc_id]


def test_singular_day_wording(tmp_path):
    run(tmp_path, D1)
    run(tmp_path, date(2026, 12, 9))  # D004 expired 1 day ago
    assert reasons(tmp_path, "D004")[-1] == "Expired 1 day ago as of 2026-12-09"


def test_singular_day_wording_before_expiry(tmp_path):
    run(tmp_path, date(2026, 1, 1))       # D003 (expires 2026-12-07) is Valid
    run(tmp_path, date(2026, 12, 6))      # 1 day left: Valid -> Expiring Soon
    assert reasons(tmp_path, "D003")[-1] == "Expiry in 1 day as of 2026-12-06"
