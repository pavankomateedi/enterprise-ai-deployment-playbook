# Enterprise AI Deployment Playbook

Pavan Kumar Komateedi, Technical Program Manager, AI/ML, Sam's Club (Walmart), October 2023 to May 2026.

[![CI](https://github.com/pavankomateedi/enterprise-ai-deployment-playbook/actions/workflows/ci.yml/badge.svg)](https://github.com/pavankomateedi/enterprise-ai-deployment-playbook/actions/workflows/ci.yml)

Taking an agent from a demo to production is a routing problem. A primary model extracts a structured decision, a second model reads the same source and extracts it again, and any disagreement, broken output, or ungrounded claim goes to a person. A prompt or model change is allowed to ship only after an eval gate over a versioned golden set, scored by whether each row met its contract (auto-accept the labeled value, or go to review), not by how convincing a demo looked. Tools that touch the data lake sit behind an MCP server scoped to the task, and every decision keeps an audit record with the model names, the prompt version, and a hash of the source. This repository is that operating pattern: the notes, two templates a review board can reuse, and a Python reference implementation that runs the validator and the gate on synthetic data with no API keys.

Written for hiring managers and engineering leaders who want the deployment argument in the open: what is allowed to auto-accept, what blocks a release, and how the system is turned down without a redeploy. The patterns are generic. The sample data is synthetic. This repo does not publish a measured accuracy number, a customer list, or an internal system name.

## Run the reference implementation

```bash
python -m pip install -e ".[dev]"
python -m playbook eval
python -m playbook demo
pytest
```

`eval` exits 0 when the bundled golden set passes and 1 when it does not. `demo` routes three synthetic labels through two keyword models that share an interface with a hosted client. No API key, no network.

Current bundled result: 11 synthetic cases, 7 auto-accepted, 4 routed to review, 0 violations (max 0).

## Reference architecture

The orchestrator pulls the source through scoped MCP read tools, then asks two models to read that source independently. Auto-accept happens only after the schema, the decision fields, and the evidence quotes all check out. The eval gate sits in CI and blocks promotion. This package implements the check and the gate. The MCP server, the review queue, and storage are operating patterns, described in the docs.

```mermaid
flowchart TD
  request[Request or batch]
  mcp[MCP read tools scoped to the task]
  lake[Data lake]
  source[Source document]
  primary[Primary model extracts JSON]
  secondary[Secondary model extracts JSON independently]
  check{Schema valid, fields agree, claims grounded}
  store[Accepted decision]
  review[Human review queue]
  audit[Audit record with models, prompt version, source hash]
  gate[CI eval gate on the golden set]

  request --> mcp
  mcp --> lake
  lake --> source
  source --> primary
  source --> secondary
  primary --> check
  secondary --> check
  check -->|yes| store
  check -->|no| review
  store --> audit
  review --> audit
  gate -.->|blocks promotion| primary
  gate -.->|blocks promotion| secondary
```

## Table of contents

| Doc | What it decides |
| --- | --- |
| [Primary and secondary validation](docs/primary-secondary-validation.md) | When two models are enough to auto-accept, and when a person gets the case |
| [Eval gates in CI](docs/eval-gates.md) | The golden set, the row contract, and the regression threshold |
| [Guardrails and grounding](docs/guardrails-and-grounding.md) | Claim-to-source checks, and what is not allowed to live only inside a prompt |
| [MCP data-lake access](docs/mcp-data-lake.md) | Least privilege at the tool boundary |
| [Rollout and change management](docs/rollout-and-change-management.md) | Pilots, merchant review, training, and rollback |
| [Observability, cost, and rate limits](docs/observability-cost-and-rate-limits.md) | What to count, what to alert on, and how throttling degrades |
| [Security and compliance](docs/security-and-compliance.md) | PII, secrets, and the audit record |
| [Deployment readiness checklist](templates/ai-deployment-readiness-checklist.md) | The list a launch review walks |
| [Model risk review](templates/model-risk-review.md) | The one-page review a director can sign |

Code map:

| Path | Role |
| --- | --- |
| `src/playbook/models.py` | `LanguageModel`, `ScriptedModel`, `KeywordModel` |
| `src/playbook/validator.py` | Primary/secondary review, fail closed |
| `src/playbook/grounding.py` | Verbatim quote check |
| `src/playbook/eval_gate.py` | Golden-set gate |
| `src/playbook/data/golden_set.json` | Synthetic labels and pinned completions |
| `tests/` | Routing, grounding, gate, CLI |
| `.github/workflows/ci.yml` | Install, eval, demo, pytest |

## Where these patterns came from

I led this work as Technical Program Manager, AI/ML at Sam's Club (Walmart) from October 2023 to May 2026. Before that I was Principal Cloud Program Manager (October 2018 to September 2022) and Senior Product Manager, Technology (August 2016 to September 2018) at Walmart, and earlier at BP and Accenture. I was an AI Engineering Fellow at Gauntlet AI from June to August 2026. Two Sam's Club efforts are the source of the patterns in this repo.

**SNAP eligibility.** A federal rule let states set their own SNAP eligibility. About 12,000 items across 5 states had to be classified by January 1, 2026, with about $400 million in annual revenue at risk. The alternative on the table was a 3 to 6 month supplier data collection. Instead, models read product label images. Claude extracted, Gemini validated, chain-of-thought prompting handled units and serving sizes, and an AI rules engine applied state rules. Prompt tuning raised accuracy. No figure is stated in this playbook.

**ADA accessibility.** A government audit flagged image-only nutrition charts and size guides that screen readers could not access. AI extraction plus a merchant review workflow (a person in the loop) covered about 30,000 items, delivered in 2 to 3 months against a 6 to 9 month estimate. The stack was an MCP server and client querying the Sam's Club data lake, OCR plus chain-of-thought prompting, Claude as the primary model and Gemini as the validator, Postgres for storage, and TypeScript and FastAPI services.

Primary/secondary validation, and MCP access to the data lake, were reused by other teams after these projects. I also set the integration pattern and roadmap for the Sam's Club to Walmart catalog merge, moving 200+ downstream systems over four quarters, and trained 40+ PMs and engineering leaders on using AI. Separate from the agent work, I engineered high-scale APIs used by hundreds of internal apps and thousands of concurrent users, and resolved schema and data mismatches and rate limiting and throttling. I also moved Membership off a 35-year-old mainframe (about 28 million members, about 120 consuming apps) to Azure, handling PII. The observability and security notes are the controls I use when an agent path can meet that kind of traffic or that kind of member data. Those programs were not LLM projects.

The same patterns show up in public projects from the Gauntlet fellowship:

- [Clinical Co-Pilot](https://github.com/pavankomateedi/AgentForge): claim verification against source, FHIR R4 with clinician OAuth, 443 CI tests, and a 50-case eval gate.
- [AgentForge red-team platform](https://github.com/pavankomateedi/Adversarial-AI-Security-Platform).
- [Yuno software factory](https://github.com/pavankomateedi/yuno-orchestration).
- [Boostlingo voice interpreter](https://github.com/pavankomateedi/ai-interpreter-workbench).

## What the code is

`ScriptedModel` replays pinned completions. The golden-set gate tests routing, grounding, and the promotion rule. It does not score a live vendor model. That split is deliberate: CI must not depend on a key or on a non-deterministic completion. A hosted client implements `LanguageModel.complete` and is passed to `PrimarySecondaryValidator`. `KeywordModel` is a second stand-in with a phrase list, used by `python -m playbook demo`, so the disagreement path is visible without opening the fixture file.

The sample labels are invented grocery text. They are not Sam's Club catalog data and they are not a statement of SNAP policy.

## License

[MIT](LICENSE). Copyright 2026 Pavan Kumar Komateedi.
