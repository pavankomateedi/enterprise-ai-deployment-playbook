# MCP data-lake access

The model does not hold a warehouse credential. A small MCP server holds it, exposes a few tools, and that tool list is the authorization boundary.

## Problem

Once an agent can "query the lake," the failure mode is a general client with a service account that can see more tables than the task needs. That is how a classification job becomes a data export. Least privilege has to be obvious at the interface a reviewer can read, not buried in a role that nobody opens.

On the ADA accessibility work, the stack was an MCP server and client querying the Sam's Club data lake, OCR plus chain-of-thought extraction, Claude as primary, Gemini as validator, Postgres, and TypeScript and FastAPI services. MCP access to the data lake was reused by other teams. This doc is the generic form. The tool names below are illustrative. They are not internal service names.

## Pattern

**The orchestrator calls tools, not the extractor.** For label and chart extraction I keep the MCP client in the service that already knows the case id. The model returns JSON. It does not get a tool loop that can wander the lake. If a later task truly needs the model to choose among tools, it still chooses only from the server built for that task.

**One server, a handful of tools, split by verb.**

Illustrative read tools, bound to the caller and the case:

- `get_item(case_id)` returns the fields the decision needs, not the row.
- `get_label(case_id)` returns label bytes or the OCR handle.

Illustrative write tool, separate scope:

- `submit_decision(case_id, decision, audit)` checks that the case is in the caller's batch and rejects writes to any other id.

Read and write are different credentials. A job that is still in pilot, with auto-accept off, does not get the write scope. A person submits from the review tool under their own identity.

**No general SQL tool.** If the task can be done with `get_item` and `get_label`, do not add `query(sql)`. A text-to-SQL tool is a different risk review, with a different golden set, and it does not ride along with extraction.

**Identity is the task, not the cluster.** Propagate the service identity or the reviewer's identity into the MCP session. Log tool name, caller, case id, and response size. Do not log raw payloads when they can contain member data, label images of regulated products, or anything you would not put in an application log. The source of truth stays in the lake. The audit record stores a hash. See [security](security-and-compliance.md).

**Postgres is the system of record for decisions, not a second lake.** Store the decision, the reviewer's id when a person decided, the model names, the prompt version, and the source hash. Store blobs in the lake and keep a pointer.

**Contract tests for the server.** Each tool has a schema, an authz test (this caller cannot read that case), and a test that an unknown tool is not registered. Ship the tool list in the pull request description when it changes. Adding a tool is a permission change.

## Tradeoffs

- A narrow server means a new task often needs a new tool, which is slower than handing out a warehouse role. That delay is the control. Budget it in the rollout plan.
- Keeping the model out of the tool loop limits agentic designs that discover their own joins. For extraction against a known case id, discovery is unnecessary. For an analyst assistant, you may choose a wider server and a higher review bar. Do not use the extraction server for both.
- Logging metadata without payloads makes some incident reconstruction slower. You can re-fetch by case id under the same authz. You cannot un-leak a payload log.
- An MCP boundary does not replace network controls. The server still runs in a network segment that can reach the lake, and the extractor tier cannot.

## Checklist

- [ ] The extractor process has no warehouse credential and no general data-lake token.
- [ ] The MCP server's tool list is short enough to read in a review.
- [ ] Read scope and write scope are different.
- [ ] Every tool takes a case id (or equivalent) and enforces it server-side.
- [ ] There is no ad hoc SQL tool on the extraction server.
- [ ] Authz tests cover a caller asking for a case they do not own.
- [ ] Tool logs store caller, tool name, case id, and size, not raw payloads, unless a named exception says otherwise.
- [ ] Adding a tool is reviewed as a permission change.
- [ ] The decision store keeps the audit fields, not a copy of the lake.

Related: [security and compliance](security-and-compliance.md), [rollout](rollout-and-change-management.md).
