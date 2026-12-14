# 0005: Build the prototype on DuckDB and dbt

- **Status:** Proposed
- **Date:** 2026-12-14
- **Plan section:** [7.1 Stack](../plan.md#71-stack-by-the-ponytail-ladder)

## Context

The prototype must run end to end on synthetic data, be easy for interviewers to run, and show the same approach we propose for production.

## Options considered

| Option | For | Against |
|---|---|---|
| DuckDB + dbt-duckdb | Free, local, one file, no accounts; dbt project moves to BigQuery/Snowflake with an adapter change | Not the production warehouse; a few SQL functions differ |
| A free-tier cloud warehouse | Closer to production | Needs accounts and credentials to run; slower to demo |
| Python / pandas notebooks | Quick to write | Not how we'd build production; no tests, lineage or docs for free |

## Decision

DuckDB as the warehouse and dbt Core with dbt-duckdb for models, tests and docs. A Makefile runs everything (`make demo`).

## Why

- Anyone can clone and run it in seconds with no credentials.
- dbt is the production tool we propose, so the prototype is the real design at small scale, not a mock.
- dbt gives tests, lineage and model descriptions, which the agent also reads.

## What we give up

Proof that it runs on the production warehouse. We will list the SQL functions that differ (for example date functions) so the port is visible.

## Likely challenges and our answers

- **"DuckDB isn't production."** Correct, and we don't propose it for production: Hops already runs BigQuery. The dbt project is the deliverable; the engine underneath is swappable.
- **"How do you know it ports?"** The models use standard SQL plus a short list of dialect differences, which we document.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Interviewers want to see it in a cloud warehouse | Add a dbt target for BigQuery or Snowflake; models unchanged | The engine is swappable, the project isn't |
| Hops shares a real sample of RudderStack data | Same stack, run on the sample instead of synthetic data | Real data beats synthetic for validation |
