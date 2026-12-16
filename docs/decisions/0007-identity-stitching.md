# 0007: Own identity stitching in dbt with explicit rules

- **Status:** Accepted (built in `dbt/models/intermediate/int_identity_map.sql`)
- **Date:** 2026-12-14
- **See:** [7. Planted problems](../plan.md#7-planted-problems-built-and-described), [README: the three metrics](../../README.md#the-three-metrics)

## Context

The brief asks how we match anonymous and signed-in users. Channel attribution depends on it: it needs a person's anonymous pre-signup visits. For WAU it is a safeguard for events that arrive without a user id; in the test data every product event already carries one, so removing the matching changes WAU by nothing and breaks the channel of 1,214 users.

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

## Why

- Each rule fits in a sentence, so we can defend it and test it with planted cases.
- Not chaining through shared devices avoids the worst error (merging two people into one), at the cost of rare misses.

## What we give up

Account merges (one person with two `user_id`s) are not handled. They would need a merge table from the app.

## Likely challenges and our answers

- **"What if someone uses a shared laptop at a library?"** Rule 3 gives the device's anonymous rows to the first user and flags it; rows sent while signed in keep their own user. We don't merge the two users.
- **"Is `arg_min(user_id, seen_at)` right?"** Yes: it returns the user from the row with the earliest `seen_at`, so the first user ever seen on a device owns it (rule 3). It only decides anything when one device shows two users. Two users at the exact same moment would be a tie; adding `user_id` as a tie-breaker fixes it. BigQuery calls the same function `min_by`.
- **"Isn't the anonymous id per session?"** Not in RudderStack: it lives in a browser cookie and survives across visits, and sessions have their own id. So it means one browser or one app install. One person can have several, and the identity map joins them once each has logged in.
- **"How do you know it's right?"** The generator plants multi-device and pre-signup cases (53 users have two devices), and tests compare the stitched results with the answer key on all 844 devices. The shared-device rule is written and the device is flagged, but the test data has no shared device, so that rule is not exercised. In production, compare our user counts with Amplitude's during the parallel run (check 3).
- **"What about users who clear cookies?"** They get a new `anonymous_id`, which joins the same user at their next identify. Anonymous visits before that identify are attributed if the identify happens on that device.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| The app lets users merge accounts or reuse a user_id after an email change (question 7) | Add a merge table from the app and apply it before stitching | The app knows merges; we can't infer them safely |
| Hops already relies on RudderStack Profiles | Use Profiles and compare it with our rules in the parallel run | Reuse, with a check |
| Many shared devices (B2C, kiosks, families) | Stitch only after identify, never backfill anonymous events | Backfilling would misattribute too often |
| Mostly logged-in usage with little anonymous traffic | Skip stitching for metrics, keep it only for attribution | Less logic for almost the same numbers |
