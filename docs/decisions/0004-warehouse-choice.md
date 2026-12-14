# 0004: Production warehouse: reuse what Hops has, else BigQuery or Snowflake

- **Status:** Proposed
- **Date:** 2026-12-14
- **Plan section:** [5. Alternatives, warehouse choice](../plan.md#warehouse-choice-for-production-not-the-prototype)

## Context

We don't know if Hops has a warehouse (question 2, assumption A6). Scale is about 30M events a month (A5).

## Options considered

| Option | For | Against |
|---|---|---|
| Whatever Hops already runs | No new vendor, data already there, skills exist | Unknown |
| BigQuery | No ops; cheap on-demand at this size; mature dbt and RudderStack support | Per-query pricing needs guardrails for agent queries |
| Snowflake | No ops; strong access control and masking; mature tooling | Warehouse sizing and idle costs need tuning |
| ClickHouse Cloud | Very fast interactive queries over huge event volumes | More modelling care (joins, updates); less natural for billing/CRM data |
| MotherDuck | Same SQL as our prototype; simple | Younger product; check RudderStack destination support |

## Decision

Reuse Hops' existing warehouse if there is one. If not, choose BigQuery or Snowflake based on the cloud Hops already runs on. Not ClickHouse at this scale.

## Why

- At 30M events a month any of these works; the deciding factors are existing contracts, the cloud provider and team skills, not features.
- BigQuery and Snowflake handle the mixed workload (event scans and relational joins to billing and CRM) well. ClickHouse shines on the first and is weaker on the second.
- We avoid presenting a vendor pick as if it were a technical necessity.

## What we give up

A single confident answer. We accept that, because a confident pick without knowing Hops' stack would be a guess.

## Likely challenges and our answers

- **"Just pick one."** With no other information: BigQuery, because on-demand pricing at this volume costs little and needs no sizing. We would protect it with per-user query cost limits, mostly for agent queries.
- **"Agents will run expensive queries."** The agent reads small metric tables first; `run_sql` has a row limit, a timeout and only modeled schemas, and BigQuery/Snowflake both support per-role cost or resource caps.

## What would change our mind

Event volume growing by 100x with interactive exploration needs (consider ClickHouse for events only), or an existing warehouse that can't handle the load.
