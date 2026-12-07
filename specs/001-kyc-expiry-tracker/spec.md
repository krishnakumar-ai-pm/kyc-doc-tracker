# Feature Specification: KYC Document Expiry Tracker

**Feature Branch**: `001-kyc-expiry-tracker`

**Created**: 2026-12-08

**Status**: Draft

**Input**: User description: "Build a KYC Document Expiry Tracker for a bank's KYC operations team. Analysts need to see which customers' identity documents (passport, driving licence, national ID) are expired or about to expire, so they can request renewals before the customer's account falls out of KYC compliance. For each document, the tracker classifies status as Expired, Expiring Soon (within 30 days) or Valid, based on a given reference date. Analysts can list all documents, filter by status, and see a summary count per status. Document numbers are always shown masked (last 4 characters only). Every status change is recorded in an audit log with timestamp and reason. Uses a small set of fictional customers and documents."

## Clarifications

### Session 2026-12-08

- Q: When the analyst picks a new reference date, which earlier status should the audit log compare each document against? → A: The status from the most recent evaluation, kept between evaluations; log only differences, plus an "initial" entry on a document's first evaluation.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - See every document with its expiry status (Priority: P1)

A KYC analyst picks a reference date (e.g. today) and views all customer identity documents. Each row shows the customer, document type (passport, driving licence, national ID), masked document number, expiry date and a computed status: Expired, Expiring Soon or Valid.

**Why this priority**: This is the core value: spotting documents that need renewal before customers fall out of KYC compliance.

**Independent Test**: Load the fictional dataset, supply a reference date, and confirm every document appears with the correct status and a masked number.

**Acceptance Scenarios**:

1. **Given** a document expiring before the reference date, **When** the analyst lists documents, **Then** it shows as Expired.
2. **Given** a document expiring on the reference date or up to 30 days after it (day 30 inclusive), **When** the analyst lists documents, **Then** it shows as Expiring Soon.
3. **Given** a document expiring 31 or more days after the reference date, **When** the analyst lists documents, **Then** it shows as Valid.
4. **Given** any document, **When** it is displayed, **Then** only the last 4 characters of its number are visible and all earlier characters are replaced by mask characters.

---

### User Story 2 - Filter by status and see summary counts (Priority: P2)

The analyst filters the list to one status (e.g. Expiring Soon) to build a renewal work queue, and sees a summary showing how many documents are Expired, Expiring Soon and Valid.

**Why this priority**: Turns the full list into an actionable work queue and gives a quick compliance overview.

**Independent Test**: Apply each status filter and compare results and summary counts against the known dataset.

**Acceptance Scenarios**:

1. **Given** the dataset and a reference date, **When** the analyst filters by Expired, **Then** only Expired documents are listed.
2. **Given** the dataset and a reference date, **When** the analyst views the summary, **Then** counts for Expired, Expiring Soon and Valid are shown and add up to the total number of documents.
3. **Given** a filter with no matching documents, **When** applied, **Then** an empty result with a clear "no documents" message is shown and the count is zero.

---

### User Story 3 - Audit trail of status changes (Priority: P3)

When a document's status changes (e.g. Valid becomes Expiring Soon after the reference date moves forward), the change is recorded in an audit log with timestamp and reason. The analyst can review this log.

**Why this priority**: Required for compliance review, but depends on the status classification in Story 1.

**Independent Test**: Evaluate the dataset at one reference date, then at a later date, and confirm one log entry per changed document with previous status, new status, timestamp and reason.

**Acceptance Scenarios**:

1. **Given** a document previously Valid, **When** the reference date moves so it becomes Expiring Soon, **Then** an audit entry records document reference, previous status, new status, timestamp and reason.
2. **Given** no document changes status, **When** statuses are re-evaluated, **Then** no new audit entries are added.
3. **Given** existing audit entries, **When** new evaluations occur, **Then** earlier entries remain unchanged (append-only).
4. **Given** any audit entry, **When** viewed, **Then** it contains only the masked document number.

---

### Edge Cases

- Expiry date equals the reference date: Expiring Soon (not Expired).
- Expiry date is exactly 30 days after the reference date: Expiring Soon; 31 days: Valid; the day before the reference date: Expired.
- First evaluation of a document (no previous status): recorded as an initial-status entry with reason indicating first evaluation.
- Re-evaluating at the same reference date, or at a different date that yields the same statuses, adds no audit entries.
- Document number shorter than 4 characters: masked safely without revealing more than the available characters (fully masked if shorter than 4).
- Customer holding multiple documents of different types, each classified independently.
- Invalid reference date or expiry date: rejected with a clear message, no status assigned. An omitted reference date is not an error: it defaults to today, resolved at the command line and passed in explicitly.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST hold a small fictional set of customers, each with one or more identity documents of type passport, driving licence or national ID.
- **FR-002**: System MUST classify each document as exactly one of Expired (expiry before reference date), Expiring Soon (expiry on or after the reference date and within 30 days, inclusive of day 30) or Valid (more than 30 days after).
- **FR-003**: System MUST compute status solely from the document's expiry date and an explicitly supplied reference date, never an implicit current date. When the analyst supplies no reference date, today's date is resolved once at the command-line edge and passed in explicitly; the classification rule itself never reads the clock.
- **FR-004**: Analysts MUST be able to list all documents with customer, type, masked number, expiry date and status.
- **FR-005**: Analysts MUST be able to filter the list by a single status.
- **FR-006**: Analysts MUST be able to see a summary count per status for the chosen reference date.
- **FR-007**: System MUST show document numbers masked so only the last 4 characters are visible, everywhere (lists, summaries, audit log, errors, test output); full numbers MUST NOT be stored, logged or displayed.
- **FR-008**: System MUST compare each document's newly computed status with its status from the most recent evaluation (retained between evaluations) and, when they differ, record the change in an append-only audit log containing document reference, previous status, new status, timestamp and reason. A document's first evaluation MUST be logged as an initial-status entry; re-evaluating with unchanged status MUST NOT add entries.
- **FR-009**: Analysts MUST be able to view the audit log.
- **FR-010**: System MUST reject invalid dates with a clear message rather than guessing a status.
- **FR-011**: All sample data MUST be clearly fictional.

### Key Entities

- **Customer**: A fictional bank customer with an identifier and name; holds one or more identity documents.
- **Identity Document**: Belongs to a customer; has a type (passport, driving licence, national ID), a masked number, an expiry date and a current status.
- **Reference Date**: The date against which expiry is judged; supplied by the analyst.
- **Audit Entry**: Immutable record of a status change: document reference, previous status, new status, timestamp, reason.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: An analyst can identify all Expired and Expiring Soon documents for a given reference date in under 1 minute.
- **SC-002**: 100% of documents are classified correctly at the boundaries (day before expiry, day 0, day 30, day 31) for the fictional dataset.
- **SC-003**: 100% of displayed or recorded document numbers show only their last 4 characters.
- **SC-004**: Summary counts always sum to the total number of documents.
- **SC-005**: 100% of status changes have a corresponding audit entry with timestamp and reason, and no audit entry is altered after creation.

## Assumptions

- Users are KYC analysts; authentication and roles are out of scope for this version.
- The dataset is a small fixed set of fictional customers and documents; importing real data or editing documents is out of scope.
- Status changes arise from re-evaluating documents at a new reference date; renewal workflows and customer notifications are out of scope.
- The 30-day window uses calendar days.
- Audit timestamps record when the change was detected (system time), distinct from the reference date, which is also recorded in the reason.
- Masking character is `*`, e.g. `*****1234`.
