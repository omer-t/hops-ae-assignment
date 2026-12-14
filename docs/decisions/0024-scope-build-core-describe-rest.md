# 0024: Build the core, describe the rest

- **Status:** Accepted
- **Date:** 2026-12-14
- **Plan section:** [0. Scope and budget](../plan.md#0-scope-and-budget)

## Context

Four limits shape the work: the Claude usage budget, the time to build, the time the candidate has to learn every detail well enough to defend it, and the attention span of the interviewers. A prototype that does everything the plan describes would cost more on all four than it returns.

## Options considered

| Option | For | Against |
|---|---|---|
| Build everything in the plan (all messy cases, CRM, CDC, custom MCP server, separate defense and assumption docs) | Looks thorough | More to pay for, build, learn and read; each extra piece is something to defend |
| **Build only what the three metrics need end to end; describe the rest in docs with the production approach** | Small enough to understand fully; every line in the repo can be explained | Some topics are claims, not demos |

## Decision

The prototype demonstrates five things, and nothing else is built:

1. RudderStack-shaped events plus a credit ledger, with five planted problems: duplicates, anonymous-to-user stitching (incl. two devices), internal users, a dropped client purchase event, a refunded first top-up.
2. dbt models for the three metrics, with tests against an answer key.
3. Agents reading the metrics through an existing MCP server (0025) and a short analytics skill.
4. Five golden questions with known answers.
5. `make demo` running it all.

Everything else is described, not built: clock skew, late events, bots, event renames, CDC deletes, CRM and enterprise deals, BigQuery access controls, monitoring. Each is covered in a decision record or in `operations.md`.

Documents are cut too: no separate `assumptions.md` or `defense.md`. Assumptions live in the plan and README; the defense lives in each decision record's "Likely challenges" section. The README stays at about two pages.

Revenue in the prototype values consumed credits at list price ($1 per 1,000 credits), not at the price each team actually paid; this amends [0020](0020-metrics-for-credit-pricing.md) for the prototype only.

## Why

- Interviewers look at a few things closely. Three metrics that are clearly right beat ten features half shown.
- The candidate has to defend every line; less code means each part can be learned properly.
- Reuse (dbt tests, an existing MCP server) costs no build time and is easier to defend than custom code.

## What we give up

Live demos of the described topics. If asked, we answer from the decision record instead of running code.

## Likely challenges and our answers

- **"You didn't handle late events / bots / CDC deletes."** Correct in the prototype, by choice. Here is the production approach (record 0017, 0018, 0021), and here is why the five planted cases were the ones that change the three metrics most.
- **"Why list price for revenue?"** Self-serve top-ups all cost the same list price, so the difference is small; per-purchase valuation is a known upgrade in 0020.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| The interviewers expect a broad, production-like build | Add the described pieces in priority order: CDC deletes, then CRM, then monitoring | Most-asked topics in the role listing first |
| More time and budget than expected | Add the cut planted cases to the generator; models already have the rules described | Cheap to add once the core is done |
