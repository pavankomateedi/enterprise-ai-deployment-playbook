# Observability, cost, and rate limits

If you cannot see agreement, review rate, and cost per accepted item, you are running a demo with a scheduler. Count those. Alert on the ones that mean "stop auto-accept," not on every wiggle in a dashboard.

## Problem

Agent jobs fail in the same unglamorous ways large APIs fail. I have engineered APIs used by hundreds of internal apps and thousands of concurrent users, and I have had to resolve schema and data mismatches and rate limiting and throttling on them. A model pipeline adds a token bill and a review queue, and it still has those two failure modes. A mismatched JSON shape is a poison message. A 429 storm is a capacity miss. Neither is fixed by retrying immediately in a tight loop.

## Pattern

**Per prompt version, per segment, count:**

- Calls, errors, and latency, separately for the primary and the secondary.
- Agreement rate on decision fields, among cases where both outputs parsed.
- Human review rate, and review age (how long a case has waited).
- Wrong auto-accepts found by the golden gate and by the production audit sample. These are the defects.
- Tokens and estimated cost, reported per accepted item and per case (including cases that went to review).
- Rate-limit responses, retry counts, and queue depth.

**Alert on a small set.**

- The eval gate failing. That is a page if it is on the promotion path, and a broken main if someone merged around it.
- Review age above the staffed SLA. The queue is the product.
- A jump in review rate or in cost per accepted item after a pin change. Compare to the previous prompt version, not to a vanity target.
- Rate-limit ratio above the level you sized for.
- A schema-mismatch rate above zero for more than a short window. Park those payloads.

Do not page on agreement rate alone. Agreement can rise while both models drift wrong together. The audit sample is what catches that. Do not page on token count alone if cost per accepted item is stable.

**Schema mismatches are poison.** If a completion or a lake payload does not match the contract, persist it aside with the case id and stop retrying that payload. A retry policy is for timeouts and 429s, not for a shape you will never parse. The validator already fail-closes bad model JSON into review. Upstream lake mismatches should do the same: review or park, not a hot loop.

**Rate limits are a capacity plan.**

- Bound concurrency below the vendor's limit. Leave headroom for retries.
- Retry timeouts and 429s with jitter and a cap on attempts.
- When the cap is hit, keep accepting work into a durable queue and turn auto-accept off (or stop starting new auto-accept batches). Items wait for a person, or for capacity. They are not dropped, and they are not retried forever.
- Two models means two quotas. Size for the worse one. A primary that succeeds and a secondary that is throttled must fail closed into review, which is what the validator does when the secondary call errors. Watch that path. A secondary outage otherwise looks like "the queue got busy" with no cause.

**Cost is two calls plus the queue.** Budget both before stage 2 of rollout. Report cost per accepted item so a change that accepts less (and reviews more) does not look like a token win while labor goes up. A single-model shortcut needs a new risk review, not a quiet config change. See [rollout](rollout-and-change-management.md).

**Trace one case end to end.** Case id joins the MCP tool call, both model calls, the validator decision, the audit hash, and the human decision if there was one. If you cannot pull that for a single id, you cannot run the incident.

## Tradeoffs

- Counting more than this list produces a dashboard nobody uses. Start with the list. Add a metric when an incident lacked it.
- Estimated cost is not the invoice. Reconcile weekly against the provider bill so the per-item number does not drift into fiction.
- Failing closed under throttling grows the human queue at the worst time. That is still the right default. The mitigation is concurrency headroom and a pause on intake, decided in advance, not a new parser written during the incident.
- Durable queues cost engineering time. An in-memory retry loop will lose the batch the first time the worker restarts. For a date-driven classification job, durable wins.

## Checklist

- [ ] Primary and secondary latency, errors, and token counts are separate series.
- [ ] Agreement rate, review rate, and review age are visible per segment and per prompt version.
- [ ] Wrong auto-accepts from the gate and from the audit sample are counted as defects.
- [ ] Cost per accepted item includes the two model calls and is reconciled to the invoice.
- [ ] 429s retry with jitter and a cap, then degrade to the queue. They do not drop work.
- [ ] Schema mismatches are parked, not retried in a loop.
- [ ] One case id retrieves tool call, both completions, decision, and reviewer outcome.
- [ ] Alerts exist for gate failure, review age, rate-limit ratio, and a sustained schema-mismatch rate.
- [ ] Concurrency is set under the vendor limit, with the secondary quota included.

Related: [eval gates](eval-gates.md), [security and compliance](security-and-compliance.md).
