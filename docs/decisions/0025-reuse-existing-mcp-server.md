# 0025: Reuse an existing MCP server; govern with a restricted database and a skill

- **Status:** Accepted
- **Date:** 2026-12-14
- **Plan section:** [7.5 Agent access](../plan.md#75-agent-access)

## Context

The role says the job includes maintaining "AI-agent skills for self-service analytics" and investigating wrong agent answers. We first planned a custom MCP server with three tools. Existing servers already do this: MotherDuck's open-source DuckDB MCP server opens a local DuckDB file read-only, and Google offers MCP tools for BigQuery (MCP Toolbox for Databases and BigQuery's own MCP tools). Writing our own adds code to build, test and defend.

## Options considered

| Option | For | Against |
|---|---|---|
| Custom MCP server with typed tools | Exactly the tools we want | Code to write, test and explain |
| **Existing DuckDB MCP server (`mcp-server-motherduck`, read-only) on an agent-only database file + a SKILL.md** | No server code; read-only by default; same pattern as Google's BigQuery MCP tools in production | Generic SQL tool, so governance comes from what the database contains and from the skill |

## Decision

- The build writes `agent.duckdb`, containing only the metric tables and non-PII marts. The agent's MCP server opens that file read-only. This is the prototype's version of an agent service account that can only see the `metrics` and `marts` datasets.
- `agent/SKILL.md` tells the agent which metric table answers which question, how to cite definition, dates and caveats, and when to say it doesn't know.
- Five golden questions are SQL queries with expected answers, run as tests.
- **Wrong-answer loop:** each reported wrong answer is traced to its root cause (metric definition, model, data, skill text or agent reasoning), fixed there, and added as a golden question so it can't recur. The demo includes one: counting paid teams from the client `credits_purchased` event, which ad blockers drop, instead of the ledger.
- Production: Google's MCP tools for BigQuery with an agent service account limited by IAM to `metrics` and `marts` (0022), plus the same skill.

## Why

- Zero server code; we configure, not build.
- The restriction is enforced by what the agent can reach, which is stronger than a tool's parameter checks.
- It mirrors production directly: restricted dataset + standard MCP tool + skill.

## What we give up

No LLM-in-the-loop evaluation in the prototype (golden questions test the data, not the agent's reasoning). A `query_metric` tool with typed parameters. The agent writes SQL against metric tables, guided by the skill.

## Likely challenges and our answers

- **"Walk us through a wrong answer."** The planted case above: the golden question fails, the root cause is the agent choosing an event instead of the paid metric, and the fix is a line in the skill.

- **"The agent can write any SQL. How is that governed?"** It can only see pre-computed metric tables and non-PII marts, read-only. The definitions live in those tables, so it can slice them but not redefine them. The skill and golden questions catch misuse.
- **"Why not your own tool with fixed parameters?"** It adds code to maintain for little gain at this size. If agents keep writing wrong SQL, that is the trigger to add a semantic layer (MetricFlow, 0006).

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Agents often misuse the metric tables | MetricFlow or a typed `query_metric` tool | Constrain what they can ask |
| Hops' agents can't use MCP | Expose the same tables through a Hops integration | Transport changes, governance doesn't |
