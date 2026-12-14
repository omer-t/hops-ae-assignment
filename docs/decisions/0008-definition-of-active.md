# 0008: "Active" means a meaningful product action, in ISO weeks (UTC)

- **Status:** Proposed
- **Date:** 2026-12-14
- **Plan section:** [7.3 Metric 1: WAU](../plan.md#metric-1-weekly-active-users-wau)

## Context

WAU is only useful if "active" means using the product. This is a product decision Hops owns (question 3), but we must pick a default.

## Options considered

| Option | For | Against |
|---|---|---|
| Any event, including page views and logins | Simple; matches many tools' defaults | Counts people who opened the app and left; inflated by auto-fired events |
| **An allowlist of meaningful events (create, edit, share, invite...)** | Measures real use; the list is visible and editable | Needs maintenance as features change |
| A minimum number of actions per week | Stricter | Arbitrary threshold; hard to explain |

## Decision

A user is active in a week if they perform at least one event from the `meaningful_events` seed list in that ISO week (Monday to Sunday, UTC). Internal users, test workspaces, bots and anonymous-only visitors are excluded. We also publish a "broad WAU" (any identified event) so the difference is visible.

## Why

- It measures what product and GTM care about: people getting value.
- The allowlist is a reviewed file, not hidden logic, so changing the definition is explicit.
- Publishing both numbers pre-empts "why is your WAU lower than Amplitude's?".

## What we give up

Direct comparability with Amplitude's default active-user count. The parallel run explains the gap with named rules.

## Likely challenges and our answers

- **"Why UTC?"** It's a single macro to change. For a company whose users are mostly in one region, local time is better; we'd ask (assumption A7).
- **"A new feature launches and its events aren't in the list."** The daily new-event-name report (plan section 8) flags it, and adding a line to the seed is the fix.

## What would change our mind

Hops having an existing definition of active that teams already use.
