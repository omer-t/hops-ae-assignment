# 0014: Scheduled dbt builds in CI; no orchestrator, no streaming

- **Status:** Proposed
- **Date:** 2026-12-14
- **Plan section:** [6. Target architecture](../plan.md#6-target-architecture), [11. Skips](../plan.md#11-what-we-deliberately-skip)

## Context

Data must be refreshed regularly. Nothing in the brief needs sub-hour freshness (question 4 asks).

## Options considered

| Option | For | Against |
|---|---|---|
| **`dbt build` on a schedule (GitHub Actions or dbt Cloud)** | No infrastructure; tests run every build | Hourly at best in practice |
| Airflow or Dagster | Handles many dependent pipelines | A service to run for one job |
| Streaming (Kafka + stream processing) | Real-time | Large operational cost; no stated need |

## Decision

Run `dbt build` hourly or daily on a schedule. Add an orchestrator when there are several pipelines with dependencies between them; add streaming only for a real-time requirement.

## Why

One scheduled job needs no orchestrator. Freshness of an hour is enough for weekly metrics, funnels and retention.

## What we give up

Real-time dashboards and alerts on product events.

## Likely challenges and our answers

- **"What if a PM wants today's launch numbers live?"** Hourly builds give same-day numbers. For live launch monitoring, RudderStack can also send events to a lightweight real-time tool for that one need.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| A real-time need (in-app limits, live launch monitoring) (question 4) | RudderStack to a stream for that one use case; batch for the rest | Stream only where needed |
| Several pipelines with dependencies (ML features, reverse ETL) | Dagster or Airflow | Orchestration earns its keep |
| Hops already pays for dbt Cloud | dbt Cloud jobs | Reuse |
