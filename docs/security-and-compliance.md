# Security and compliance

The deployment is allowed to touch sensitive data only if a reviewer can answer three questions from the record: what source was used, which models read it, and who is accountable for the decision. PII handling, secrets, and the audit trail are how you make those answers true.

## Problem

An extraction job feels like it "only reads labels" until the join key is a member, a clinician, or a customer, and the prompt log is a new copy of the data with weaker access control than the lake. I have moved Membership off a 35-year-old mainframe, about 28 million members and about 120 consuming apps, onto Azure, including member PII. That program was not an LLM project. It is the scale I assume when an agent path can see member data: minimum fields, no secrets in the repo, and a trail a reviewer can follow without being handed the warehouse.

Clinical Co-Pilot, the public clinical project, is the same posture on a different data class: FHIR R4 with clinician OAuth, plus claim verification against the source. The public red-team project is [Adversarial-AI-Security-Platform](https://github.com/pavankomateedi/Adversarial-AI-Security-Platform). This doc is the control list for a deployment that can see sensitive data.

## Pattern

**Minimum fields in the prompt.** A label classification does not need a member id, a purchase history, or a free-text note from another system. The MCP tool returns the label and the item fields the rule needs. If a field is not an input to the decision or the audit, it does not enter the model tier. See [MCP data-lake access](mcp-data-lake.md).

**The source stays in the lake.** The audit record stores `source_sha256`, not a second copy of the document. `Decision.audit_record` in `src/playbook/validator.py` is the shape: case id, status, reason, disagreements, claim issues, both model names, both structured outputs, prompt version, and the hash. Structured outputs still echo quotes from the source, so the audit store is sensitive. Access it like the review queue, not like an application log. Do not ship it to a third-party error tracker.

**Quotes are data.** Evidence strings can contain whatever was on the label. Treat log aggregation of the audit store as in-scope for the same reviews as the lake. Redact before anything leaves the boundary.

**Secrets.** API keys and lake credentials live in a secret store, injected at runtime. They are not in the repo, not in the prompt, not in CI logs, and not in the golden set. This repository's CI uses no secrets. The mock models exist so the gate does not need a key. A pull request that adds a live provider also adds the secret-store path and a test that the key is absent from the audit record and from exception text.

**People.** The review UI uses named accounts. A shared login makes the audit trail fiction, because you can no longer say who accepted the case. The human decision records the person, the time, and the value they committed. That value, not the model output, is authoritative when status was `human_review`.

**Retention.** Set retention for model completions, debug traces, and review records with the compliance owner before stage 2. I will not invent a number of days here. Debug chain-of-thought, if you keep it, expires sooner than the decision record. The decision record lasts as long as the business must defend the decision.

**Change control.** Prompt version and model id are part of the audit record (`eligibility-v1` is the reference pin). A model alias that floats ("latest") is not a pin you can defend later. Promotion goes through the eval gate.

**Threats to design for, not to demo once.**

- A document that tries to override the task. The prompt forbids it, the parser accepts only the contract, and the model has no tools. Add a golden row that attempts the override.
- A tool call for a case id outside the batch. Rejected server-side. Covered in the MCP doc.
- A completion that contains a secret because someone interpolated one into the prompt. The secret-absence test above is the regression.
- A log pipeline that copies the audit store to a less-controlled system. Block that path explicitly.

**PII in eval sets.** Golden rows are synthetic or redacted. Do not paste a production label, a member excerpt, or a clinical note into the repo to "make the test realistic." Build a synthetic case that preserves the trap. The bundled file states that it is not catalog data and not SNAP policy.

## Tradeoffs

- Storing structured outputs makes the audit store a sensitive system. Storing only hashes makes review and incident response blind. I store the structured outputs and restrict the store. I do not store the full source twice.
- Named reviewer accounts slow down a shared-inbox habit. That friction is the point.
- Refusing to put live data in the golden set makes tests less colorful. It also keeps the repo publishable and the CI logs boring. Boring is the goal.
- A floating model alias is operationally convenient and indefensible after an incident. Pin it.

## Checklist

- [ ] The prompt input list is the minimum fields, reviewed against the decision rule.
- [ ] The audit record has case id, status, model names, prompt version, structured outputs, and source hash.
- [ ] The full source is not copied into the audit record or into CI logs.
- [ ] The audit store's access matches the review queue, and it is not exported to a third-party logger.
- [ ] Secrets are in a secret store. CI for this repo has none. A live provider cannot leak the key into exceptions or audit JSON.
- [ ] Reviewers have named accounts, and the human decision records who committed it.
- [ ] Retention for decisions, completions, and debug traces is set with the compliance owner.
- [ ] Model ids are pinned. "Latest" is not a pin.
- [ ] Golden data is synthetic or redacted, with a test that a known sentinel from the source is absent from the audit JSON when it was not used as a quote.
- [ ] Override-in-the-document and cross-case tool access are tested, not described.

Related: [guardrails and grounding](guardrails-and-grounding.md), [MCP data-lake access](mcp-data-lake.md), [model risk review](../templates/model-risk-review.md).
