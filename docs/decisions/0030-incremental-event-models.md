# 0030: Event models are incremental, with a three-day lookback

- **Status:** Accepted (built: the three RudderStack staging models and `fct_events`; proven by `make incremental`, which `make test` and CI run)
- **Date:** 2026-12-16
- **See:** [dbt/macros/incremental_window.sql](../../dbt/macros/incremental_window.sql), [fct_events.sql](../../dbt/models/marts/fct_events.sql), [0005](other.md#0005-prototype-on-duckdb-and-dbt), [0007](0007-identity-stitching.md), [estimates](../estimates.md#31-warehouse-bigquery)

*In plain words: events are by far the biggest data. Instead of reprocessing every event ever sent on each run, each run handles only the last few days, and the rest stays as it was.*

## Context

Events are the heaviest part of the pipeline: about 30M a month (A5), growing every month, while users, teams and the ledger stay small. BigQuery bills by data scanned. Processing every event in one query on every run gets slower and dearer each month, even if it is cheap in year one (about $60 a month for a full daily rebuild after a year). Three things make events awkward to process in pieces: RudderStack retries deliver duplicates, events arrive late (a phone offline for a day), and a device's earlier anonymous events only get a user when that device signs in, possibly weeks later.

## Options considered

| Option | For | Against |
|---|---|---|
| Full rebuild on every run | Simplest; always correct | Cost and run time grow every month; one big query over all history |
| **Incremental: each run reads rows received in the last 3 days, replaces rows by id; partitioned by day, clustered by user** | Each run touches a few days; duplicates and late events inside the window are handled; the same SQL works for a full rebuild | Rules for what to reprocess must be right; anything outside the window needs a full refresh |
| Split by event type (RudderStack's per-event tables) and build only the events the metrics need | Reads far less data | One model per event type to maintain; new events need new models |
| Streaming | Fresh to the minute | No need for it (0014); far more to run |

## Decision

The RudderStack staging models and `fct_events` are incremental dbt models. A run reads only rows received within 3 days (`lookback_days`) before the newest row already loaded, and replaces rows with the same id, so a retried duplicate never doubles. `fct_events` also rebuilds older anonymous events whose device was first identified inside the window, because their user only became known now. On BigQuery the tables are partitioned by event day and clustered by user id (set in each model's config, used only on BigQuery). Per-user and per-device tables (identity map, first touch, `dim_users`) are rebuilt in full: they are small. A weekly full refresh (`dbt build --full-refresh`) catches anything older than the window (described, not scheduled in the prototype).

## Why

- Volume sits in events, so that is where incremental pays. Small tables stay simple full rebuilds.
- The lookback is the honest answer to late and duplicate data: three days covers retries and phones that were offline, at the cost of reprocessing three days.
- Re-stitching on identify is the identity problem meeting incrementality: without it, pre-signup events keep a null user forever. One extra condition handles it.
- `make incremental` loads all but the last two weeks, then the rest incrementally, and every answer-key test must still pass. So the incremental logic is tested, not just described. On the way, 46 anonymous page views (48 rows with duplicates) from before the split belong to devices identified after it.

## What we give up

- A duplicate or late event more than 3 days after the newest loaded row is only fixed by the weekly full refresh.
- More rules to explain than a full rebuild.
- The test data has no duplicates that straddle the split, so replacing a duplicate across runs is written but not exercised.
- Splitting by event type is not done: the three metrics read a handful of event names from one table, which is fine at this size.

## Likely challenges and our answers

- **"Processing all events in one query won't scale."** Agreed, which is why only the event models are incremental, each run reads three days, and BigQuery skips other days through the date partition.
- **"An event arrives a week late."** It lands in the next run only if it was received in the window; received late means a recent `received_at`, so it is picked up. An event older than the window by receipt time waits for the weekly full refresh.
- **"A user signs up two weeks after browsing anonymously."** The identity map is rebuilt in full, and `fct_events` reprocesses that device's older events in the run where it was first identified. Tested by `make incremental`.
- **"Why not split events by type?"** RudderStack already writes one table per event type besides `tracks`. If a few heavy events dominate cost, reading only those tables is the next step.
- **"How do you backfill a new column?"** A full refresh of that model (`dbt build --full-refresh -s model+`), or a date-ranged rebuild; see [0018](0018-event-changes-through-git.md).

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Volume stays small (a few million events a month, A5) | Full rebuilds; drop the incremental config | Simpler, and the cost is negligible |
| Events often arrive more than 3 days late (offline mobile app) | Longer lookback (7 days) or lookback on event time too | Catch more late data in regular runs |
| Billions of events a month, or a few event types dominate | Split heavy event types into their own incremental models; consider BigQuery's insert-overwrite of whole partitions | Read and rewrite less per run |
| A real-time need (question 4) | A stream for that one use case, batch for the rest ([0014](other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming)) | Incremental batch stays the backbone |
