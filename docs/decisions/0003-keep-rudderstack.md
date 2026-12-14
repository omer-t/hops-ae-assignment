# 0003: Keep RudderStack for collection and route it to the warehouse

- **Status:** Proposed
- **Date:** 2026-12-14
- **Plan section:** [4. Requirements and scope](../plan.md#4-requirements-and-scope-what-each-tool-does-today)

## Context

The brief says to keep RudderStack. It already owns the SDKs, routing and (we assume) a tracking plan (A3). The question is how much of it to use.

## Options considered

| Option | For | Against |
|---|---|---|
| RudderStack warehouse destination writes raw tables | Config change, no code; standard documented schema | Batch loads (minutes to hours), not real-time |
| RudderStack to a stream (Kafka, Kinesis) then to the warehouse | Real-time | Infrastructure to run; no stated real-time need |
| Use RudderStack Profiles for identity | Built-in | Ties our core identity logic to a vendor feature we can't easily test or explain; may need a higher plan |

## Decision

Turn on the RudderStack warehouse destination. Keep its tracking plans as the event contract, versioned in git. Do identity resolution in dbt, not RudderStack Profiles. Remove the Amplitude destination only at cutover.

## Why

- Reuse before building (decision 0001): the warehouse destination is a setting.
- Its table layout (`tracks`, `identifies`, `pages`, one table per event) is public and stable, so our synthetic data can match it exactly and the dbt models would run on real data.
- Identity logic is the riskiest part of the metrics. Owning it in SQL makes it testable and explainable in the interview.

## What we give up

- Real-time data (default freshness is hourly to daily).
- Whatever RudderStack Profiles would give for free.

## Likely challenges and our answers

- **"Why not use Profiles?"** It may be fine, but we can't test it against an answer key or explain every rule. If Hops already pays for it, comparing our identity graph with Profiles is a good validation check.
- **"What if the warehouse sync is delayed?"** Source freshness checks alert on it (plan section 8).

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| A real-time product need, such as usage limits driven by analytics (question 4) | RudderStack to a stream (Kafka or Kinesis) plus the warehouse destination | Only a stream delivers sub-minute data |
| Hops already pays for RudderStack Profiles and uses it across tools | Use Profiles for identity, and test it against our dbt identity rules during the parallel run | Reuse beats rebuilding, if we can validate it |
| RudderStack is used client-side only, with no warehouse destination on the plan (A3) | Upgrade the plan or add the destination; if impossible, load via RudderStack's S3 destination and load from there | Still a config change, not a build |
