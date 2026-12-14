# 0023: Agents get an analytics skill on top of the MCP tools, and wrong answers feed a loop

- **Status:** Proposed (amends [0012](0012-agent-access-mcp.md))
- **Date:** 2026-12-14
- **Plan section:** [7.5 Agent access](../plan.md#75-agent-access); context in [context.md](../context.md)

## Context

The role says: maintain "AI-agent skills for self-service analytics" and "investigate wrong AI-agent answers and fix root causes". Hops' own product is built around agents and skills, and Hops runs itself on Hops, so the analytics agent will probably be a Hops agent with a skill.

## Options considered

| Option | For | Against |
|---|---|---|
| MCP tools only (0012) | Small | Tools don't teach the agent which metric to pick or how to caveat |
| **MCP tools plus one analytics skill (a SKILL.md: how to choose a metric, definitions, caveats, when to say "I don't know")** | Matches how Hops works; the skill is reviewable text | One more file to maintain |
| Fine-tuned or prompt-only agent | None | Not inspectable |

## Decision

Ship the MCP server from 0012 plus `agent/SKILL.md`: which metric answers which kind of question, required citations (definition, filters, dates, freshness), small-cell caveats, and when to refuse. Wrong answers get a loop: each reported wrong answer is traced to its root cause (definition, model, data, skill text or agent reasoning), fixed there, and added as a golden question so it can't recur.

## Why

- It is what the role does day to day, so the prototype shows the job, not just the architecture.
- Most wrong agent answers come from picking the wrong metric or missing a caveat, which a skill fixes in text.

## What we give up

A little more to maintain. No LLM-in-the-loop eval in the prototype (still named as next step).

## Likely challenges and our answers

- **"Walk us through a wrong answer."** We will demo one: the agent answers "paid users" from the `credits_purchased` event, which ad blockers drop; the golden question catches it; the fix is in the skill text (use the paid metric, which comes from billing).

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Hops' agents can't use MCP | Expose the same tools as Hops integrations or an HTTP API | Same tools, different transport |
| Agents are used only by the data team | Skip the skill, keep the tools and golden questions | Experts need less guidance |
