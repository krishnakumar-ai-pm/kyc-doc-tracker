"""Evaluation: classify every document against an explicit reference date."""

from dataclasses import dataclass
from datetime import date

from .models import Customer, Document
from .status import Status, classify


@dataclass(frozen=True)
class Row:
    customer: Customer
    document: Document
    status: Status


def evaluate(customers: list[Customer], reference_date: date) -> list[Row]:
    return [
        Row(customer, document, classify(document.expiry_date, reference_date))
        for customer in customers
        for document in customer.documents
    ]
