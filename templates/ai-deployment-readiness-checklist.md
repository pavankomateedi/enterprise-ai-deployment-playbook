# AI deployment readiness checklist

Use this in a launch review before auto-accept is turned on for a segment. The deployment owner fills the Owner and Evidence columns. A blank Evidence cell means the item is not done. "We will do it next sprint" is not evidence.

Segment: ____________  Prompt version: ____________  Model ids: ____________  Date: ____________

## Decision rights

| Done | Check | Owner | Evidence |
| --- | --- | --- | --- |
| [ ] | The decision the system may auto-accept is written in one sentence. | | |
| [ ] | Decisions that must stay with a person are listed. | | |
| [ ] | Decision fields are a short list. Other extracted fields do not vote. | | |
| [ ] | A business owner, not the model team alone, accepts residual risk. | | |

## Data access

| Done | Check | Owner | Evidence |
| --- | --- | --- | --- |
| [ ] | The model tier has no warehouse credential. | | |
| [ ] | MCP (or the equivalent) tools are listed, and read and write scopes differ. | | |
| [ ] | Each tool is bound to a case id and tested against a cross-case read. | | |
| [ ] | The prompt receives only fields the decision uses. | | |
| [ ] | There is no general SQL tool on the extraction path. | | |

## Validation and grounding

| Done | Check | Owner | Evidence |
| --- | --- | --- | --- |
| [ ] | A second model reads the source without seeing the primary output. | | |
| [ ] | Disagreement, bad JSON, missing claims, and ungrounded quotes route to a person. | | |
| [ ] | Evidence is a verbatim quote, with a minimum length, tested. | | |
| [ ] | Deterministic policy lives in a rules engine with tests. | | |
| [ ] | The extractor cannot call tools. | | |

## Eval gate

| Done | Check | Owner | Evidence |
| --- | --- | --- | --- |
| [ ] | The golden set is in version control and has an owner. | | |
| [ ] | Every row must either auto-accept with the labeled value or go to review. | | |
| [ ] | The violation budget is written down before the run. | | |
| [ ] | CI fails the pull request when the gate fails. | | |
| [ ] | Rows are synthetic or redacted. | | |
| [ ] | The latest production miss has a regression row, or a ticket that blocks stage 2. | | |

## Human review

| Done | Check | Owner | Evidence |
| --- | --- | --- | --- |
| [ ] | The pilot segment and volume are named. | | |
| [ ] | Stage 1 has run with auto-accept off, and handle time is measured. | | |
| [ ] | The queue shows both outputs and the source. | | |
| [ ] | Reviewers have named accounts. | | |
| [ ] | Intake can be paused. The queue does not drop cases. | | |
| [ ] | A pre-committed audit sample covers auto-accepted cases before the segment expands. | | |

## Operations

| Done | Check | Owner | Evidence |
| --- | --- | --- | --- |
| [ ] | Agreement, review rate, review age, errors, and cost per accepted item are on a dashboard, per prompt version. | | |
| [ ] | 429s retry with jitter and a cap, then degrade to the queue. | | |
| [ ] | Schema mismatches are parked, not retried in a loop. | | |
| [ ] | One case id traces tool call, both models, decision, and reviewer. | | |
| [ ] | Auto-accept is a flag, and it has been turned off once in the pilot. | | |
| [ ] | Concurrency sits under both providers' quotas. | | |

## Security

| Done | Check | Owner | Evidence |
| --- | --- | --- | --- |
| [ ] | Secrets are in a secret store and are absent from logs, prompts, and the repo. | | |
| [ ] | The audit record stores model names, prompt version, structured outputs, and a source hash. | | |
| [ ] | The audit store is access-controlled. It is not shipped to a third-party logger. | | |
| [ ] | Retention for decisions, completions, and debug traces is agreed with compliance. | | |
| [ ] | Model ids are pinned. | | |

## People and rollback

| Done | Check | Owner | Evidence |
| --- | --- | --- | --- |
| [ ] | The leaders who can approve the next stage can explain the gate and the flag. | | |
| [ ] | Downstream systems bind to a versioned decision schema. | | |
| [ ] | Prompt changes and segment expansion are not scheduled in the same week. | | |
| [ ] | The rollback path is "flag off, queue still runs," and the person who can flip the flag is named. | | |

Stage recommendation (owner): stay in review / turn auto-accept on for this segment / stop.

Notes:
