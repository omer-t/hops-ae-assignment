# 0017: Data quality checks in every build, publish only when they pass, few alerts with one owner

- **Status:** Proposed (the build tests are built; freshness, volume checks, write-audit-publish and alert delivery are described)
- **Date:** 2026-12-14
- **See:** [operations.md sections 1 and 4](../operations.md#1-data-quality-and-monitoring), [0027](0027-dbt-models-tested-against-answer-key.md)

<sub>In plain words: automatic checks run every time the data is rebuilt; if one fails, people and AI assistants keep seeing yesterday's good numbers, and one named person gets told.</sub>

## Context

The brief asks for data quality, monitoring, the main failure risks and how we would detect them. One analytics engineer owns the platform (A6), up to a day a week once migrated, a rough estimate ([estimates](../estimates.md#4-people)). Wrong numbers that look plausible are the worst outcome, because people and agents act on them. dbt writes a model before running its tests, so a failed test alone does not stop BI from reading the bad table.

## Options considered

| Option | For | Against |
|---|---|---|
| dbt tests only, results read by hand | Nothing to set up | Failures go unnoticed; a failed model is already visible to readers |
| **dbt tests in four layers inside every build, build into a staging dataset and publish only when all pass (write, audit, publish), alerts to one channel with one owner** | Uses what dbt and BigQuery already do; readers never see a failed build; one person knows they own it | Thresholds are guesses until there is real traffic; a little CI work for the swap |
| A data observability tool | Anomaly detection and lineage out of the box | Another licence and tool to learn, for one source and one owner |
| A second test framework beside dbt | Rich checks | A second test framework to run and explain |

## Decision

Four layers of checks run inside every `dbt build`:

1. **Freshness:** each source has a loaded-at time; warn after 6 hours, error after 24 (tuned per source).
2. **Schema:** `unique`, `not_null`, `relationships`, `accepted_values` on keys and categories; model contracts on marts.
3. **Business rules:** the funnel never grows down its steps; WAU never exceeds users created; channel shares sum to 100 percent; no email-shaped text in marts.
4. **Reconciliation and volume:** paid users against billing (exact); signups against the app's users table; each event's daily count against the median of the same weekday over the last four weeks, warning at ±25 percent and error at ±40.

dbt already skips everything downstream of a failed test, but it has written the failed table itself. So the build writes to a draft dataset, which is copied over the published datasets only when every check passes (write, audit, publish). Every answer carries a "data as of" time. Warnings and errors go to one Slack channel with a named owner; errors page the owner in working hours.

In the prototype, layer 2 runs, and the answer-key diffs stand in for layer 4. The agent's database is written only after every test passes, which is the same publish-on-pass idea on one file.

## Why

- Stale data with a timestamp is recoverable; wrong but plausible data is not. Publishing only on pass trades freshness for correctness.
- Reconciliation to billing and the app database is exact, not statistical, so it catches the errors that matter most (paid, signups).
- A same-weekday median handles weekend dips without a model to maintain.
- Everything runs in dbt, which the role already owns, so there is one tool to learn and explain.

## What we give up

- Subtle drift: a slow 5 percent decline passes daily checks until the weekly view or a reconciliation shows it.
- Freshness on bad days: if a check fails, readers see yesterday's numbers until it is fixed.
- Thresholds are guesses; we plan a tuning pass after four weeks of real traffic.

## Main failure risks and how we detect them

The full list of 13 is in [operations.md section 4](../operations.md#4-main-failure-risks-and-how-we-detect-them). The five most likely:

| Risk | Detected by | First move |
|---|---|---|
| An app release stops sending an event, or renames it | Daily volume per event; new-event-name report ([0018](0018-event-changes-through-git.md)) | Fix tracking or add an alias |
| RudderStack sync stalls | Freshness check | Re-sync; answers show "data as of" |
| Ad blockers drop client events | Signup events reconciled with the app's users table | Use the app database and ledger as truth (already the rule for paid) |
| Identity bug merges or splits people | Stitched users against app users; users-per-person ratio | Fix the rule, rebuild |
| An agent answers from wrong SQL | Golden questions on every build; agent query log | Fix the root cause, add a golden question |

## Likely challenges and our answers

- **"A test fails at 6 AM. What do BI and the agent see?"** Yesterday's published data, with its "as of" time, because the failed build never swapped in. In the prototype the warehouse file does hold the failed table, but the agent's database does not.
- **"40 percent misses a 20 percent drop."** For one day, yes. The 25 percent warning, a weekly view and the exact reconciliation to billing catch it.
- **"Why not an observability tool?"** At one source and one owner, dbt tests cover it. The trigger to add one is several sources, several teams or an on-call rota.
- **"Who fixes it at the weekend?"** Nobody, by design: errors page in working hours, and readers see an "as of" time instead of wrong numbers.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Many sources, several teams (A6 grows) | An observability tool and alerts routed per owner | Checks by hand stop scaling |
| Hops has an on-call rota | Page on errors out of hours too | Matches how engineering already works |
| Under 1M events a month | Weekly volume checks, not daily | Daily counts are too noisy |
| Real-time numbers are needed | Streaming checks for that one feed | Batch checks run too late |
