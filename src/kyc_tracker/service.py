"""Evaluation: classify every document against an explicit reference date,
and (optionally) record status changes in the audit log."""

from dataclasses import dataclass
from datetime import date, datetime, timezone

from .audit import append_entry
from .models import Customer, Document
from .status import Status, classify
from .store import read_state, write_state


@dataclass(frozen=True)
class Row:
    customer: Customer
    document: Document
    status: Status


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def evaluate(customers: list[Customer], reference_date: date, *,
             state_path=None, audit_path=None, clock=_utc_now) -> list[Row]:
    """Classify all documents.

    When ``state_path`` and ``audit_path`` are given, each status is compared
    with the last evaluated one: a first evaluation is logged as an initial
    entry, a difference as a change entry, and an unchanged status is not
    logged. Audit entries are appended before the state file is rewritten.
    """
    rows = [
        Row(customer, document, classify(document.expiry_date, reference_date))
        for customer in customers
        for document in customer.documents
    ]
    if state_path is None or audit_path is None:
        return rows

    state = read_state(state_path)
    for row in rows:
        doc = row.document
        previous = state.get(doc.document_id, {}).get("status")
        if previous != row.status.value:
            if previous is None:
                reason = "Initial evaluation"
            else:
                days = (doc.expiry_date - reference_date).days
                n = abs(days)
                unit = "day" if n == 1 else "days"
                when = f"Expired {n} {unit} ago" if days < 0 else f"Expiry in {n} {unit}"
                reason = f"{when} as of {reference_date.isoformat()}"
            append_entry(audit_path, {
                "timestamp": clock().isoformat(),
                "document_id": doc.document_id,
                "number_masked": doc.number_masked,
                "previous_status": previous,
                "new_status": row.status.value,
                "reference_date": reference_date.isoformat(),
                "reason": reason,
            })
        state[doc.document_id] = {"status": row.status.value,
                                  "reference_date": reference_date.isoformat()}
    write_state(state_path, state)
    return rows


def summarise(rows: list[Row]) -> dict[Status, int]:
    """Count documents per status; every status is present, in enum order."""
    counts = {status: 0 for status in Status}
    for row in rows:
        counts[row.status] += 1
    return counts
