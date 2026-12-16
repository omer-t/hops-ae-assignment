# 0008: "Active" means a meaningful product action, in ISO weeks (UTC)

- **Status:** Accepted
- **Date:** 2026-12-14
- **See:** [README: the three metrics](../../README.md#the-three-metrics)

## Context

WAU is only useful if "active" means using the product. This is a product decision Hops owns (question 3), but we must pick a default.

## Options considered

| Option | For | Against |
|---|---|---|
| Any event, including page views and logins | Simple; matches many tools' defaults | Counts people who opened the app and left; inflated by auto-fired events |
| **An allowlist of meaningful events (create, edit, share, invite...)** | Measures real use; the list is visible and editable | Needs maintenance as features change |
| A minimum number of actions per week | Stricter | Arbitrary threshold; hard to explain |

## Decision

A user is active in a week if they perform at least one event flagged `is_meaningful` in the `event_catalog` seed (shared with the generator) in that ISO week: collaboration actions (message sent, doc edited, teammate invited) or AI actions (agent run, skill run), Monday to Sunday, UTC. An "AI-active" breakdown is the natural next column; it is described, not built in `metric_wau`. Internal users, test workspaces, bots and anonymous-only visitors are excluded. We also publish a "broad WAU" (any non-lifecycle event, so logins and app opens count) so the difference is visible.

## Why

- It measures what product and GTM care about: people getting value.
- The allowlist is a reviewed file, not hidden logic, so changing the definition is explicit.
- Publishing both numbers pre-empts "why is your WAU lower than Amplitude's?".

## What we give up

Direct comparability with Amplitude's default active-user count. The parallel run explains the gap with named rules.

## Likely challenges and our answers

- **"Why UTC?"** It's one small change in three models (in production I would wrap it in a macro, a reusable snippet of SQL). For a company whose users are mostly in one region, local time is better; we'd ask (assumption A7).
- **"A new feature launches and its events aren't in the list."** The daily new-event-name report ([operations.md](../operations.md#2-schema-and-event-changes)) flags it, and adding a line to the seed is the fix.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Hops already has a definition of active that teams use (question 3) | Use theirs | Agreement beats a better definition nobody uses |
| A product where opening the app is the value (a dashboard people check) | Any identified session counts as active | Viewing is the use |
| Users mostly in one region (A7) | Weeks in that local time zone | Weeks match how people work |
| Activity is about accounts, not people (B2B buying decisions) | Add weekly active accounts alongside WAU | Revenue follows accounts |
