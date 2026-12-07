"""Customer and Document records (see specs/001-kyc-expiry-tracker/data-model.md)."""

import re
from dataclasses import dataclass, field
from datetime import date

DOCUMENT_TYPES = ("passport", "driving_licence", "national_id")

_ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def parse_iso_date(text: str) -> date:
    """Parse a strict ``YYYY-MM-DD`` date; raise ValueError otherwise."""
    if not isinstance(text, str) or not _ISO_DATE.fullmatch(text):
        raise ValueError("expected a date in YYYY-MM-DD format")
    return date.fromisoformat(text)


@dataclass(frozen=True)
class Document:
    document_id: str
    type: str
    number_masked: str
    expiry_date: date


@dataclass(frozen=True)
class Customer:
    customer_id: str
    name: str
    documents: tuple[Document, ...] = field(default_factory=tuple)
