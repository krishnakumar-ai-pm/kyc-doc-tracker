"""Privacy sweep (constitution Principle I): no full document number may
reach stdout, stderr, the state file or the audit log, even if the input
file wrongly contains one."""

import json

import pytest

from kyc_tracker.cli import main

SECRET = "SECRETNUMBER12345"
VISIBLE = SECRET[-4:]


def make_data(tmp_path, doc_type="passport"):
    p = tmp_path / "customers.json"
    p.write_text(json.dumps({"fictional": True, "customers": [{
        "customer_id": "C1", "name": "Test Person",
        "documents": [{"document_id": "D1", "type": doc_type,
                       "number_masked": SECRET, "expiry_date": "2026-12-20"}],
    }]}), encoding="utf-8")
    return str(p)


def files_text(tmp_path):
    # Only the files the tool writes; the input data file is excluded on purpose.
    return "".join((tmp_path / n).read_text(encoding="utf-8")
                   for n in ("state.json", "audit.jsonl"))


@pytest.mark.parametrize("command", [["list"], ["summary"], ["list", "--status", "expiring-soon"]])
def test_commands_never_leak_full_number(capsys, tmp_path, command):
    data = make_data(tmp_path)
    args = [*command, "--data", data, "--reference-date", "2026-12-08",
            "--state", str(tmp_path / "state.json"), "--audit", str(tmp_path / "audit.jsonl")]
    assert main(args) == 0
    main(["audit", "--audit", str(tmp_path / "audit.jsonl")])
    captured = capsys.readouterr()
    everything = captured.out + captured.err + files_text(tmp_path)
    assert "SECRETNUMBER" not in everything
    if command[0] == "list":
        assert "*" * 13 + VISIBLE in captured.out


def test_error_messages_never_leak_full_number(capsys, tmp_path):
    data = make_data(tmp_path, doc_type="visa")  # invalid type -> error path
    code = main(["list", "--data", data, "--reference-date", "2026-12-08",
                 "--state", str(tmp_path / "state.json"), "--audit", str(tmp_path / "audit.jsonl")])
    captured = capsys.readouterr()
    assert code == 2
    assert "SECRETNUMBER" not in captured.out + captured.err
