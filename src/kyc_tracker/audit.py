"""Append-only audit log in JSON Lines format (constitution Principle IV).

One JSON object per line. The file is only ever opened in append mode, and
the document number is masked again before writing as a last line of defence.
"""

import json
from pathlib import Path

from .masking import mask

FIELDS = ("timestamp", "document_id", "number_masked", "previous_status",
          "new_status", "reference_date", "reason")


def append_entry(path, entry: dict) -> None:
    missing = [f for f in FIELDS if f not in entry]
    if missing:
        raise ValueError(f"audit entry missing fields: {', '.join(missing)}")
    record = {f: entry[f] for f in FIELDS}
    record["number_masked"] = mask(record["number_masked"])
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")


def read_entries(path) -> list[dict]:
    path = Path(path)
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]
