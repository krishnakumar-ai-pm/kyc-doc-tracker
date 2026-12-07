"""Expiry status rules (constitution Principle VI).

Status is computed only from the expiry date and an explicit reference date.
Nothing here reads the clock. With d = (expiry - reference) in calendar days:

* ``d < 0``        -> Expired
* ``0 <= d <= 30`` -> Expiring Soon (day 0 and day 30 are both included)
* ``d > 30``       -> Valid
"""

from datetime import date
from enum import Enum

EXPIRING_SOON_DAYS = 30


class Status(Enum):
    EXPIRED = "Expired"
    EXPIRING_SOON = "Expiring Soon"
    VALID = "Valid"


def classify(expiry: date, reference: date) -> Status:
    days = (expiry - reference).days
    if days < 0:
        return Status.EXPIRED
    if days <= EXPIRING_SOON_DAYS:
        return Status.EXPIRING_SOON
    return Status.VALID
