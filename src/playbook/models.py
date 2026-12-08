"""Model boundary used by the validator.

Production code depends on ``LanguageModel``. ``ScriptedModel`` replays
pinned completions so the eval gate runs with no API key and no network.
``KeywordModel`` is a crude second stand-in used by the local demo: two
instances with different phrase lists disagree on purpose.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Mapping, Protocol


class ModelError(Exception):
    """A model call failed. The validator routes the case to review."""


class OutputParseError(Exception):
    """A completion did not match the JSON contract."""


class LanguageModel(Protocol):
    """The only surface a hosted model client needs to implement."""

    name: str

    def complete(self, *, system: str, user: str) -> str:
        """Return raw completion text. Raise ModelError on transport failure."""


@dataclass(frozen=True)
class Claim:
    field: str
    value: str
    evidence: str


@dataclass(frozen=True)
class ModelOutput:
    eligible: bool
    category: str
    claims: tuple[Claim, ...]
    raw: str


_CASE_ID = re.compile(r"^CASE_ID:\s*(\S+)\s*$", re.MULTILINE)
_CATEGORY = re.compile(r"Category:\s*([A-Za-z]+)")
_INGREDIENTS = re.compile(r"Ingredients:[^.]+")


def strip_fences(raw: str) -> str:
    """Drop a single leading markdown fence so a chatty model still parses."""
    text = raw.strip()
    if not text.startswith("```"):
        return text
    lines = text.splitlines()
    if lines and lines[0].startswith("```"):
        lines = lines[1:]
    if lines and lines[-1].strip() == "```":
        lines = lines[:-1]
    return "\n".join(lines).strip()


def _claim_value(field: str, value: object) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str) and value.strip():
        text = value.strip()
        if field == "eligible" and text.casefold() not in {"true", "false"}:
            raise OutputParseError("eligible claim value must be true or false")
        return text
    raise OutputParseError(f"claim value for {field} must be a string or boolean")


def parse_model_output(raw: str) -> ModelOutput:
    """Parse the JSON contract. Unknown keys are ignored. Missing keys fail."""
    try:
        data = json.loads(strip_fences(raw))
    except json.JSONDecodeError as exc:
        raise OutputParseError("completion is not JSON") from exc
    if not isinstance(data, dict):
        raise OutputParseError("completion JSON must be an object")
    if "eligible" not in data or "category" not in data or "claims" not in data:
        raise OutputParseError("completion must include eligible, category, and claims")
    if not isinstance(data["eligible"], bool):
        raise OutputParseError("eligible must be a JSON boolean")
    category = data["category"]
    if not isinstance(category, str) or not category.strip():
        raise OutputParseError("category must be a non-empty string")
    claims_raw = data["claims"]
    if not isinstance(claims_raw, list):
        raise OutputParseError("claims must be a list")
    claims: list[Claim] = []
    for item in claims_raw:
        if not isinstance(item, dict):
            raise OutputParseError("each claim must be an object")
        field = item.get("field")
        evidence = item.get("evidence")
        if not isinstance(field, str) or not field.strip():
            raise OutputParseError("claim field must be a non-empty string")
        if not isinstance(evidence, str):
            raise OutputParseError("claim evidence must be a string")
        claims.append(
            Claim(
                field=field.strip(),
                value=_claim_value(field.strip(), item.get("value")),
                evidence=evidence,
            )
        )
    return ModelOutput(
        eligible=data["eligible"],
        category=category.strip(),
        claims=tuple(claims),
        raw=raw,
    )


class ScriptedModel:
    """Replay a pinned completion keyed by ``CASE_ID`` in the user prompt.

    Values may be JSON objects (serialized on the way out) or raw strings
    (used to simulate a broken completion).
    """

    def __init__(self, name: str, completions: Mapping[str, object]) -> None:
        self.name = name
        stored: dict[str, str] = {}
        for case_id, completion in completions.items():
            if isinstance(completion, str):
                stored[case_id] = completion
            else:
                stored[case_id] = json.dumps(completion)
        self._completions = stored

    def complete(self, *, system: str, user: str) -> str:
        del system
        match = _CASE_ID.search(user)
        if match is None:
            raise ModelError("scripted model requires CASE_ID in the user prompt")
        case_id = match.group(1)
        try:
            return self._completions[case_id]
        except KeyError as exc:
            raise ModelError(f"no scripted completion for {case_id}") from exc


def _span(source: str, needle: str) -> str:
    """Return the source slice that matches needle, preserving source casing."""
    exact = source.find(needle)
    if exact >= 0:
        return source[exact : exact + len(needle)]
    folded = source.casefold().find(needle.casefold())
    if folded < 0:
        return ""
    return source[folded : folded + len(needle)]


@dataclass(frozen=True)
class KeywordModel:
    """Deterministic stand-in with a phrase list, not a language model.

    ``ineligible_if_present`` is matched against the source. The first hit
    marks the item ineligible and is used as the evidence quote. With no hit
    the item is eligible and the ingredients clause is the quote. Two
    instances with different lists are the demo's primary and secondary.
    """

    name: str
    ineligible_if_present: tuple[str, ...]

    def complete(self, *, system: str, user: str) -> str:
        del system
        if "SOURCE:\n" not in user:
            raise ModelError("keyword model requires a SOURCE block")
        source = user.split("SOURCE:\n", 1)[1]
        category_match = _CATEGORY.search(source)
        ingredients_match = _INGREDIENTS.search(source)
        if category_match is None or ingredients_match is None:
            return "keyword model could not read category and ingredients"
        category = category_match.group(1)
        marker = next(
            (phrase for phrase in self.ineligible_if_present if phrase.casefold() in source.casefold()),
            None,
        )
        eligible = marker is None
        if marker is None:
            eligible_evidence = ingredients_match.group(0).strip()
            eligible_value = "true"
        else:
            eligible_evidence = _span(source, marker)
            eligible_value = "false"
        payload = {
            "eligible": eligible,
            "category": category,
            "claims": [
                {
                    "field": "eligible",
                    "value": eligible_value,
                    "evidence": eligible_evidence,
                },
                {
                    "field": "category",
                    "value": category,
                    "evidence": _span(source, f"Category: {category}"),
                },
            ],
        }
        return json.dumps(payload)
