# 0017: Data quality gates in the build, volume checks, and few alerts with an owner

- **Status:** Proposed
- **Date:** 2026-12-14
- **Plan section:** [8. Data quality and monitoring](../plan.md#data-quality-and-monitoring); detail in [operations.md](../operations.md#1-data-quality-and-monitoring)

## Context

The brief asks for data quality and monitoring and the failure risks. A team of one cannot watch dashboards; most failures are silent (an event stops, a sync stalls). We run batch builds ([0014](0014-batch-orchestration-no-streaming.md)).

## Options considered

| Option | For | Against |
|---|---|---|
| **dbt tests, source freshness, volume anomaly and reconciliation tests inside `dbt build`; errors block publishing; warnings to one Slack channel** | No new tool; same code review as models; fails safe | Anomaly checks are crude (median and fixed percentages) |
| Observability platform (Monte Carlo, Elementary Cloud, etc.) | Auto-detects anomalies, lineage | Another licence and setup; unpriced here; overkill for one pipeline |
| Dashboards for humans to check | Flexible | Nobody looks; silent failures stay silent |
| Test only at the end (metrics) | Fewer tests | Hard to find where it broke |

## Decision

Four layers (freshness, schema, business rules, reconciliations and volume) run in every build. Errors stop downstream models, so the last good data keeps being served, and every answer carries its "as of" time. Warnings and errors go to one channel with a named owner. Volume check: today's count per event name against the trailing four-week same-weekday median, warn at ±25 percent, error at ±40 percent.

## Why

- Stopping on errors makes the failure visible and the data stale rather than wrong; stale with a timestamp is recoverable.
- Reconciliation to systems of record (`app.users`, billing) is the strongest check we have, and is exact, not statistical.
- Same weekday median handles weekend dips without a model.

## What we give up

Automatic detection of subtle drift (a property's distribution changes). Alert thresholds are guesses until we have real traffic; we plan a tuning pass after the first four weeks.

## Likely challenges and our answers

- **"A 40% threshold would miss a 20% drop in one event."** True for a single day. The warn at 25% catches it, and a weekly view catches slow decay. A missing key event is caught exactly by the reconciliation.
- **"Why block publishing instead of publishing with a warning?"** A wrong number that looks right is worse than a stale number with a timestamp. Warnings still publish.
- **"Why not buy an observability tool?"** One pipeline and one owner; revisit with many sources.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Many sources and several teams (beyond A6) | Add an observability tool and per-owner alert routing | Manual tuning stops scaling |
| Volume is very low or spiky (under 1M a month) | Weekly rather than daily volume checks | Daily counts too noisy |
| A real-time need (question 4) | Add streaming-side checks for that path | Batch checks come hours late |
| Hops has an on-call rota | Page on errors outside working hours too | Staleness has a cost at night |
