"""Document number masking (constitution Principle I).

Only the last 4 characters of a document number may ever be shown, stored or
logged. Everything before them is replaced with ``*``. Values shorter than
4 characters are fully masked. Masking is idempotent.
"""

VISIBLE = 4
MASK_CHAR = "*"


def mask(value: str) -> str:
    if len(value) < VISIBLE:
        return MASK_CHAR * len(value)
    return MASK_CHAR * (len(value) - VISIBLE) + value[-VISIBLE:]
