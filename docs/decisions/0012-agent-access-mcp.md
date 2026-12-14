# 0012: Agents access data through a small MCP server, governed metrics first

- **Status:** Superseded by [0025](0025-reuse-existing-mcp-server.md): reuse an existing MCP server instead of writing one
- **Date:** 2026-12-14
- **Plan section:** [7.5 Agent access](../plan.md#75-agent-access)

## Context

The brief wants AI agents to self-serve analytics for GTM, engineering and product, with reliable answers.

## Options considered

| Option | For | Against |
|---|---|---|
| Give the agent a raw SQL connection | Most flexible | Agents write their own metric logic, so answers disagree; PII exposure |
| Text-to-SQL over the whole warehouse | Flexible | Same problems; hard to evaluate |
| A vendor AI feature in the BI tool | No build | Tied to one tool; not available to agents outside it |
| **MCP server with three tools: `list_metrics`, `query_metric`, `run_sql` (read-only, modeled schemas, no PII, row limit)** | Governed answers first; works with any MCP client; small | Only as good as the metrics we've defined |

## Decision

A small MCP server exposes the catalog and the metric tables, plus a restricted read-only SQL tool whose results are labelled ungoverned. Every answer cites definition, filters, dates and freshness. About ten golden questions with known answers are tested in CI. Every tool call is logged.

## Why

- MCP is what Claude and other agents speak natively, so GTM, product and engineering can use it from tools they already have.
- Governed-first means two people asking the same question get the same number.
- The SQL tool keeps flexibility without pretending it is governed.

## What we give up

No LLM-in-the-loop evaluation in the prototype (only the tools are tested). No natural-language UI of our own.

## Likely challenges and our answers

- **"What stops the agent from hallucinating a number?"** It must call a tool to get numbers, and the answer cites the tool output. Golden-question tests check the tools; an LLM eval set is the named next step.
- **"Can the agent see emails?"** No. Its database role has no access to the PII model (decision 0013).
- **"Why not a CLI?"** A CLI fallback is one extra function over the same code; MCP is the primary surface because agents use it directly.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Hops standardises on an agent platform with its own data connector | Expose the same metrics through that connector | Meet agents where they are |
| Most questions need ad hoc slices, not fixed metrics | MetricFlow behind the MCP server (decision 0006) | Governed slicing instead of falling back to SQL |
| Only analysts will use agents, and they know SQL | Read-only SQL tool on marts plus the catalog | Governance matters less for experts |
| Hops already uses a BI tool with a built-in AI assistant | Use it for humans, keep MCP for other agents | No duplicate build |
