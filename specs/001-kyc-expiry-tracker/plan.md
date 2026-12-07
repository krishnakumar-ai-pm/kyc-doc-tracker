# Implementation Plan: KYC Document Expiry Tracker

**Branch**: `001-kyc-expiry-tracker` | **Date**: 2026-12-08 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/001-kyc-expiry-tracker/spec.md`

## Summary

A Python command-line tool that loads fictional customers and documents from a JSON file, classifies each document as Expired / Expiring Soon / Valid against an explicit reference date, and offers `list` (optional `--status` filter) and `summary` commands. Each run compares new statuses with the last evaluated status kept in a small JSON state file and appends any differences (plus initial entries) to a JSON Lines audit log. Document numbers are masked to the last 4 characters before they reach any storage, output or log.

## Technical Context

**Language/Version**: Python 3.12

**Primary Dependencies**: None at runtime (standard library only: `argparse`, `json`, `datetime`, `pathlib`); `pytest` for tests (dev only)

**Storage**: Files only: `data/customers.json` (fictional input), `data/state.json` (last status per document), `data/audit.jsonl` (append-only log)

**Testing**: pytest

**Target Platform**: Cross-platform command line (developed on Windows 11)

**Project Type**: CLI

**Performance Goals**: Instant for a few dozen documents (well under 1 second per command)

**Constraints**: No database, web framework or external services; deterministic classification; full document numbers never stored or shown

**Scale/Scope**: About 10 fictional customers and 15 documents

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Plan compliance | Status |
|-----------|-----------------|--------|
| I. Privacy First | Data file holds masked numbers only; a single `mask()` function is applied at load and again at every output boundary; tests assert no unmasked value appears in output, state or audit log | Pass |
| II. Fictional Data Only | Hand-written fictional dataset with obviously fake names and numbers; a test checks the fixture is marked fictional | Pass |
| III. Test-First | pytest unit, integration and CLI tests written before/with code; boundary tests for day -1, 0, 30, 31 | Pass |
| IV. Auditability | Append-only JSONL; entries carry document reference, previous status, new status, timestamp, reason; masked only | Pass |
| V. Simplicity | Standard library only; pytest the sole (dev) dependency; no unrequested features | Pass |
| VI. Clear, Deterministic Rules | `classify(expiry, reference)` is a pure function with no access to the clock; "today" is resolved only in the CLI layer; rules documented in its docstring | Pass |

**Post-design re-check**: Pass (see data-model.md and contracts/cli.md; no violations, so no Complexity Tracking).

## Project Structure

### Documentation (this feature)

```text
specs/001-kyc-expiry-tracker/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   └── cli.md
└── tasks.md             # Created later by /speckit-tasks
```

### Source Code (repository root)

```text
src/kyc_tracker/
├── __init__.py
├── masking.py       # mask(): keep last 4 characters
├── status.py        # Status enum and pure classify(expiry, reference)
├── models.py        # Customer, Document dataclasses
├── store.py         # load customers; read/write state file
├── audit.py         # append and read audit log (JSON Lines)
├── service.py       # evaluate(): classify, diff against state, audit, return rows
└── cli.py           # argparse entry point: list, summary, audit

data/
└── customers.json   # fictional sample data

tests/
├── unit/            # masking, classify boundaries, audit entry shape
├── integration/     # evaluate + state + audit across two reference dates
└── cli/             # command output and exit codes
pyproject.toml
```

**Structure Decision**: Single project with a `src/` layout. One small module per concern keeps the rules (`status.py`, `masking.py`) isolated and trivially testable.

## Complexity Tracking

No constitution violations; nothing to justify.
