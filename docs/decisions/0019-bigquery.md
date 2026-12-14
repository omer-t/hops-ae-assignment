# 0019: Production warehouse is BigQuery

- **Status:** Accepted (supersedes [0004](0004-warehouse-choice.md))
- **Date:** 2026-12-14
- **Plan section:** [5. Warehouse choice](../plan.md#warehouse-choice-for-production-not-the-prototype); context in [context.md](../context.md)

## Context

0004 said "reuse what Hops has". The job listing says Hops runs BigQuery and dbt on GCP, and the role owns that layer. So the question is answered.

## Options considered

| Option | For | Against |
|---|---|---|
| **BigQuery (existing)** | Already in place; team skills; GCP-native CDC (Datastream) and access controls (policy tags) | Per-byte pricing needs guardrails for agent queries |
| A second engine (ClickHouse, Snowflake) for product analytics | Faster interactive exploration | Second copy of data, second bill, second access model; no need at this scale |

## Decision

Use Hops' BigQuery for everything, in an EU region. The prototype stays on DuckDB (0005) for runnability, with SQL kept close to BigQuery's dialect and the differences listed.

## Why

- Reuse beats choosing (decision 0001, ladder rung 2).
- BigQuery's native features cover the role's requirements: Datastream for CDC (0021), policy tags, masking and row access policies for sensitive data (0022), per-user query cost limits for agents.

## What we give up

Nothing we wanted from other engines at this scale.

## Likely challenges and our answers

- **"Why is the prototype not in BigQuery then?"** So anyone can run it in seconds with no credentials. The dbt project is the deliverable; adding a BigQuery target is a profile change plus the listed dialect fixes.
- **"Agents will run up a BigQuery bill."** Agents read small metric tables first; the SQL tool has a bytes-billed cap per query and per day, set through BigQuery's maximum bytes billed and custom quotas.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Event volume grows to billions a month with sub-second exploration needs | Keep BigQuery for joins and metrics; consider BigQuery BI Engine first, ClickHouse only if that is not enough | Stay on one engine as long as possible |
| Data must stay in a specific EU country | BigQuery in that region | Region is a dataset setting |
