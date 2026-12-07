# KYC Document Expiry Tracker

A small command-line tool for KYC analysts. It shows which customers' identity
documents (passport, driving licence, national ID) are expired or about to
expire, so renewals can be requested in time.

**All data is fictional.** Document numbers are stored and shown masked: only
the last 4 characters are visible (for example `*****4821`).

## Quick start with uv

With [uv](https://docs.astral.sh/uv/) installed, no manual setup is needed:

```
uv run --with pytest pytest
uv run python -m kyc_tracker list --reference-date 2026-12-08
```

## Setup

Python 3.12 or newer. No runtime dependencies.

```
python -m venv .venv
.venv\Scripts\activate        # Windows (use `source .venv/bin/activate` elsewhere)
pip install -e ".[dev]"
```

## Commands

Run as `python -m kyc_tracker <command>` (or `kyc-tracker <command>` after install).

| Command | What it does |
|---|---|
| `list [--status expired\|expiring-soon\|valid]` | Table of documents with customer, type, masked number, expiry date and status |
| `summary` | Count of documents per status, plus the total |
| `audit` | Shows the audit log (read-only) |

Options for every command:

| Option | Default | |
|---|---|---|
| `--reference-date YYYY-MM-DD` | today | Date the documents are judged against |
| `--data PATH` | `data/customers.json` | Fictional customers and documents |
| `--state PATH` | `data/state.json` | Last evaluated status per document |
| `--audit PATH` | `data/audit.jsonl` | Append-only audit log (JSON Lines) |

An invalid date or data problem prints a message to stderr and exits with code 2,
leaving the state and audit files unchanged.

## Status rules

Status depends only on the document's expiry date and the reference date
(`d` = expiry date minus reference date, in calendar days):

| Status | Rule |
|---|---|
| Expired | `d < 0` |
| Expiring Soon | `0 <= d <= 30` (day 0 and day 30 included) |
| Valid | `d > 30` |

The rule is a pure function (`src/kyc_tracker/status.py`); only the command-line
layer reads today's date, and only when `--reference-date` is omitted.

## Audit log

Every `list` and `summary` run evaluates all documents and compares each status
with the one from the previous run. A first evaluation is logged as an initial
entry, a difference as a change entry, and an unchanged status is not logged.
Each entry has a timestamp (UTC), document id, masked number, previous and new
status, reference date and reason. The log is only ever appended to.

## Known limitations

- **Unreadable state or audit file.** If `data/state.json` is missing a required
  field, is not valid JSON, or holds an unknown status, the run stops with an
  error (exit code 2) and writes nothing. The tool does not repair or rebuild
  the file; delete or restore it by hand. A damaged `data/audit.jsonl` is not
  checked at all: `audit` will fail on a malformed line.
- **Interrupted run.** Audit entries are appended before the state file is
  rewritten. If a run is interrupted between the two steps, the next run
  compares against the older state and logs the same changes again, so the
  audit log can contain duplicate entries. Existing entries are never altered.

## Tests

```
pytest
```

See `specs/001-kyc-expiry-tracker/` for the specification, plan and tasks.
