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

## What would change our mind

A real-time product requirement (for example in-app usage limits from analytics data), or Hops already relying on Profiles across other tools.
