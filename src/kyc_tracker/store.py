"""Loading the fictional customer data file.

Numbers are masked on load, so unmasked values never leave this module.
"""

import json
from pathlib import Path

from .masking import mask
from .models import DOCUMENT_TYPES, Customer, Document, parse_iso_date
from .status import Status


class DataError(Exception):
    """The data file is missing or invalid. Messages never contain document numbers."""


def load_customers(path) -> list[Customer]:
    path = Path(path)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise DataError(f"data file not found: {path}") from None
    except (OSError, json.JSONDecodeError) as exc:
        raise DataError(f"cannot read data file {path}: {type(exc).__name__}") from None

    try:
        entries = raw["customers"]
    except (KeyError, TypeError):
        raise DataError("data file must contain a 'customers' list") from None

    customers: list[Customer] = []
    seen_customers: set[str] = set()
    seen_documents: set[str] = set()
    for entry in entries:
        try:
            customer_id = entry["customer_id"]
            name = entry["name"]
            raw_docs = entry["documents"]
        except (KeyError, TypeError):
            raise DataError("each customer needs customer_id, name and documents") from None
        if customer_id in seen_customers:
            raise DataError(f"duplicate customer_id {customer_id}")
        seen_customers.add(customer_id)
        if not raw_docs:
            raise DataError(f"customer {customer_id} has no documents")

        documents = []
        for d in raw_docs:
            try:
                document_id = d["document_id"]
                doc_type = d["type"]
                number = d["number_masked"]
                expiry_text = d["expiry_date"]
            except (KeyError, TypeError):
                raise DataError(f"customer {customer_id} has an incomplete document") from None
            if document_id in seen_documents:
                raise DataError(f"duplicate document_id {document_id}")
            seen_documents.add(document_id)
            if doc_type not in DOCUMENT_TYPES:
                raise DataError(f"document {document_id}: unknown type '{doc_type}'")
            try:
                expiry = parse_iso_date(expiry_text)
            except ValueError:
                raise DataError(
                    f"document {document_id}: invalid expiry date (expected YYYY-MM-DD)"
                ) from None
            documents.append(Document(document_id, doc_type, mask(str(number)), expiry))
        customers.append(Customer(customer_id, name, tuple(documents)))
    return customers


def read_state(path) -> dict:
    """Last evaluated status per document: ``{document_id: {status, reference_date}}``."""
    path = Path(path)
    if not path.exists():
        return {}
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(state, dict):
            raise ValueError
        for record in state.values():
            Status(record["status"])
            record["reference_date"]
    except (OSError, ValueError, KeyError, TypeError):
        raise DataError(f"cannot read state file {path}") from None
    return state


def write_state(path, state: dict) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)
