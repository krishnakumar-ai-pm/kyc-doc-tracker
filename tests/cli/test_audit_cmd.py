from pathlib import Path

import pytest

from kyc_tracker.cli import main

DATA = str(Path(__file__).resolve().parents[2] / "data" / "customers.json")


def run(capsys, *args):
    code = main(list(args))
    out = capsys.readouterr()
    return code, out.out, out.err


def paths(tmp_path):
    return ["--state", str(tmp_path / "s.json"), "--audit", str(tmp_path / "a.jsonl")]


def test_audit_empty(capsys, tmp_path):
    code, out, _ = run(capsys, "audit", *paths(tmp_path))
    assert code == 0 and out.strip() == "No audit entries."


def test_list_writes_audit_and_audit_command_shows_it(capsys, tmp_path):
    run(capsys, "list", "--data", DATA, "--reference-date", "2026-12-08", *paths(tmp_path))
    code, out, _ = run(capsys, "audit", *paths(tmp_path))
    assert code == 0
    lines = out.strip().splitlines()
    assert len(lines) == 15
    assert "D001" in lines[0] and "*****4821" in lines[0]
    assert "Initial evaluation" in lines[0]


def test_entries_printed_in_order_after_change(capsys, tmp_path):
    run(capsys, "list", "--data", DATA, "--reference-date", "2026-12-08", *paths(tmp_path))
    run(capsys, "summary", "--data", DATA, "--reference-date", "2026-12-09", *paths(tmp_path))
    _, out, _ = run(capsys, "audit", *paths(tmp_path))
    lines = out.strip().splitlines()
    assert len(lines) == 17
    assert "Expiring Soon -> Expired" in lines[15] and "D004" in lines[15]
    assert "Valid -> Expiring Soon" in lines[16] and "D006" in lines[16]


def test_repeat_run_adds_no_entries(capsys, tmp_path):
    for _ in range(2):
        run(capsys, "list", "--data", DATA, "--reference-date", "2026-12-08", *paths(tmp_path))
    _, out, _ = run(capsys, "audit", *paths(tmp_path))
    assert len(out.strip().splitlines()) == 15


@pytest.mark.parametrize("cmd", ["list", "summary"])
def test_invalid_reference_date_leaves_files_unchanged(capsys, tmp_path, cmd):
    code, out, err = run(capsys, cmd, "--data", DATA, "--reference-date", "2026-13-45",
                         *paths(tmp_path))
    assert code == 2 and out == ""
    assert not (tmp_path / "s.json").exists()
    assert not (tmp_path / "a.jsonl").exists()


def test_bad_data_file_leaves_files_unchanged(capsys, tmp_path):
    code, _, err = run(capsys, "list", "--data", str(tmp_path / "missing.json"),
                       "--reference-date", "2026-12-08", *paths(tmp_path))
    assert code == 2
    assert not (tmp_path / "s.json").exists() and not (tmp_path / "a.jsonl").exists()

