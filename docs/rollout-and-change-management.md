# Rollout and change management

Ship extraction before you ship auto-accept. The rollback for a bad decision path is a flag, not a redeploy. The people who will be asked "is this safe to turn on" need the same words as the people who built the queue.

## Problem

A model demo in front of one category becomes a date-driven program, and the program skips the only weeks in which you could have learned the real review load. Leaders then meet the system as a surprise. That is how you get either a freeze or a blind turn-on.

Two deliveries set the scale I plan against. SNAP eligibility was about 12,000 items across 5 states, due January 1, 2026, with about $400 million in annual revenue at risk, against a 3 to 6 month supplier-data alternative. ADA accessibility was about 30,000 items of image-only nutrition charts and size guides, with merchant review in the loop, delivered in 2 to 3 months against a 6 to 9 month estimate. Those were reasons to use the pattern. They are not reasons to skip a pilot on the next project. The next project does not inherit their deadline.

I also set the integration pattern and roadmap for the Sam's Club to Walmart catalog merge, moving 200+ downstream systems over four quarters. The lesson I reuse for agents is the same lesson: publish the interface, version it, and move consumers in slices.

## Pattern

**Pilot on a slice you can actually review.** One state, one category, or one downstream consumer. The slice is large enough that the tail shows up, and small enough that a person can clear the queue inside the week. Write the slice down. "A sample of items" is not a slice.

**Three stages, and you do not skip.**

1. Extraction on, auto-accept off. Every case goes to a person. Measure agreement, review handle time, and the kinds of disagreement. Fix prompts and rules here.
2. Auto-accept on for the decision fields and the segment where the golden gate is green and a sampled audit of accepted cases matches the reviewer. The sample has an owner and a size chosen before you look at the results.
3. Expand the segment. Do not expand the segment and change the prompt in the same week. One variable at a time.

**Merchant review is the control, not a temporary embarrassment.** On ADA, a merchant accepted the extraction. Staff that queue like a queue: a named owner, hours that match intake, a way to pause intake, and a definition of done for a case. A shared inbox with no SLA is how the backlog becomes the product.

**Train the leaders who can turn it on.** I trained 40+ PMs and engineering leaders on using AI. For a deployment review, that training has to cover the operating facts: what the gate measures, what a disagreement means, how to turn auto-accept off, what the reviewer sees, and what the system is not allowed to decide. A general prompt-writing workshop does not substitute for that.

**Rollback is a flag.** Turning auto-accept off leaves extraction and the review queue running. You do not need to undeploy the service to stop it making decisions. Practice the flag once during the pilot, including who is allowed to flip it (the on-call lead, without a committee).

**Version the contract the downstream systems see.** The catalog-merge lesson applies: consumers bind to a decision schema and a prompt version, not to "the model." When the schema changes, move consumers in slices. 200+ downstream systems do not change in one release. An agent that writes into 200 systems without a versioned contract will be rolled back by the first consumer that breaks, and you will not know which one.

**Change window.** Prompt and model pins change through the same pull request as the golden set. The eval gate is the merge check. A live provider default that moves underneath you is not a pin. Record the model id you actually called.

## Tradeoffs

- A real pilot delays the headline date. The alternative is discovering the review load in production, which delays it further and in public.
- Merchant review does not scale linearly with headcount if the tool is bad. Invest in the queue UI (both outputs, the source, one decision) before you hire the queue away.
- Training leaders is time they will not volunteer. Put it on the rollout plan with a named instructor and a finished-when: each leader can explain the flag and the gate without a slide.
- Sliced rollout leaves two behaviors in production at once. Document which segment is on which stage. Do not make on-call infer it from a chart.

## Checklist

- [ ] The pilot slice is named (segment, volume, dates) and has a review owner.
- [ ] Stage 1 runs with auto-accept off, and the review load is measured before stage 2.
- [ ] Stage 2 has a pre-committed audit sample of auto-accepted cases.
- [ ] Prompt changes and segment expansion are not in the same week.
- [ ] Auto-accept is a flag, and someone has flipped it off once in the pilot.
- [ ] The people who can approve stage 2 have been trained on the gate, the queue, and the flag.
- [ ] Downstream consumers bind to a versioned decision schema.
- [ ] Intake can be paused without dropping cases already in the queue.

Related: [eval gates](eval-gates.md), [observability](observability-cost-and-rate-limits.md), [readiness checklist](../templates/ai-deployment-readiness-checklist.md).
