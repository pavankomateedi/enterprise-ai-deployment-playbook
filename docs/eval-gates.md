# Eval gates in CI

A golden set is a release artifact. It lives in the repo next to the prompt, it has an owner, and CI fails when the contract breaks. If the set is a spreadsheet someone updates after the demo, you do not have a gate.

## Problem

Accuracy on a convenience sample moves around, and it mixes two different events: a case the system refused to decide, and a case it decided wrong. For an eligibility-style decision those are not the same event. A review is a staffed cost. A wrong auto-accept is the defect.

Prompt tuning on the SNAP label work raised accuracy. No figure is stated in this playbook. The practice that does belong here is the gate itself. Clinical Co-Pilot, the public clinical project, has 443 CI tests and a 50-case eval gate. Copy the fact that the gate is in CI. Do not copy 50 as a universal size. Size the set to the decisions you refuse to get wrong.

## Pattern

Each golden row has exactly one contract:

- `expect_accept`: the validator must auto-accept, and the accepted value must match the label.
- `require_review`: the validator must route to a person, even when one model's answer happens to match the label. This catches the shortcut where someone "just ships the primary."

Anything else is a violation. The bundled set allows zero violations (`max_violations` in `src/playbook/data/golden_set.json`). An empty set does not pass. The threshold is written down before the run. Changing it to make today's diff green is a process failure, not a tuning.

```bash
python -m playbook eval
```

CI runs that command and fails the job on a non-zero exit. See `.github/workflows/ci.yml`.

The bundled completions are scripted. The gate is testing the router and the promotion rule, not a vendor. When you point the same validator at a live client, pin the model id and the prompt version in the run record, and keep the golden labels. Do not pin live completions into the set except as a temporary quarantine while you redact a production miss into a synthetic row.

When production finds a bad auto-accept, add a redacted case of that shape to the set before the incident is closed. Prefer a synthetic label that preserves the trap (a unit, a negation, a quote that is not in the source) over a pasted internal record.

Build the set from both sides:

- Rows that must auto-accept, so a parser change that sends everything to review fails CI.
- Rows that must not auto-accept: disagreements, ungrounded quotes, and broken JSON. `SYN-JUICE`, `SYN-BAR`, `SYN-FORMULA`, and `SYN-CHIPS` are the bundled examples.

Do not score the gate as "percent accepted." The bundled run accepts 7 of 11 because the set is biased toward traps, including a label that tells the model to ignore the task (`SYN-INJECT`). A high review rate on the golden set can be healthy. A high review rate in production for a week is a capacity problem, tracked in [observability](observability-cost-and-rate-limits.md), not a reason to edit the threshold.

## Tradeoffs

- A strict row contract blocks useful prompt changes that get more conservative and push an `expect_accept` row into review. That is what you want in the diff. Update the row in the same change if the new behavior is actually correct, and say why in the pull request.
- Zero tolerance on a small set will overfit if you only add happy paths. The set has to contain the traps you already know about.
- Live-model gates are noisy. I keep the deterministic gate as the merge blocker, and I run a live sample on a cadence against a pinned model version. Flaky CI teaches people to rerun until green.
- The golden set will lag production. The incident rule (add the trap before close) is the patch for that. A quarterly "is this set still the real tail" review is the other patch. Assign a name.

## Checklist

- [ ] The golden set is in version control, with an owner.
- [ ] Every row is either `expect_accept` or `require_review`, never both, never neither.
- [ ] `max_violations` is set before the run. The reference default is 0.
- [ ] CI runs the gate on every pull request and on main.
- [ ] A wrong auto-accept has a regression row, or a tracked reason it does not yet.
- [ ] Labels are redacted or synthetic. This repo's file says it is not catalog data and not SNAP policy.
- [ ] Model id and prompt version are recorded with each live run.
- [ ] Nobody widens `max_violations` in the same change that fails the gate, unless the review explicitly accepts a new risk.

Related: [primary and secondary validation](primary-secondary-validation.md), `src/playbook/eval_gate.py`.
