# Data Model: KYC Document Expiry Tracker

## Status (enumeration)
`Expired`, `Expiring Soon`, `Valid`. Derived, never entered by hand.

Rule (reference date R, expiry E, d = (E - R) in days): d < 0 → Expired; 0 ≤ d ≤ 30 → Expiring Soon; d > 30 → Valid.

## Customer
| Field | Type | Notes |
|-------|------|-------|
| customer_id | string | Unique, e.g. `C001` |
| name | string | Obviously fictional |
| documents | list of Document | One or more |

## Document
| Field | Type | Notes |
|-------|------|-------|
| document_id | string | Unique across the file, e.g. `D001`; the "document reference" in the audit log |
| type | enum | `passport`, `driving_licence`, `national_id` |
| number_masked | string | Last 4 characters visible, others `*`; never a full number |
| expiry_date | date | ISO `YYYY-MM-DD` |

Validation: unique ids; known type; valid ISO expiry date; number masked on load.

## State record (`data/state.json`)
Object keyed by `document_id`: `{ "status": Status, "reference_date": date }`. Holds the status from the most recent evaluation.

## Audit entry (`data/audit.jsonl`, one JSON object per line, append-only)
| Field | Type | Notes |
|-------|------|-------|
| timestamp | string | UTC ISO 8601 time the change was detected |
| document_id | string | Document reference |
| number_masked | string | Masked only |
| previous_status | Status or null | Null for the first evaluation |
| new_status | Status | |
| reference_date | date | Reference date used |
| reason | string | `Initial evaluation` on first evaluation; otherwise `Expiry in N days as of <reference date>` for a document not yet expired, or `Expired N days ago as of <reference date>` for an expired one (`day` instead of `days` when N is 1; e.g. `Expiry in 25 days as of 2026-12-08`, `Expired 1 day ago as of 2026-12-09`) |

## Transitions
- No state record → write initial entry (previous null).
- Computed status differs from state → write change entry.
- Same status → no entry. State is updated after the audit append.
