# 0009: Funnel uses the app database for signups and billing for paid

- **Status:** Superseded by [0020](0020-metrics-for-credit-pricing.md): Hops uses prepaid credits, not subscriptions. The source-of-truth principle still holds
- **Date:** 2026-12-14
- **Plan section:** [7.3 Metric 2: Funnel](../plan.md#metric-2-funnel-signup--first-key-action--paid)

## Context

The funnel is signup, then first key action, then paid. Each step could come from client events or from operational systems. Client events can be dropped (ad blockers, network) or duplicated.

## Options considered

| Option | For | Against |
|---|---|---|
| All steps from client events (as in Amplitude) | One source | Ad blockers drop events; a "Subscription Started" event is not proof of payment |
| **Signup from `app.users`, key action from events, paid from billing** | Each step from its source of truth | Needs the joins Amplitude can't do; that is the point |

## Decision

- **Signup:** the user's row in `app.users`.
- **First key action:** the first allowlisted key event within 14 days of signup.
- **Paid:** the first invoice with status paid, amount above zero and not fully refunded within 14 days, on the user's workspace, within 30 days of signup.
- Strict order; users who pay before the key action are flagged and reported separately.
- Cohorts by signup week; cohorts younger than 30 days are marked incomplete.

## Why

- Money questions should be answered from billing, and "who signed up" from the app. Events are good for behaviour, not for records.
- This shows the brief's core benefit: joining product data with operational data.
- Incomplete-cohort marking stops the common mistake of reading recent cohorts as low conversion.

## What we give up

Simplicity: three sources and two time windows. The windows (14 and 30 days) are judgement calls.

## Likely challenges and our answers

- **"Why 14 and 30 days?"** Defaults for a self-serve product with a 14-day trial (assumption A1). They're parameters; the real values should match Hops' trial length.
- **"What about a workspace where a colleague pays?"** Paid is at workspace level, so the signup user counts as converted if their workspace pays. We'd state this, and could show a user-level variant.
- **"How do you check it?"** Answer-key test; steps never increase down the funnel; paid count reconciles exactly to billing.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Sales-led motion where deals close outside self-serve | Paid from CRM closed-won, matched to the workspace | Billing may lag or not exist per user |
| No free trial, pay at signup | Funnel becomes visit, signup and paid, then key action | Order of steps changes |
| Trial length differs from 14 days | Windows set to the real trial length | Windows must match the product |
| Client events are reliable (server-side tracking, no ad blockers) | Events can be used for every step, with billing as a check | Fewer joins |
