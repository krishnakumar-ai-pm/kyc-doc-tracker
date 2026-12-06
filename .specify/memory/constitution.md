<!--
Sync Impact Report (temporary; remove before commit)
- Version change: (unversioned template) -> 1.0.0
- Modified principles: none renamed; all template placeholders replaced
- Added principles: I. Privacy First, II. Fictional Data Only, III. Test-First,
  IV. Auditability, V. Simplicity, VI. Clear, Deterministic Rules (6 principles instead of 5)
- Added sections: Data & Compliance Constraints, Development Workflow & Quality Gates
- Removed sections: none
- Deferred TODOs: none
-->
# KYC Document Expiry Tracker Constitution

## Core Principles

### I. Privacy First (NON-NEGOTIABLE)
Full ID numbers MUST NOT be stored, logged, displayed, or exported. Every ID number MUST be
masked so that only the last 4 characters are visible (e.g. `*****1234`) at the point of
ingestion, before it reaches storage, logs, UI, or test output. Masking MUST be covered by
automated tests.

Rationale: KYC identifiers are sensitive; the safest copy is the one never kept.

### II. Fictional Data Only (NON-NEGOTIABLE)
No real customer data may exist anywhere in the repository, including fixtures, seeds, tests,
docs, screenshots, and commit history. All sample data MUST be clearly fictional.

Rationale: Removing real data from git history is costly and incomplete; prevention is the only
reliable control.

### III. Test-First
Every feature MUST have automated tests written before or together with the code. All tests
MUST pass before a change is merged. Failing or skipped tests MUST NOT be merged without a
documented reason.

Rationale: Expiry and masking logic are compliance-relevant; regressions must be caught
automatically.

### IV. Auditability
Every status change (e.g. a document flagged as expired) MUST be recorded in an audit log with
a timestamp and a reason. Audit entries MUST be append-only and MUST NOT contain unmasked ID
numbers.

Rationale: Reviewers must be able to reconstruct why a document had a given status and when.

### V. Simplicity
Build the smallest working solution. Dependencies MUST be kept minimal and each new one
justified. Features not required by the current spec MUST NOT be built ahead of need (YAGNI).

Rationale: Less code and fewer dependencies mean a smaller attack surface and easier review.

### VI. Clear, Deterministic Rules
Expiry status MUST be one of exactly three values, computed deterministically from the
document's expiry date and a given reference date (never an implicit "now" inside the rule):
- **Expired**: expiry date is before the reference date.
- **Expiring soon**: expiry date is on or after the reference date and within 30 days of it
  (inclusive of day 30).
- **Valid**: expiry date is more than 30 days after the reference date.

These rules MUST be documented alongside the code and covered by boundary-case tests
(day 0, day 30, day 31, day before expiry).

Rationale: Identical inputs must always yield identical statuses so results are explainable and
testable.

## Data & Compliance Constraints

- Only masked ID values (last 4 characters visible) may cross any storage, logging, or display
  boundary.
- Sample and test data MUST be generated or hand-written as fictional.
- Audit log entries MUST include: document reference, previous status, new status, timestamp,
  and reason.

## Development Workflow & Quality Gates

- Tests MUST exist for each change and the full suite MUST pass before merge.
- Reviews MUST check compliance with Principles I-VI, including a scan for unmasked IDs and
  real-looking personal data.
- Any added dependency or non-spec feature MUST be justified in the plan or PR description.

## Governance

This constitution supersedes other practices. Amendments require a documented change with
rationale, an updated version, and a review of affected specs, plans, and tests. Versioning
follows semantic versioning: MAJOR for removing or redefining principles, MINOR for adding
principles or materially expanding guidance, PATCH for clarifications. Compliance is verified
in every plan's Constitution Check and in code review; violations MUST be fixed or explicitly
justified in the plan's complexity tracking.

**Version**: 1.0.0 | **Ratified**: 2026-12-07 | **Last Amended**: 2026-12-07
