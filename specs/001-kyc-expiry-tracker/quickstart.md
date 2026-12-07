# Quickstart: Validation Guide

## Prerequisites
Python 3.12; from the repo root: `python -m venv .venv`, activate it, then `pip install -e . pytest`.

## Run the tests
`pytest` — all tests must pass, including masking and boundary cases (day -1, 0, 30, 31).

## Scenario 1: classify (US1)
1. Delete `data/state.json` and `data/audit.jsonl` if present.
2. `python -m kyc_tracker list --reference-date 2026-12-08`
3. Expect every fictional document with a masked number (`*****` + last 4) and a status per the rules in [data-model.md](data-model.md).

## Scenario 2: filter and summary (US2)
1. `python -m kyc_tracker list --reference-date 2026-12-08 --status expired`
2. `python -m kyc_tracker summary --reference-date 2026-12-08`
3. Expect only Expired rows; summary counts sum to Total.

## Scenario 3: audit (US3)
1. After scenario 1, `python -m kyc_tracker audit` shows one initial entry per document.
2. Re-run scenario 1 with the same date: `audit` is unchanged.
3. Run `list --reference-date 2027-01-15`: documents whose status changed gain entries with previous status, new status, timestamp and reason; earlier entries are untouched.

## Scenario 4: errors
`python -m kyc_tracker list --reference-date 2026-13-45` prints a clear message, exits 2, and changes no files.

See [contracts/cli.md](contracts/cli.md) for the full command contract.
