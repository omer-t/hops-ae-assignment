# 0007: Own identity stitching in dbt with explicit rules

- **Status:** Accepted (built in `dbt/models/intermediate/int_identity_map.sql`)
- **Date:** 2026-12-14
- **See:** [7. Planted problems](../plan.md#7-planted-problems-built-and-described), [README: the three metrics](../../README.md#the-three-metrics)

## Context

The brief asks how we match anonymous and signed-in users. Channel attribution depends on it: it needs a person's anonymous pre-signup visits. For WAU it is a safeguard for events that arrive without a user id; in the test data every product event already carries one, so removing the matching changes WAU by nothing and gives 835 of 1,019 users the wrong channel (607 team creators and all 228 invited signups).

An `anonymous_id` is one browser or app install: RudderStack keeps it in a cookie (`rl_anonymous_id`) across visits, and sessions have their own id. It changes with another browser, a private window or cleared cookies, and logging out keeps it unless the app replaces it. "Device" below is short for it.

## Options considered

| Option | For | Against |
|---|---|---|
| Count `user_id` only, ignore anonymous events | Trivial | Loses pre-signup attribution; undercounts activity before identify |
| Full identity graph (connected components across all ids) | Handles any merge | Can chain unrelated people together through a shared device; hard to explain |
| **Simple mapping: each `anonymous_id` maps to a `user_id` from identify calls and events carrying both, with a rule for shared devices** | Easy to explain and test; correct for the common cases | Not perfect for rare cases (merging two real accounts) |
| RudderStack Profiles | Built in | See decision 0003 |

## Decision

Build `int_identity_map` mapping each `anonymous_id` to one canonical `user_id`:

1. Pairs come from `identifies` and from any event or page view with both ids.
2. An `anonymous_id` seen with one user maps to that user, including its events before the identify (this gives pre-signup attribution).
3. An `anonymous_id` seen with several users (a shared device): its anonymous rows go to the first user and the device is flagged (`is_shared_device`). Rows sent while signed in keep their own `user_id`, so only anonymous browsing is at stake. (The synthetic data has no shared devices; this is the described rule, not a demonstrated one.)
4. Anonymous ids never identified stay anonymous: counted as visitors, never as users.
5. `user_id` from the app database is canonical. We don't chain users together through anonymous ids.

## Identity in real life: what goes wrong and what we do

Matching people is one of the main things Amplitude does for Hops behind the scenes. Replacing it means owning these problems. The rules above are the base; this is the list of messy cases and the answer to each. *Built* means the prototype has data and a test for it.

| What goes wrong | Effect | What we do | Status |
|---|---|---|---|
| Someone browses anonymously, signs up days later | Pre-signup visits and their channel are lost | Rule 2 credits the device's earlier rows to the user | Built (every page view's owner is tested) |
| One person, several browsers or devices (phone, laptop, app) | Counted as several people before login | Each device maps to the user once it logs in; 53 users in the data have two | Built |
| The device signs in weeks later, after earlier data was processed | Old anonymous events keep no user | The incremental `fct_events` reprocesses that device's events when it is first identified ([0030](0030-incremental-event-models.md)) | Built (`make incremental`) |
| Cookies cleared, private window, Safari's seven-day cap on script cookies | A new anonymous id, so the link to earlier visits breaks | Nothing recovers the lost link; the next login joins the new id. Ask whether Hops uses RudderStack's server-side cookies, which last longer | Described |
| Marketing site and app on different domains | Two anonymous ids for one visit | Share the cookie across subdomains, or pass the id in the link | Described; a question for Hops |
| Two people on one browser; logout keeps the anonymous id | Second person's anonymous browsing could go to the first | Rule 3: the first user owns it, the device is flagged, users are never merged. Ask whether the app replaces the id at logout | Rule written; not in the test data |
| One person, two accounts (work and personal), or an account merge | Counted as two users, or one user split | Two accounts stay two users by design. Merges need a merge table from the app | Described (question 7) |
| `user_id` changes (email change, re-signup) | History splits | The app's `user_id` is canonical; ask whether it can change | Described (question 7) |
| Bots and crawlers | Most browse without signing up: many anonymous ids. Some do sign up, for example to grab free credits | Anonymous ones never become users (rule 4), so the three metrics never see them. Bots that sign up are flagged in `dim_users` and left out, like internal and test accounts, on signals such as bursts of events no person could make, throwaway email domains and no real use after signup | Described, not in test data |
| A device is identified after a channel was already reported | Last month's channel numbers shift | Cohorts are flagged until complete; a cohort's numbers are final only once complete | Built (completeness flag) |
| A user is deleted (GDPR) | Their anonymous history must go too | The identity map finds every device of the user, so all their rows are removed ([0021](other.md#0021-cdc-for-app-data)) | Described |
| Amplitude merged people differently | Our user counts differ from the old charts | The parallel run compares counts (check 3) and each gap must be explained by a rule | Described |

## Why

- Each rule fits in a sentence, so we can defend it and test it with planted cases.
- Not chaining through shared devices avoids the worst error (merging two people into one), at the cost of rare misses.

## What we give up

Account merges (one person with two `user_id`s) are not handled. They would need a merge table from the app.

## Likely challenges and our answers

- **"What if someone uses a shared laptop at a library?"** Rule 3 gives the device's anonymous rows to the first user and flags it; rows sent while signed in keep their own user. We don't merge the two users.
- **"Is `arg_min(user_id, seen_at)` right?"** Yes: it returns the user from the row with the earliest `seen_at`, so the first user ever seen on a device owns it (rule 3). It only decides anything when one device shows two users. Two users at the exact same moment would be a tie; adding `user_id` as a tie-breaker fixes it. BigQuery calls the same function `min_by`.
- **"Isn't the anonymous id per session?"** Not in RudderStack: it lives in a browser cookie and survives across visits, and sessions have their own id. So it means one browser or one app install. One person can have several, and the identity map joins them once each has logged in.
- **"How do you know it's right?"** The generator plants multi-device and pre-signup cases (53 users have two devices), and tests compare the stitched results with the answer key on all 1,072 devices. The shared-device rule is written and the device is flagged, but the test data has no shared device, so that rule is not exercised. In production, compare our user counts with Amplitude's during the parallel run (check 3).
- **"Isn't identity the hardest part of replacing Amplitude?"** Yes, and it is why identity is our own SQL with written rules and tests, not a black box. The table above is the list of what goes wrong; the parallel run (check 3) is where real data proves it.
- **"What about users who clear cookies?"** They get a new `anonymous_id`, which joins the same user at their next identify. Anonymous visits before that identify are attributed if the identify happens on that device.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| The app lets users merge accounts or reuse a user_id after an email change (question 7) | Add a merge table from the app and apply it before stitching | The app knows merges; we can't infer them safely |
| Hops already relies on RudderStack Profiles | Use Profiles and compare it with our rules in the parallel run | Reuse, with a check |
| Many shared devices (B2C, kiosks, families) | Stitch only after identify, never backfill anonymous events | Backfilling would misattribute too often |
| Mostly logged-in usage with little anonymous traffic | Skip stitching for metrics, keep it only for attribution | Less logic for almost the same numbers |
