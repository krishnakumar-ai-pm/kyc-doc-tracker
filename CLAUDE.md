# CLAUDE.md

KYC (Know Your Customer) Document Expiry Tracker: a CLI (Command Line Interface) tool that flags fictional customers' ID documents as Expired, Expiring Soon or Valid. Built spec-first with GitHub Spec Kit.

## Commands

Python 3.12+, no runtime dependencies (pytest is the only dev dependency). `uv` is the expected runner (the Stop hook and permissions use it).

```
uv run pytest -q                                   # all tests
uv run pytest tests/unit/test_status.py::test_name # single test
uv run python -m kyc_tracker list --reference-date 2026-12-08
```

CLI commands: `list [--status expired|expiring-soon|valid]`, `summary`, `audit`. Shared options: `--reference-date`, `--data`, `--state`, `--audit`. Bad input exits with code 2 and leaves state/audit files untouched. No linter is configured.

## Architecture

Small package in `src/kyc_tracker/`; layering is `cli.py` → `service.py` → (`status.py`, `store.py`, `audit.py`).

- `status.py`: pure `classify(expiry_date, reference_date)` → Expired (d<0) / Expiring Soon (0≤d≤30) / Valid (d>30). It never reads the clock. Only `cli.py` defaults the reference date to today.
- `service.py`: `evaluate()` classifies every document, then (when state and audit paths are given) diffs each status against `data/state.json`. It appends initial/change entries to `data/audit.jsonl` **before** rewriting state. A crash between the two writes can duplicate audit entries (documented as a known limitation). Unchanged statuses are not logged.
- `store.py`: loads customers and reads/writes state. It validates strictly and does not repair a bad state file.
- `masking.py` / `models.py`: ID numbers are masked at ingestion, so the full number never reaches storage, logs, or output.

`data/state.json` and `data/audit.jsonl` are runtime files (gitignored). `list` and `summary` write them. `audit` is read-only.

## Project rules (from `.specify/memory/constitution.md`)

- All data is fictional. Never add real customer data anywhere, including tests and fixtures.
- Only the last 4 characters of an ID number may be stored, logged, or displayed. Masking is covered by tests (`tests/cli/test_no_unmasked.py`).
- Status rules need boundary tests (day 0, 30, 31, day before expiry).
- Audit log is append-only and never contains unmasked numbers.
- Keep dependencies minimal and don't build features beyond the spec.

Feature specs, plans and tasks live in `specs/001-kyc-expiry-tracker/` (Spec Kit workflow; `speckit-*` skills in `.claude/skills/`).

## Workflow

- Spec first: a behaviour change starts in `specs/`, then the code.
- Work on a feature branch; changes reach `main` only through a pull request.
- One task from `tasks.md` per change; keep diffs small enough to review.
- Write or update tests from the acceptance criteria before the code.

## Never

- Never read, create or edit `.env` files or anything in `secrets/` (enforced by hook and permissions).
- Never store, log or print a full ID number.
- Never weaken, skip or delete a test to make the suite pass; ask the user instead.
- Never add a dependency without asking.
- Never change `.claude/settings.json` or `.claude/hooks/` without asking.

## Definition of done

1. `uv run pytest -q` passes (the Stop hook checks this).
2. New behaviour has tests traced to an acceptance criterion.
3. `specs/` is updated if behaviour changed.
4. You report what changed and how it was verified.

## Claude Code harness (`.claude/`)

- `protect-files.js` (PreToolUse, fail-closed): blocks Edit/Write/Bash that touch `.env*` or `secrets/`.
- `audit-log.js` (PostToolUse): appends agent actions to `.claude/audit.log` (gitignored).
- `verify-tests.js` (Stop): runs `uv run pytest -q` if the git tree is dirty and blocks finishing while tests fail.
- `settings.json` denies `curl` and `rm -rf`, and asks before `git push` and package installs.
- Hooks are Node scripts, so Node must be available.