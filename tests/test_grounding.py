from playbook.grounding import MIN_EVIDENCE_CHARS, evidence_in_source


def test_quote_matches_with_collapsed_whitespace():
    source = "Ingredients:\n  carbonated   water.\nCategory: beverage."
    assert evidence_in_source("Ingredients: carbonated water.", source)


def test_short_quote_is_rejected():
    source = "Ingredients: salt and water. Category: staple."
    assert len("salt") < MIN_EVIDENCE_CHARS
    assert not evidence_in_source("salt", source)


def test_quote_missing_from_source_is_rejected():
    source = "Ingredients: oats, honey. Category: snack."
    assert not evidence_in_source("high protein nutrition bars are staple foods", source)
