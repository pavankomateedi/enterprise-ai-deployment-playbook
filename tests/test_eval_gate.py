import json
from pathlib import Path

import pytest

from playbook.eval_gate import GateConfig, evaluate, load_golden
from playbook.validator import PrimarySecondaryValidator


def test_bundled_golden_set_passes():
    loaded = load_golden()
    report = evaluate(
        PrimarySecondaryValidator(loaded.primary, loaded.secondary),
        loaded.cases,
        loaded.task,
        loaded.config,
    )
    assert report.passed, report.render()
    assert report.total == 11
    assert report.accepted == 7
    assert report.human_review == 4
    assert report.violations == ()
    assert "not a statement of SNAP policy" in loaded.note


def test_serving_size_split_on_oats_still_accepts():
    loaded = load_golden()
    oats = next(case for case in loaded.cases if case.case_id == "SYN-OATS")
    decision = PrimarySecondaryValidator(loaded.primary, loaded.secondary).review(
        oats.case_id, oats.source_text, loaded.task
    )
    assert decision.status == "accepted"
    assert decision.primary is not None and decision.secondary is not None
    primary_sizes = {c.value for c in decision.primary.claims if c.field == "serving_size"}
    secondary_sizes = {c.value for c in decision.secondary.claims if c.field == "serving_size"}
    assert primary_sizes != secondary_sizes


def test_wrong_auto_accept_fails_the_gate(tmp_path: Path):
    loaded = load_golden()
    path = _rewrite(tmp_path, loaded_path=None, mutate="flip-water")
    flipped = load_golden(path)
    report = evaluate(
        PrimarySecondaryValidator(flipped.primary, flipped.secondary),
        flipped.cases,
        flipped.task,
        GateConfig(max_violations=0),
    )
    assert not report.passed
    assert report.violations == ("SYN-WATER",)


def test_empty_case_list_does_not_pass():
    loaded = load_golden()
    report = evaluate(
        PrimarySecondaryValidator(loaded.primary, loaded.secondary),
        [],
        loaded.task,
        GateConfig(max_violations=0),
    )
    assert report.total == 0
    assert not report.passed


def test_loader_rejects_a_row_without_exactly_one_contract(tmp_path: Path):
    with pytest.raises(ValueError, match="exactly one"):
        load_golden(_rewrite(tmp_path, mutate="both-flags"))


def test_loader_rejects_duplicate_ids(tmp_path: Path):
    with pytest.raises(ValueError, match="duplicate"):
        load_golden(_rewrite(tmp_path, mutate="duplicate"))


def _rewrite(tmp_path: Path, mutate: str, loaded_path: Path | None = None) -> Path:
    del loaded_path
    golden_path = Path(__file__).resolve().parents[1] / "src" / "playbook" / "data" / "golden_set.json"
    data = json.loads(golden_path.read_text(encoding="utf-8"))
    if mutate == "flip-water":
        data["cases"][0]["primary"]["eligible"] = False
        data["cases"][0]["secondary"]["eligible"] = False
        data["cases"][0]["primary"]["claims"][0]["value"] = "false"
        data["cases"][0]["secondary"]["claims"][0]["value"] = "false"
        data["cases"][0]["expected"]["eligible"] = True
    elif mutate == "both-flags":
        data["cases"][0]["require_review"] = True
    elif mutate == "duplicate":
        data["cases"].append(dict(data["cases"][0]))
    else:
        raise AssertionError(mutate)
    path = tmp_path / "golden.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path
