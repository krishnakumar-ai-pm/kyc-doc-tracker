import re
from pathlib import Path

import pytest

from kyc_tracker.cli import main

DATA = str(Path(__file__).resolve().parents[2] / "data" / "customers.json")
REF = ["--reference-date", "2026-12-08"]

EXPECTED = {
    "expired": {"D001", "D003", "D009", "D013"},
    "expiring-soon": {"D004", "D005", "D007", "D010", "D015"},
    "valid": {"D002", "D006", "D008", "D011", "D012", "D014"},
}


def run(capsys, *args):
    code = main(list(args))
    out = capsys.readouterr()
    return code, out.out, out.err


def doc_ids(text):
    return set(re.findall(r"\bD\d{3}\b", text))


@pytest.mark.parametrize("flag, expected", EXPECTED.items())
def test_status_filter_returns_only_matching_rows(capsys, flag, expected):
    code, out, _ = run(capsys, "list", "--data", DATA, *REF, "--status", flag)
    assert code == 0
    assert doc_ids(out) == expected


def test_filter_with_no_matches_prints_message(capsys):
    # Reference date far in the past: nothing is Expired.
    code, out, _ = run(capsys, "list", "--data", DATA, "--reference-date", "2000-01-01",
                       "--status", "expired")
    assert code == 0
    assert out.strip() == "No documents match."


def test_invalid_status_value_exits_2(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["list", "--data", DATA, *REF, "--status", "unknown"])
    assert exc.value.code == 2


def test_summary_counts_and_total(capsys):
    code, out, _ = run(capsys, "summary", "--data", DATA, *REF)
    assert code == 0
    counts = {m[0]: int(m[1]) for m in re.findall(r"^(Expired|Expiring Soon|Valid|Total)\s+(\d+)\s*$",
                                                  out, flags=re.M)}
    assert counts == {"Expired": 4, "Expiring Soon": 5, "Valid": 6, "Total": 15}
    assert counts["Expired"] + counts["Expiring Soon"] + counts["Valid"] == counts["Total"]


def test_summary_changes_with_reference_date(capsys):
    _, out, _ = run(capsys, "summary", "--data", DATA, "--reference-date", "2030-06-01")
    assert re.search(r"^Expired\s+15\s*$", out, flags=re.M)
    assert re.search(r"^Total\s+15\s*$", out, flags=re.M)


def test_summary_invalid_date_exits_2(capsys):
    code, out, err = run(capsys, "summary", "--data", DATA, "--reference-date", "nope")
    assert code == 2 and out == "" and "reference date" in err.lower()


def state_audit(tmp_path):
    return ["--state", str(tmp_path / "s.json"), "--audit", str(tmp_path / "a.jsonl")]


def test_filtered_list_still_audits_all_documents(capsys, tmp_path):
    run(capsys, "list", "--data", DATA, "--reference-date", "2026-12-08",
        "--status", "expired", *state_audit(tmp_path))
    _, out, _ = run(capsys, "audit", *state_audit(tmp_path))
    assert len(out.strip().splitlines()) == 15
