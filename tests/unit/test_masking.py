from kyc_tracker.masking import mask


def test_keeps_last_four_and_masks_rest():
    assert mask("AB123456789") == "*******6789"


def test_masked_length_matches_input():
    assert len(mask("XY99887766")) == len("XY99887766")


def test_exactly_four_characters_unchanged():
    assert mask("1234") == "1234"


def test_shorter_than_four_is_fully_masked():
    assert mask("123") == "***"
    assert mask("A") == "*"
    assert mask("") == ""


def test_idempotent_on_masked_input():
    once = mask("P1234567890")
    assert mask(once) == once
    assert mask("*****1234") == "*****1234"


def test_no_more_than_four_unmasked_characters():
    out = mask("SECRETNUMBER99")
    assert out.count("*") == len(out) - 4
