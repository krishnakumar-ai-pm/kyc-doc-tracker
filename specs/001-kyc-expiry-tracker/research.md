# Research: KYC Document Expiry Tracker

No NEEDS CLARIFICATION items remained after the technical context was supplied. Decisions below record the design choices the plan depends on.

## D1: Day arithmetic
- **Decision**: Use `datetime.date` and `(expiry - reference).days`. Expired if `< 0`; Expiring Soon if `0..30`; Valid if `> 30`.
- **Rationale**: Calendar-day arithmetic on dates avoids time-zone and time-of-day effects and matches the constitution's boundaries.
- **Alternatives**: `datetime` with times (rejected: introduces ambiguity at midnight).

## D2: Where the clock lives
- **Decision**: Only the CLI layer calls `date.today()` when `--reference-date` is omitted. All other code receives the date as an argument. Audit timestamps come from an injectable clock function (default: current UTC time) so tests are deterministic.
- **Rationale**: Principle VI forbids an implicit "now" inside the rule.
- **Alternatives**: Global `now()` in the service (rejected: untestable, violates the principle).

## D3: Masking at ingestion
- **Decision**: The sample data file stores numbers already masked (`*****1234`); `mask()` is nevertheless applied on load and is idempotent. Numbers shorter than 4 characters are fully masked. Output and audit code only ever receive masked values.
- **Rationale**: Principle I forbids storing full numbers anywhere, including fixtures.
- **Alternatives**: Store full fictional numbers and mask on display (rejected: contradicts the constitution).

## D4: State and audit persistence
- **Decision**: `state.json` maps document id to `{status, reference_date}`; `audit.jsonl` gets one JSON object per line, opened in append mode only. State is written after the audit entries for a run are appended.
- **Rationale**: Matches the clarified rule (compare with the most recent evaluation; log initial entry on first sight). Append mode gives append-only behaviour without extra machinery.
- **Alternatives**: Single JSON file for both (rejected: audit must be append-only); SQLite (rejected: out of scope per request).

## D5: Which commands write the audit log
- **Decision**: `list` and `summary` both evaluate and therefore update state and audit. An `audit` command only reads the log (needed for FR-009).
- **Rationale**: Any view at a new reference date is an evaluation; the spec requires every status change to be recorded. `audit` was added because FR-009 requires viewing the log; it is a read-only command.
- **Alternatives**: Separate `evaluate` command (rejected: extra surface beyond request).

## D6: Invalid input
- **Decision**: Invalid `--reference-date` (not ISO `YYYY-MM-DD`) or an invalid expiry date in the data file produces a clear message on stderr and exit code 2, with no state or audit changes.
- **Rationale**: FR-010.
