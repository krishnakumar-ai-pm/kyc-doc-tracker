import pytest


@pytest.fixture(autouse=True)
def _isolated_cwd(tmp_path, monkeypatch):
    """Run every CLI test in an empty temp dir so default state/audit paths
    (data/state.json, data/audit.jsonl) never touch the repository."""
    monkeypatch.chdir(tmp_path)
