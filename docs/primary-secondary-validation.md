# Primary and secondary model validation

A single model will be confidently wrong on a slice of items: odd units, a serving size split across the label, a product that looks like food and is not. On a regulated classification, that slice is the job. Sending every item to a person recreates the multi-month manual project. Trusting one model on every item puts the decision on a prompt.

## Problem

You need a path that auto-accepts the boring majority and puts the uncertain minority in front of a person, without hiding how big that minority is. Averaging two scores, or letting a second call quietly rewrite the first, destroys the number you would manage the queue with.

On the SNAP eligibility work, Claude extracted from product label images and Gemini validated. The same pairing, Claude as primary and Gemini as validator, was used for the ADA accessibility extraction. I keep that split across providers on purpose. Two calls to one model share blind spots.

## Pattern

1. Define a short list of decision fields. In the reference implementation those fields are `eligible` and `category`. Everything else may be extracted. It does not vote.
2. The primary model returns JSON only: the fields, plus a claim per decision field. Each claim carries a verbatim quote from the source.
3. The secondary model receives the same source and the same task. It does not receive the primary output. The reference prompt says so, and `tests/test_validator.py` locks it.
4. Accept only when both outputs parse, the decision fields match (category compared case-insensitively), every decision field has a claim whose value matches that output, and every such quote is grounded.
5. Otherwise route to a person. Keep both outputs. Do not pick a winner in code.
6. Call the secondary model even when the primary call fails. The reviewer should see the outage, not an empty case. A bug in either client is caught at this boundary so one bad response cannot kill the batch.

Schema failures fail closed: non-JSON, a string where a boolean is required, a missing key, an empty category. Markdown fences are stripped once, because hosted models still wrap JSON. That is the only repair.

A disagreement on a non-decision claim (the bundled golden set has `serving_size` on `SYN-OATS`) does not block. Add a field to the decision list when a defect shows that it moves the outcome. Do not start with every key the model feels like emitting.

The person is the system of record for any case that was not accepted. Their decision is what you store. The model outputs stay on the audit record so the queue can be sampled later.

## Tradeoffs

- You pay for two calls, and you staff a queue. That cost is the control. A cheaper single call that increases wrong accepts is not cheaper once the decision has a compliance or revenue consequence.
- Independent reads miss some errors a critique prompt would catch, and they catch errors a critique prompt will talk itself out of. For eligibility, money, or anything a regulator will read, I want the independent read. For low-stakes copy, one model plus a sample audit can be the right scope. Say which one you are in, in the risk review.
- Agreement is not correctness. Two models can share a wrong answer. The eval gate exists for that case. An agreement-rate dashboard is not a release signal.
- A third call that "reconciles" disagreements hides the review rate. I do not do it on regulated fields.
- Fail-closed routing increases the queue when a provider blips. That is preferable to auto-accepting partial JSON. Staff the queue for the spike, or pause intake. Do not loosen the parser during an incident.

## Checklist

- [ ] Decision fields are listed, short, and written down outside the prompt.
- [ ] The secondary request does not include the primary completion.
- [ ] Primary and secondary are different model families when the decision is hard to reverse.
- [ ] Invalid JSON, missing claims, inconsistent claims, and ungrounded quotes route to review.
- [ ] Both raw outputs are visible to the reviewer.
- [ ] Model names and the prompt version are on the audit record (`eligibility-v1` in this repo).
- [ ] Auto-accept is a flag. Turning it off keeps extraction running into the queue.
- [ ] A test proves that a non-decision field cannot flip the status.

Related: [guardrails and grounding](guardrails-and-grounding.md), [eval gates](eval-gates.md), `src/playbook/validator.py`.
