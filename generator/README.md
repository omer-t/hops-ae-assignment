# Synthetic data generator

`make generate` writes `data/raw.duckdb` (raw tables) and `expected/*.csv` (the answer key) in about a second. `make test` runs the checks. Fixed seed 42, standard library plus DuckDB.

## How it works (three steps, so the key never sees the noise)

1. `simulate()` builds a **clean world**: visitors, sessions, signups, activity, credit consumption, top-ups, refunds.
2. `answer_key()` computes every expected number **from that clean world**.
3. `raw_tables()` wraps the same rows in RudderStack envelopes and plants the mess. Noise uses its own random stream, so it can never change the truth.

## Raw tables

| Table | Notes |
|---|---|
| `rudderstack.tracks` | `id, anonymous_id, user_id, event, event_text, original_timestamp, timestamp, sent_at, received_at, context_*`, plus event properties as columns (`run_id`, `packs`, ...). One table, not one per event: the per-event tables are a RudderStack convenience and add nothing to the demo |
| `rudderstack.pages` | `anonymous_id`, `user_id` (null before signup), `url`, `referrer`, `context_campaign_*` |
| `rudderstack.identifies` | `anonymous_id`, `user_id`, `email`, names |
| `app.users`, `app.teams` | Source of truth for signups. `role` is `owner` for the person who created the team (a signup) or `member` for an invited signup (228 members; 150 of 791 teams have 2 to 5 people). `credit_balance` is the app's own counter |
| `billing.credit_purchases` | Top-ups: 20,000 credits for $20, USD only, `refunded_at`, `amount_refunded` |
| `billing.credit_ledger` | `grant_free` (5,000), `purchase`, `consumption` (`source_id` = the event's `run_id`), `refund` |

Events: `signup_completed, logged_in, app_opened, message_sent, doc_edited, agent_run, skill_run, teammate_invited, credits_purchased`. Which are meaningful, key or lifecycle is in `reference/event_catalog.csv`; the UTM-to-channel rules are in `reference/channel_mapping.csv`. dbt copies both as seeds, so the generator and the models share one definition.

## Planted problems (each has a test)

| Problem | Where it shows | Test |
|---|---|---|
| Duplicate delivery | Same `id` twice in `tracks`, `pages`, `identifies` (about 1.5 percent) | `test_duplicates_planted` |
| Anonymous browsing, then identify | Pages with a null `user_id` before signup; identify at signup | `test_identity_cases` |
| One user, two devices | About 30 percent of repeat visitors: first touch on a phone, signup on a laptop, phone identified days later | `test_identity_cases` |
| Internal and test users | 12 `@hops-internal.example` users, 3 users in `is_test` teams | `test_internal_and_test_users` |
| Dropped client purchase event | About 10 percent of `credits_purchased` events never arrive; the ledger is the truth | `test_dropped_client_purchase_event` |
| Refunded first top-up | About 8 percent of top-ups refunded in full within 14 days; some buyers buy again | `test_refunded_first_topup` |

Also simulated, as a real feature rather than a problem: **invited teammates.** About 80 percent of invites from a team's creator bring a member into the same team. More teams then get 1 to 4 members (weights 60/25/10/5) until 150 teams, about a fifth, have more than one person: an assumed share, since Hops' team sizes are unknown. Each extra invite is placed on a moment when the creator was already active, so no creator's weekly activity or week-4 retention moves, and team size does not depend on channel. Members have their own device and arrive on an `/invite` link tagged `utm_source=hops`, `utm_medium=invite`, so their channel is `invite`. Members use the team's shared credits; if they would run it dry, a paying team tops up again. They are invited signups, never paid: the team's payment is counted once, for its creator. Test: `test_invited_members`.

Skipped on purpose (named in the plan as production concerns, not demoed): clock skew, late events, bots, event renames, shared devices, email casing, CDC updates and deletes, non-USD, credit expiry, CRM and enterprise deals. See decision 0026.

## The answer key (`expected/`)

| File | Contents |
|---|---|
| `user_truth.csv` | One row per user: signup, internal flag, `is_team_creator` (team-creator or invited signup), first-touch channel, first key action, first qualifying top-up, funnel stage, week-4 retained, bookings and usage revenue in the first 30 days. Every aggregate below is a sum of this file |
| `wau.csv`, `wau_by_channel.csv` | Weekly active users (meaningful events, non-internal), plus broad WAU (any non-lifecycle event) |
| `signup_funnel.csv` | Per signup week: team-creator signups, invited signups, then for team-creator signups: key action within 14 days, paid in order, paid out of order, `is_cohort_complete` |
| `retention_by_channel.csv` | Per signup week and channel, team-creator signups only (invited signups, channel `invite`, are left out): signups, retained in days 22 to 28, paid within 30 days, bookings, usage revenue, `is_small_cell` (under 20) |
| `identity_map.csv`, `anonymous_page_owner.csv` | Which anonymous ids belong to which user; the true owner of every pre-signup page view |
| `event_gaps.csv` | Per event: true count, delivered distinct, duplicate rows |

Definitions the key uses (the dbt models must match them):

- **Active:** at least one meaningful event in the ISO week (Monday to Sunday, UTC), by a non-internal user.
- **Key action:** first `agent_run` or `skill_run`, within 14 days of signup.
- **Paid:** credited to the team creator only, once per team. The team has a successful top-up not refunded in full within 14 days of purchase, made within 30 days of signup. If the top-up came before the key action (or there was no key action in 14 days) the user is `paid_out_of_order`.
- **Retained in week 4:** a meaningful event 22 to 28 days after signup (day 0 is the signup time).
- **Channel:** `classify_touch` on the user's earliest page view over all their devices: UTM rule, then referrer domain, else direct. Invite links are tagged `utm_medium=invite`, so invited signups get `invite`.
- **Usage revenue:** credits consumed in the first 30 days times the price paid per credit, oldest credits first, free credits at $0, fully refunded top-ups at $0. **Bookings:** cash from top-ups in the first 30 days, net of refunds.
- **Cohorts** are complete when 30 days have passed since the end of the signup week (cutoff is 2026-04-27).
- Event times stay at least 30 seconds away from day boundaries, so delivery jitter cannot flip a day or week.
