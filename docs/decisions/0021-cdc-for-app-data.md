# 0021: App data arrives by CDC; updates and deletes are handled explicitly

- **Status:** Proposed
- **Date:** 2026-12-14
- **Plan section:** [6. Target architecture](../plan.md#6-target-architecture); context in [context.md](../context.md)

## Context

The role asks for experience with CDC ingestion "including the effects of source updates and deletions". Users, teams, credit ledger and possibly the CRM (Hops runs its CRM on Hops) live in the app database. A user can change email, a team can be deleted, and GDPR deletions remove rows.

## Options considered

| Option | For | Against |
|---|---|---|
| Daily full snapshots of app tables | Simple | Loses history between snapshots; deleted rows silently vanish |
| **CDC into BigQuery (Datastream on GCP), with change rows kept** | Every insert, update and delete is visible; near real time; managed | Need to model current state and handle deletes on purpose |
| Managed ELT (Fivetran, Airbyte) | Also CDC-capable | Another vendor when GCP has Datastream |

## Decision

Replicate the app database to BigQuery with Datastream (or whatever Hops already uses). In dbt: staging builds current state from the change rows; a dbt snapshot keeps history for slowly changing fields (email, plan, team membership); hard deletes are honoured, so a deleted user disappears from marts and their events are detached from PII through the identity graph. The prototype simulates this with a small change log (an email update, a deleted user) and tests both.

## Why

- Reuse the GCP-native tool if nothing else is in place.
- Deletes are where metrics silently drift: a deleted user can drop out of past WAU. We decide the rule instead of discovering it: past metric values are kept as aggregates; the person's rows go.

## What we give up

A little complexity in staging (current-state logic and delete handling).

## Likely challenges and our answers

- **"A user is deleted. Does last month's WAU change?"** Published weekly aggregates are kept as they were; a rebuild from scratch would drop that user. We say so in the metric's caveats, and snapshot published metric tables if exact reproducibility is needed.
- **"What about soft deletes?"** Treated as deleted for metrics from the deletion time, and kept for audit until the hard delete.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Hops already replicates with Fivetran or a custom pipeline | Use it; same modelling rules | Reuse |
| App database is small and history isn't needed | Daily snapshots, plus a deleted-ids feed | Less to run |
| Strict reproducibility of published numbers required | Freeze published metric tables per period | Rebuilds can't change history |
