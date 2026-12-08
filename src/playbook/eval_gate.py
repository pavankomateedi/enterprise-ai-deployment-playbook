"""Golden-set gate used as a promotion check.

Each row has a contract: it must auto-accept with the labeled value, or it
must go to human review. A violation is a broken contract. The default
allowance is zero violations. An empty set does not pass.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from playbook.models import ScriptedModel
from playbook.validator import PrimarySecondaryValidator

_BUNDLED = Path(__file__).resolve().parent / "data" / "golden_set.json"


@dataclass(frozen=True)
class GoldenCase:
    case_id: str
    source_text: str
    expected_eligible: bool
    expected_category: str
    expect_accept: bool
    require_review: bool


@dataclass(frozen=True)
class GateConfig:
    max_violations: int = 0


@dataclass(frozen=True)
class LoadedGolden:
    note: str
    task: str
    cases: tuple[GoldenCase, ...]
    primary: ScriptedModel
    secondary: ScriptedModel
    config: GateConfig


@dataclass(frozen=True)
class GateReport:
    total: int
    accepted: int
    human_review: int
    violations: tuple[str, ...]
    max_violations: int
    passed: bool

    def render(self) -> str:
        lines = [
            f"Eval gate: {'PASS' if self.passed else 'FAIL'}",
            f"Cases: {self.total}",
            f"Accepted: {self.accepted}",
            f"Human review: {self.human_review}",
            f"Violations: {len(self.violations)} (max {self.max_violations})",
        ]
        if self.violations:
            lines.append("Failed cases: " + ", ".join(self.violations))
        return "\n".join(lines)


def bundled_golden_path() -> Path:
    return _BUNDLED


def _flag(row: dict[str, object], name: str, case_id: str) -> bool:
    if name not in row:
        return False
    value = row[name]
    if not isinstance(value, bool):
        raise ValueError(f"{case_id} {name} must be a boolean")
    return value


def load_golden(path: Path | None = None) -> LoadedGolden:
    target = _BUNDLED if path is None else path
    data = json.loads(target.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("golden set must be a JSON object")
    task = data.get("task")
    if not isinstance(task, str) or not task.strip():
        raise ValueError("golden set task must be a non-empty string")
    max_violations = data.get("max_violations", 0)
    if not isinstance(max_violations, int) or max_violations < 0:
        raise ValueError("max_violations must be a non-negative integer")
    rows = data.get("cases")
    if not isinstance(rows, list) or not rows:
        raise ValueError("golden set cases must be a non-empty list")

    cases: list[GoldenCase] = []
    primary_map: dict[str, object] = {}
    secondary_map: dict[str, object] = {}
    seen: set[str] = set()
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("each golden case must be an object")
        case_id = row.get("case_id")
        source_text = row.get("source_text")
        expected = row.get("expected")
        if not isinstance(case_id, str) or not case_id.strip():
            raise ValueError("case_id must be a non-empty string")
        if case_id in seen:
            raise ValueError(f"duplicate case_id {case_id}")
        seen.add(case_id)
        if not isinstance(source_text, str) or not source_text.strip():
            raise ValueError(f"{case_id} source_text must be a non-empty string")
        if not isinstance(expected, dict):
            raise ValueError(f"{case_id} expected must be an object")
        eligible = expected.get("eligible")
        category = expected.get("category")
        if not isinstance(eligible, bool) or not isinstance(category, str) or not category.strip():
            raise ValueError(f"{case_id} expected.eligible and expected.category are required")
        expect_accept = _flag(row, "expect_accept", case_id)
        require_review = _flag(row, "require_review", case_id)
        if expect_accept == require_review:
            raise ValueError(f"{case_id} must set exactly one of expect_accept and require_review")
        if "primary" not in row or "secondary" not in row:
            raise ValueError(f"{case_id} needs primary and secondary completions")
        cases.append(
            GoldenCase(
                case_id=case_id,
                source_text=source_text,
                expected_eligible=eligible,
                expected_category=category.strip(),
                expect_accept=expect_accept,
                require_review=require_review,
            )
        )
        primary_map[case_id] = row["primary"]
        secondary_map[case_id] = row["secondary"]

    note = data.get("note", "")
    if not isinstance(note, str):
        raise ValueError("note must be a string")
    return LoadedGolden(
        note=note,
        task=task,
        cases=tuple(cases),
        primary=ScriptedModel("primary-scripted", primary_map),
        secondary=ScriptedModel("secondary-scripted", secondary_map),
        config=GateConfig(max_violations=max_violations),
    )


def evaluate(
    validator: PrimarySecondaryValidator,
    cases: tuple[GoldenCase, ...] | list[GoldenCase],
    task: str,
    config: GateConfig | None = None,
) -> GateReport:
    gate = config or GateConfig()
    if gate.max_violations < 0:
        raise ValueError("max_violations must be a non-negative integer")
    violations: list[str] = []
    accepted = 0
    human_review = 0
    for case in cases:
        decision = validator.review(case.case_id, case.source_text, task)
        if decision.status == "accepted":
            accepted += 1
        else:
            human_review += 1
        if case.require_review:
            if decision.status != "human_review":
                violations.append(case.case_id)
            continue
        if decision.status != "accepted" or decision.primary is None:
            violations.append(case.case_id)
            continue
        category_ok = decision.primary.category.strip().casefold() == case.expected_category.casefold()
        eligible_ok = decision.primary.eligible is case.expected_eligible
        if not category_ok or not eligible_ok:
            violations.append(case.case_id)
    total = len(tuple(cases))
    passed = total > 0 and len(violations) <= gate.max_violations
    return GateReport(
        total=total,
        accepted=accepted,
        human_review=human_review,
        violations=tuple(violations),
        max_violations=gate.max_violations,
        passed=passed,
    )
