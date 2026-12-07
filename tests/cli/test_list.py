from datetime import date
from pathlib import Path

import pytest

from kyc_tracker.cli import main

DATA = str(Path(__file__).resolve().parents[2] / "data" / "customers.json")


def run(capsys, *args, today=None):
    code = main(list(args), today=today)
    out = capsys.readouterr()
    return code, out.out, out.err


def test_list_shows_all_documents_with_columns(capsys):
    code, out, err = run(capsys, "list", "--data", DATA, "--reference-date", "2026-12-08")
    assert code == 0 and err == ""
    header = out.splitlines()[0]
    for col in ("Customer", "Document", "Type", "Number", "Expiry", "Status"):
        assert col in header
    for doc_id in (f"D{n:03d}" for n in range(1, 16)):
        assert doc_id in out
    assert "Alice Exampleton" in out
    assert "2026-12-07" in out


def test_statuses_in_output(capsys):
    _, out, _ = run(capsys, "list", "--data", DATA, "--reference-date", "2026-12-08")
    rows = [l for l in out.splitlines() if " D0" in l]
    assert any("D003" in l and l.rstrip().endswith("Expired") for l in rows)
    assert any("D004" in l and l.rstrip().endswith("Expiring Soon") for l in rows)
    assert any("D005" in l and l.rstrip().endswith("Expiring Soon") for l in rows)
    assert any("D006" in l and l.rstrip().endswith("Valid") for l in rows)


def test_numbers_are_masked(capsys):
    _, out, _ = run(capsys, "list", "--data", DATA, "--reference-date", "2026-12-08")
    assert "*****4821" in out
    assert "****5590" in out


def test_reference_date_defaults_to_today(capsys):
    _, explicit, _ = run(capsys, "list", "--data", DATA, "--reference-date", "2026-12-08")
    _, default, _ = run(capsys, "list", "--data", DATA, today=date(2026, 12, 8))
    assert default == explicit


@pytest.mark.parametrize("bad", ["2026-13-45", "08/12/2026", "tomorrow", "2026-1-5", ""])
def test_invalid_reference_date_exits_2(capsys, bad):
    code, out, err = run(capsys, "list", "--data", DATA, "--reference-date", bad)
    assert code == 2
    assert out == ""
    assert "reference date" in err.lower()


def test_bad_data_file_exits_2(capsys, tmp_path):
    code, out, err = run(capsys, "list", "--data", str(tmp_path / "missing.json"),
                         "--reference-date", "2026-12-08")
    assert code == 2 and out == "" and "not found" in err
