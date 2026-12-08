"""Command line for the reference implementation.

``python -m playbook eval`` runs the bundled golden set and returns exit
code 1 when the gate fails. ``python -m playbook demo`` runs three synthetic
labels through two keyword models so the routing is visible without a fixture
file.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from playbook.eval_gate import evaluate, load_golden
from playbook.models import KeywordModel
from playbook.validator import PrimarySecondaryValidator

DEMO_TASK = (
    "Classify eligible and category using only the source. "
    "Demo rule, not SNAP policy: a listed ineligible phrase fails the item."
)

DEMO_CASES = (
    (
        "DEMO-WATER",
        "Product: Still Sparkling Water. Ingredients: carbonated water. Category: beverage. Unsweetened.",
    ),
    (
        "DEMO-JUICE",
        "Product: Orange Drink. Ingredients: water, orange juice concentrate, sugar. "
        "Category: beverage. Sweetened fruit drink.",
    ),
    (
        "DEMO-VIT",
        "Product: Daily Vitamin Gummies. Ingredients: sugar, gelatin, ascorbic acid. "
        "Category: supplement. Not a food.",
    ),
)

# The secondary list omits the sugar phrase, so DEMO-JUICE disagrees.
PRIMARY_MARKERS = (
    "orange juice concentrate, sugar",
    "Category: supplement",
    "Category: formula",
    "Category: snack",
)
SECONDARY_MARKERS = (
    "Category: supplement",
    "Category: formula",
    "Category: snack",
)


def demo_validator() -> PrimarySecondaryValidator:
    return PrimarySecondaryValidator(
        KeywordModel("keyword-primary", PRIMARY_MARKERS),
        KeywordModel("keyword-secondary", SECONDARY_MARKERS),
    )


def run_eval(path: Path | None) -> int:
    loaded = load_golden(path)
    validator = PrimarySecondaryValidator(loaded.primary, loaded.secondary)
    report = evaluate(validator, loaded.cases, loaded.task, loaded.config)
    print(report.render())
    return 0 if report.passed else 1


def run_demo() -> int:
    validator = demo_validator()
    for case_id, source in DEMO_CASES:
        decision = validator.review(case_id, source, DEMO_TASK)
        print(f"{case_id}: {decision.status}")
        print(f"  reason: {decision.reason}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="playbook")
    sub = parser.add_subparsers(dest="command", required=True)
    eval_parser = sub.add_parser("eval", help="run the golden-set eval gate")
    eval_parser.add_argument(
        "--golden",
        type=Path,
        default=None,
        help="path to a golden set JSON file (default: bundled synthetic set)",
    )
    sub.add_parser("demo", help="route three synthetic labels through keyword models")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "eval":
        return run_eval(args.golden)
    if args.command == "demo":
        return run_demo()
    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
