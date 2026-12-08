# Model risk review

One review per decision, not per model. Fill this before the first segment is allowed to auto-accept, and again when the decision fields, the data, or the model family change. Delete the guidance in italics as you fill it. Keep the headings.

**Decision name:**
**Business owner:**
**Technical owner:**
**Date:**
**Prompt version and model ids:**

## 1. What this system is allowed to decide

*One sentence. Name the decision fields. State what a wrong auto-accept costs in business terms (revenue, compliance, member trust) without inventing a precision you have not measured.*

Allowed to auto-accept:

Must remain with a person:

Out of scope:

## 2. Data

*Sources, fields sent to the model, fields explicitly excluded, and where the source document remains stored.*

| Source | Fields sent to the model | Fields excluded | System of record |
| --- | --- | --- | --- |
| | | | |

Is any field member PII, payment data, health data, or similarly regulated? Yes / No.

If yes, name the control owner:

Golden-set data is synthetic or redacted? Yes / No. Where it lives:

## 3. Models and prompts

| Role | Provider and pinned model id | Prompt version | Sees the other model's output? |
| --- | --- | --- | --- |
| Primary | | | No |
| Secondary | | | No |

*If the secondary sees the primary output, this review stops until that changes or the business owner accepts the weaker check in writing below.*

Why these two, and not two calls to the same model:

What is implemented in a rules engine instead of the prompt:

## 4. Validation

Disagreement routes to a person? Yes / No.

Broken JSON, missing claims, and ungrounded quotes route to a person? Yes / No.

Evidence rule (quote length, verbatim match):

Can the extractor call tools? Yes / No. If yes, attach the tool list and the authz tests.

## 5. Eval gate

Golden set path and owner:

Row contract (what must auto-accept, what must go to review):

Violation budget, set before the run:

CI job that fails the merge:

Last production defect added to the set:

Known gaps in the set:

## 6. Human oversight

Pilot segment and volume:

Stage right now (extraction only / auto-accept on a named segment):

Who staffs the queue, and what the handle-time measurement was in stage 1:

What the reviewer sees (both outputs, source, rules result):

Who can turn auto-accept off, and how fast:

## 7. Failure modes

*Name the realistic ones. For each, say detect, contain, and the residual.*

| Failure | How we detect it | How we contain it | Residual risk |
| --- | --- | --- | --- |
| Both models agree and are wrong | Audit sample and golden rows | | |
| Provider timeout or throttle | Error rate, 429 rate | Degrade to the queue, pause intake | |
| Schema or lake mismatch | Poison-message count | Park, do not hot-retry | |
| Prompt injection in the source | Golden override row | No tools on the extractor, parser allow-list | |
| Secret or extra PII in the prompt | Secret-absence test, field list | | |
| Queue backlog | Review age | Pause intake | |

## 8. Security and audit

Audit record fields:

Where the audit store lives, and who can read it:

Retention (decisions / completions / debug traces):

Secrets location:

Third-party systems that receive prompts or completions:

## 9. Rollout and rollback

Consumers of the decision, and the schema version they bind to:

What will not change in the same week as this launch:

Rollback steps (the expected answer is: turn the auto-accept flag off, leave extraction and the queue running):

Leaders trained, and the date:

## 10. Decision

*Pick one.*

- [ ] Approve auto-accept for the named segment.
- [ ] Approve extraction only. Auto-accept stays off.
- [ ] Reject. Do not run this against production data.

Conditions:

Business owner:

Technical owner:

Date of next review (a model pin change, a new decision field, or a wrong auto-accept forces it earlier):
