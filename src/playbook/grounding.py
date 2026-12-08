"""Claim-to-source checks.

A claim is grounded when its evidence is a verbatim quote from the source
after whitespace is collapsed. Short quotes are rejected because they match
by accident ("salt", "a", "no").
"""

from __future__ import annotations

MIN_EVIDENCE_CHARS = 8


def normalize(text: str) -> str:
    return " ".join(text.split()).casefold()


def evidence_in_source(evidence: str, source: str) -> bool:
    quote = normalize(evidence)
    if len(quote) < MIN_EVIDENCE_CHARS:
        return False
    return quote in normalize(source)
