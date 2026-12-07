import json

from kyc_tracker.audit import append_entry, read_entries

FIELDS = ["timestamp", "document_id", "number_masked", "previous_status",
          "new_status", "reference_date", "reason"]


def entry(**over):
    base = {"timestamp": "2026-12-08T10:00:00+00:00", "document_id": "D001",
            "number_masked": "*****4821", "previous_status": None,
            "new_status": "Expired", "reference_date": "2026-12-08",
            "reason": "Initial evaluation"}
    base.update(over)
    return base


def test_entry_has_all_fields_and_roundtrips(tmp_path):
    p = tmp_path / "audit.jsonl"
    append_entry(p, entry())
    (got,) = read_entries(p)
    assert list(got) == FIELDS
    assert got["previous_status"] is None
    assert got["new_status"] == "Expired"


def test_one_json_object_per_line(tmp_path):
    p = tmp_path / "audit.jsonl"
    append_entry(p, entry())
    append_entry(p, entry(document_id="D002"))
    lines = p.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert [json.loads(l)["document_id"] for l in lines] == ["D001", "D002"]


def test_existing_lines_never_rewritten(tmp_path):
    p = tmp_path / "audit.jsonl"
    append_entry(p, entry())
    before = p.read_bytes()
    append_entry(p, entry(document_id="D002", previous_status="Valid", new_status="Expired"))
    assert p.read_bytes().startswith(before)


def test_unmasked_number_is_masked_before_writing(tmp_path):
    p = tmp_path / "audit.jsonl"
    append_entry(p, entry(number_masked="SECRETNUMBER12345"))
    text = p.read_text(encoding="utf-8")
    assert "SECRETNUMBER" not in text
    assert read_entries(p)[0]["number_masked"] == "*************2345"


def test_missing_field_is_rejected(tmp_path):
    import pytest
    bad = entry()
    del bad["reason"]
    with pytest.raises(ValueError):
        append_entry(tmp_path / "audit.jsonl", bad)


def test_read_missing_file_is_empty(tmp_path):
    assert read_entries(tmp_path / "none.jsonl") == []
