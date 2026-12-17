# 0027: The dbt models build one row per user, and plain dbt tests prove them against the answer key

- **Status:** Accepted
- **Date:** 2026-12-14
- **See:** [README: the three metrics](../../README.md#the-three-metrics), [dbt/](../../dbt/models)

## Context

The brief asks how we "would check the numbers are right". The generator ([0026](other.md#0026-generator-shape-and-scope)) writes an answer key computed from the clean world before any noise, one row per user in `expected/user_truth.csv` plus the three metric tables. The models only see the noisy raw tables. Scope is small ([0024](0024-scope-build-core-describe-rest.md)): no extra packages or tools unless they earn their place.

## Options considered

| Option | For | Against |
|---|---|---|
| Compare only the three metric tables with the key | Fewest tests | A failing week says "WAU is 3 off", not which users or which rule |
| `dbt_utils.equality` (or `dbt-audit-helper`) for the comparisons | Standard, reused | A package download in every build for what is two `except` queries; one more thing to explain |
| Python tests reading the warehouse | Familiar | A second test runner beside dbt; production checks would not run in `dbt build` |
| One wide table: every event row also carries its user's facts | One table to query, the shape some dashboard tools prefer | A fact learned later about a user (the channel, a payment) rewrites all of that user's event rows; the answer key is one row per user, so it could not be compared row for row |
| **One user-grain mart (`dim_users`) that the metrics sum, and singular dbt tests that diff it and each metric with the key, both directions** | A wrong number is traced to named users and a named rule; runs inside `dbt build`; plain SQL | The test files are specific to the synthetic data |

## Decision

Layers: staging (rename, type, deduplicate, drop PII) → intermediate (`int_identity_map`, `int_first_touch`, `int_consumption_valued`, a week spine) → marts (`fct_events`, `dim_users`) → metrics (`metric_wau`, `metric_signup_funnel`, `metric_retention_by_channel`). `dim_users` holds every per-user fact and the metrics are counts and sums of it. The two marts form a small star schema: `fct_events` has one row per event and `dim_users` one row per user, joined on `user_id`. Each metric table has one row per week (`metric_wau`), per signup week (`metric_signup_funnel`) or per signup week and channel (`metric_retention_by_channel`). Singular tests in `dbt/tests/` return the rows that differ between our tables and the key, from either side; built-in `unique`, `not_null`, `relationships` and `accepted_values` guard the keys and categories. "Now" is a dbt variable, `as_of`, set to the generator's cutoff.

## Why

- The key has one row per user, so the mart that matches it has one row per user too: when a test fails, `select * from` the test shows the users and the columns that differ.
- Each planted problem has a test that fails if its rule is removed. We checked by breaking each rule: removing deduplication fails the duplicates test, dropping the refund rule or the test-team flag fails the user and metric tests, and ignoring the identity map fails the user and channel tests (1,670 rows).
- `except` both ways is a sentence to explain and needs nothing installed.
- `as_of` makes the build reproducible: cohort completeness and week-4 eligibility do not change with the day you run it. In production it is the build time.

## What we give up

- The answer-key tests only exist because the data is synthetic. In production they become reconciliation tests (paid users against billing, signups against the app table) and the parallel run against Amplitude (plan section 9).
- Event times use RudderStack's `timestamp`, which corrects device clocks but adds network transit time (seconds). The key action time is checked with a 5 second tolerance; day and week boundaries are unaffected.
- Deduplication does not change any metric here (they count distinct users), so only the duplicates test catches its removal. It matters for event counts and credit sums.
- Taking device matching out of the event table (`fct_events`) fails no test, because every product event in this data already carries a user id. The channel tests catch it where it matters (the first page view is anonymous), and on real data the parallel run covers it.

## Likely challenges and our answers

- **"You wrote the data and the tests. Of course they pass."** The key comes from the clean world, the models from the noisy tables, and the tests fail when a rule is broken (see Why). What they cannot catch is a business rule both sides got wrong the same way; that is what the written definitions and the parallel run are for.
- **"Why not dbt_utils?"** It would work. Two `except` queries are simpler than a dependency, and the production tests we would add next (reconciliation, freshness, volume) are built in or one line of SQL.
- **"Why is `dim_users` so wide?"** It is the one place each per-user rule lives. Metrics become counts, an agent can answer follow-ups from it, and new metrics reuse the same facts. A strict reviewer may say a dimension table should not hold numbers like revenue. A stricter design splits who the user is from what they did; we would split it when history is needed.
- **"Why a star schema and not one wide table?"** Events are the big table, so they stay narrow and cheap to update. A fact learned later about a user changes one user row, not millions of event rows. MetricFlow is built for this shape and joins events to users itself. If a dashboard tool wants one wide table, it is a view on top.
- **"What happens on real data with no answer key?"** The generic tests stay; the singular tests are replaced by reconciliations against billing and the app database, plus week-over-week volume checks ([0017](0017-data-quality-gates-and-few-alerts.md)).

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Teams are large and team questions dominate (seats, team retention) | Add `dim_teams` and compute paid and revenue there; `dim_users` joins it | Today `dim_users` credits paid to each team's creator (`is_team_creator`), which is enough when four in five teams have one person; with big teams a team-grain model is clearer |
| Hops already uses dbt_utils or audit_helper | Use their `equality` test | Familiar to the team, same result |
| Real data and a trusted reference report exist (for example Amplitude during the parallel run) | Replace answer-key tests with tolerance-based reconciliations against that report | There is no exact truth on real data |
| Production volumes on BigQuery | The event models are incremental already ([0030](0030-incremental-event-models.md)); reconciliations run on a recent window | BigQuery bills by data scanned, and full-table diffs grow every month |
| Hops has its own modelling standard (for example one wide table per subject) | Follow it: staging and intermediate models stay, only the shape of the marts changes | Matching the team's other models matters more than this choice |
| A dashboard tool or the analysts want one wide table | Add it as a view that joins `fct_events` to `dim_users` | The two marts stay the tested source, and a view costs nothing to keep in step |
