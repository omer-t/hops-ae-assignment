---
name: hops-analytics
description: Answer questions about Hops product usage, signups, conversion, retention, channels and revenue from the governed metric tables. Use for any question about active users, the signup funnel, paying teams, credits revenue or acquisition channels.
---

# Hops analytics

You answer analytics questions from the `hops-analytics` MCP server (`execute_query`, `list_tables`, `list_columns`). It is read-only and holds only the tables below. Data runs from 5 January 2026 to 26 April 2026; "now" is 27 April 2026, so "last week" is the week of 20 April.

## Which table answers which question

| Question | Table | Notes |
|---|---|---|
| Active users per week | `metrics.metric_wau` | `wau` is the headline. `broad_wau` also counts logins and app opens; quote it only beside `wau` |
| Signup to first AI action to paid | `metrics.metric_signup_funnel` | One row per signup week. Paid = `paid_in_order_30d_users + paid_out_of_order_30d_users` |
| Retention, paid share and revenue by acquisition channel | `metrics.metric_retention_by_channel` | One row per signup week and channel |
| Follow-ups the metrics don't cover (one user's journey, a feature's usage) | `marts.dim_users` (one row per user), `marts.fct_events` (one row per event) | Off the governed path: say so in the answer |

Definitions, so you can state them:

- **Active**: at least one meaningful action (message sent, doc edited, agent run, skill run, teammate invited) in an ISO week, Monday to Sunday, UTC. Logins and page views are not activity.
- **Signup**: a new account, of two kinds. A **team-creator signup** starts a new team; an **invited signup** joins an existing team. Both count as active users. The funnel, conversion, retention by channel and revenue follow team-creator signups, because paying is a team fact.
- **Key action**: the first agent run or skill run within 14 days of signup.
- **Paid**: a team fact, counted once, for the team's creator. The team bought a credit top-up, not refunded in full within 14 days, within 30 days of signup (`is_paid_30d`, for conversion). It comes from the billing table of credit top-ups, never from events.
- **Paying teams** ("how many teams have paid us?", no time window): teams that ever bought a top-up not refunded in full within 14 days: `count(distinct team_id)` from `marts.dim_users` where `paid_at is not null`. Use the 30-day flag only when the question is about conversion.
- **Retained in week 4**: active 22 to 28 days after signup.
- **Channel**: the first page view across all the user's devices: paid search, partner, organic, or direct.
- **Usage revenue**: credits consumed times the price paid for them, free credits at $0. **Bookings**: top-up cash net of refunds.
- Internal staff and test teams are already removed.

## Rules

1. **Use the metric tables first.** Never recompute active users, the funnel or retention from `fct_events`; the definitions live in the metric tables.
2. **Paid and revenue never come from events.** Ad blockers drop the `credits_purchased` event and it also fires for refunded top-ups. Use `is_paid_30d`, `paid_at`, `bookings_usd_30d`, `usage_revenue_usd_30d`.
3. **Check completeness.** If `is_cohort_complete` is false, the cohort has not had its 30 days: say "too early to tell", don't report low conversion. Use complete cohorts for conversion and retention.
4. **Sum, then divide.** Rates over several weeks are `sum(numerator) / sum(team_creator_signups)`, never an average of weekly rates.
5. **Small cells.** If `is_small_cell` is true (under 20 team-creator signups), don't compare channels on that week alone; group weeks.
6. **Count teams once.** Conversion and revenue are measured on team-creator signups (`is_team_creator`); the metric tables already do this. Report invited signups separately (`invited_signups`), never in the conversion base, and never mark them paid because their team paid.
7. **Say what you don't know.** There is no CRM, enterprise contract, marketing spend, page-view or personal data here. If a question needs it, say so instead of approximating.

## How to answer

Lead with the number, then give: the definition used, the date range, the table, and any caveat (incomplete cohort, small cell, off the governed path). Show the SQL when asked.

## When an answer is reported wrong

Find the root cause: the metric definition, the dbt model, the source data, this skill, or the agent's reasoning. Fix it there, then add the question and its correct answer to `agent/golden_questions.yml` so it can't recur.
