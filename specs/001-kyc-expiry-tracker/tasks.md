---
description: "Task list for KYC Document Expiry Tracker"
---

# Tasks: KYC Document Expiry Tracker

**Input**: Design documents from `/specs/001-kyc-expiry-tracker/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/cli.md, quickstart.md

**Tests**: Included. The constitution (Principle III) requires tests written before or together with code. Write each story's tests first and confirm they fail before implementing.

**Organization**: Grouped by user story so each can be implemented and tested independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on incomplete tasks)
- **[Story]**: US1, US2, US3 (maps to spec.md)

## Phase 1: Setup

- [X] T001 Create the project skeleton from plan.md: `src/kyc_tracker/__init__.py`, `tests/unit/`, `tests/integration/`, `tests/cli/`, `data/`
- [X] T002 Create `pyproject.toml` (Python >=3.12, no runtime dependencies, `pytest` as dev dependency, `src` layout, pytest `pythonpath`/`testpaths` config, console entry `kyc-tracker`)
- [X] T003 [P] Add `.gitignore` entries for `.venv/`, `__pycache__/`, `.pytest_cache/`, `data/state.json`, `data/audit.jsonl`

---

## Phase 2: Foundational (blocks all user stories)

**Purpose**: The masking rule, status rule and data loading that every story depends on.

- [X] T004 [P] Write unit tests in `tests/unit/test_masking.py` for `mask()`: keeps last 4 characters, replaces the rest with `*`, fully masks values shorter than 4, idempotent on already-masked input (data-model.md `Document.number_masked`)
- [X] T005 [P] Write boundary tests in `tests/unit/test_status.py` for `classify(expiry, reference)`: day -1 → Expired, day 0 → Expiring Soon, day 30 → Expiring Soon, day 31 → Valid (data-model.md `Status` rule)
- [X] T006 [P] Implement `mask()` in `src/kyc_tracker/masking.py` (data-model.md `Document.number_masked`)
- [X] T007 [P] Implement the `Status` enum and the pure `classify(expiry, reference)` function with the rules documented in its docstring, no clock access, in `src/kyc_tracker/status.py` (data-model.md `Status`)
- [X] T008 [P] Implement `Customer` and `Document` dataclasses in `src/kyc_tracker/models.py` (data-model.md `Customer.customer_id`, `Customer.name`, `Customer.documents`, `Document.document_id`, `Document.type`, `Document.expiry_date`)
- [X] T009 Write loader tests in `tests/unit/test_store.py`: valid file loads and masks numbers; duplicate `Document.document_id`, unknown `Document.type`, non-ISO `Document.expiry_date`, or a customer with no `Customer.documents` raise a clear error naming the problem without echoing any unmasked number
- [X] T010 Implement `load_customers(path)` in `src/kyc_tracker/store.py`: validate per data-model.md (`Customer.documents`, `Document.document_id`, `Document.type`, `Document.expiry_date`), apply `mask()` to `Document.number_masked`
- [X] T011 Create the fictional dataset `data/customers.json`: about 10 obviously fictional customers and 15 documents with pre-masked numbers; include documents landing on day -1, 0, 30 and 31 relative to 2026-12-08, all three document types, and a customer with multiple documents; add a top-level `"fictional": true` marker
- [X] T012 [P] Add a test in `tests/unit/test_dataset.py` that `data/customers.json` is marked fictional, loads cleanly, and contains no value longer than 4 unmasked characters in `number_masked`

**Checkpoint**: masking, classification and data loading work and pass tests.

---

## Phase 3: User Story 1 - See every document with its expiry status (P1) 🎯 MVP

**Goal**: `list` shows every document with masked number and correct status for a reference date.

**Independent Test**: Run `list --reference-date 2026-12-08` on the fictional dataset; every document appears with the expected status and masked number (quickstart.md Scenario 1, Scenario 4).

### Tests for User Story 1

- [X] T013 [P] [US1] Write service tests in `tests/integration/test_service_list.py`: `evaluate()` returns one row per document with the correct status for the dataset at 2026-12-08, including the day 0/30/31 documents
- [X] T014 [P] [US1] Write CLI tests in `tests/cli/test_list.py`: output has customer, document id, type, masked number, expiry date, status columns; no full number appears; `--reference-date` defaults to today when omitted (clock patched); invalid date exits 2 with a message on stderr (contracts/cli.md `list`, Errors)

### Implementation for User Story 1

- [X] T015 [US1] Implement `evaluate(customers, reference_date)` returning rows (customer, document, status) in `src/kyc_tracker/service.py` (no state or audit yet)
- [X] T016 [US1] Implement `src/kyc_tracker/cli.py` and `src/kyc_tracker/__main__.py` with argparse, global options `--reference-date --data --state --audit`, the `list` command table output, and error handling (exit 2, stderr) per contracts/cli.md

**Checkpoint**: `list` works end to end; MVP deliverable.

---

## Phase 4: User Story 2 - Filter by status and see summary counts (P2)

**Goal**: `list --status` narrows the rows; `summary` prints counts per status.

**Independent Test**: quickstart.md Scenario 2: filtered list shows only matching rows; summary counts sum to Total; empty filter shows "No documents match."

### Tests for User Story 2

- [X] T017 [P] [US2] Write tests in `tests/cli/test_filter_summary.py`: each `--status` value (`expired`, `expiring-soon`, `valid`) returns only matching rows; empty result prints `No documents match.`; `summary` prints three status counts plus Total and they sum correctly; invalid `--status` value exits 2; a filtered `list` still evaluates (and audits) all documents, not just the matching ones (contracts/cli.md `list`, `summary`)

### Implementation for User Story 2

- [X] T018 [US2] Add `--status` filter option and "No documents match." output to the `list` command in `src/kyc_tracker/cli.py`; the filter is applied only after all documents have been evaluated, so filtering never changes which documents are audited
- [X] T019 [US2] Add `summarise(rows)` to `src/kyc_tracker/service.py` and the `summary` command to `src/kyc_tracker/cli.py`

**Checkpoint**: US1 and US2 both work independently.

---

## Phase 5: User Story 3 - Audit trail of status changes (P3)

**Goal**: Each evaluation compares with the last stored status and appends audit entries; `audit` shows the log.

**Independent Test**: quickstart.md Scenario 3: initial entries on first run, none on a repeat, change entries after moving the reference date, earlier entries untouched.

### Tests for User Story 3

- [X] T020 [P] [US3] Write unit tests in `tests/unit/test_audit.py`: entries contain all of data-model.md `Audit entry.timestamp`, `Audit entry.document_id`, `Audit entry.number_masked`, `Audit entry.previous_status`, `Audit entry.new_status`, `Audit entry.reference_date`, `Audit entry.reason`; file opened append-only; existing lines never rewritten; no unmasked number can be written
- [X] T021 [P] [US3] Write integration tests in `tests/integration/test_audit_flow.py` with an injected clock: first run logs an initial entry per document (previous null); repeat run at the same date adds nothing; later reference date adds entries only for documents whose status changed, with correct previous/new status and reason; state file updated after the audit append
- [X] T022 [P] [US3] Write CLI tests in `tests/cli/test_audit_cmd.py`: `audit` prints entries in order with masked numbers only, prints `No audit entries.` when empty, and an invalid reference date leaves state and audit files unchanged (research.md D6)

### Implementation for User Story 3

- [X] T023 [P] [US3] Implement `append_entry()` and `read_entries()` for JSON Lines in `src/kyc_tracker/audit.py`, writing every field per data-model.md `Audit entry.timestamp`, `Audit entry.document_id`, `Audit entry.number_masked`, `Audit entry.previous_status` (nullable, null on first evaluation), `Audit entry.new_status`, `Audit entry.reference_date`, `Audit entry.reason`
- [X] T024 [P] [US3] Implement `read_state()` and `write_state()` for `data/state.json` in `src/kyc_tracker/store.py`, storing per document data-model.md `State record.status` and `State record.reference_date`
- [X] T025 [US3] Extend `evaluate()` in `src/kyc_tracker/service.py` to diff against state, append audit entries (initial and change), then write state; build `Audit entry.reason` per data-model.md: `Initial evaluation` for a first evaluation, otherwise `Expiry in N days as of <reference date>`, or `Expired N days ago as of <reference date>` if already expired (`day` instead of `days` when N is 1); accept an injectable clock
- [X] T026 [US3] Add the read-only `audit` command to `src/kyc_tracker/cli.py` and make `list` and `summary` pass the state and audit paths to `evaluate()` (contracts/cli.md `audit`)

**Checkpoint**: all three stories work independently.

---

## Phase 6: Polish & Cross-Cutting

- [X] T027 [P] Add a privacy sweep test in `tests/cli/test_no_unmasked.py` that runs every command and asserts no string longer than 4 unmasked characters from any document number appears in stdout, stderr, state or audit files (Principle I)
- [X] T028 [P] Write `README.md` with setup, the three commands and the status rules (Principle VI documentation)
- [X] T029 Run the full `pytest` suite and walk through every scenario in quickstart.md; fix any gaps
- [X] T030 Final constitution review: scan repo for real-looking personal data and unmasked IDs (Principles I, II)

---

## Dependencies & Execution Order

- Phase 1 → Phase 2 → user stories → Polish.
- US1 depends only on Phase 2. US2 builds on the `list` command from US1 (T018 edits `cli.py` after T016). US3 extends `evaluate()` from US1 (T025 after T015) but is otherwise independent of US2.
- Within each story: tests first (must fail), then implementation.
- T026 touches `cli.py` after US1/US2 edits, so run it after T018/T019.

## Parallel Opportunities

- Phase 2: T004, T005, T006, T007, T008 and T012 touch different files.
- US1: T013 and T014 together.
- US3: T020, T021, T022 together; then T023 and T024 together.
- Polish: T027 and T028 together.

## Implementation Strategy

1. **MVP**: Phases 1, 2 and 3 (T001–T016) deliver a working `list` with correct, masked statuses.
2. Add US2 (filter and summary), then US3 (audit), validating each with its quickstart scenario.
3. Finish with Polish and the constitution review before merge.
