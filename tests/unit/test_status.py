from datetime import date, timedelta

import pytest

from kyc_tracker.status import Status, classify

REF = date(2026, 12, 8)


@pytest.mark.parametrize(
    "offset, expected",
    [
        (-1, Status.EXPIRED),         # day before the reference date
        (0, Status.EXPIRING_SOON),    # expires on the reference date
        (1, Status.EXPIRING_SOON),
        (30, Status.EXPIRING_SOON),   # day 30 is inclusive
        (31, Status.VALID),
        (365, Status.VALID),
        (-400, Status.EXPIRED),
    ],
)
def test_boundaries(offset, expected):
    assert classify(REF + timedelta(days=offset), REF) is expected


def test_status_values():
    assert [s.value for s in Status] == ["Expired", "Expiring Soon", "Valid"]


def test_same_inputs_same_result():
    expiry = date(2027, 1, 7)
    assert classify(expiry, REF) is classify(expiry, REF)
