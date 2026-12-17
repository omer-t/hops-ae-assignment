# 0010: Third metric is week-4 retention and revenue by acquisition channel

- **Status:** Accepted
- **Date:** 2026-12-14
- **See:** [README: the three metrics](../../README.md#the-three-metrics)

## Context

The brief lets us choose the third metric. It should show what the new architecture makes possible and Amplitude makes hard.

## Options considered

| Option | For | Against |
|---|---|---|
| Feature adoption | Simple | Amplitude already does it well; shows nothing new |
| Net revenue retention | Important to finance | Mostly billing data; little product data involved |
| Account health score | Useful for GTM | Weights are arbitrary and hard to defend |
| **Week-4 retention and revenue by acquisition channel** | Needs pre-signup attribution (identity), activity (events), revenue (billing) and lead source (CRM) in one answer; a real GTM question | Attribution rules are debatable |

## Decision

Per signup cohort and channel: team-creator signups, share active in days 22 to 28 after signup, share whose team paid, and usage revenue per signup in the first 30 days (credits consumed × price per credit, free credits at $0; see 0020). Channel comes from the user's earliest page view over all their stitched devices, classified by the `channel_mapping` seed: a UTM rule first, then the referrer domain (organic search), else direct (in production, fall back to the CRM lead source before direct). Invite links are tagged, so invited signups get the channel `invite`; they came from a teammate, not marketing, so this metric leaves them out. Cells under 20 users are flagged.

## Why

- It uses every data source and every hard part of the design in one number, so it is the best demo of the architecture.
- It answers "which channels bring users who stay and spend?", which GTM can act on.
- First touch is the simplest attribution model that is easy to explain.

## What we give up

Multi-touch attribution. First touch over-credits awareness channels.

## Likely challenges and our answers

- **"Why first touch?"** For the prototype: it's simple, easy to test, and the question is about acquisition. The right attribution model for Hops is a discussion of its own. Last touch or multi-touch are alternative models on the same data; we'd show the counts falling to each fallback so people see how much rests on the rule.
- **"Why days 22 to 28?"** It's the fourth week after signup, using the same definition of active as WAU, so the two metrics agree.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| GTM already uses an attribution model | Use their model | Comparability with existing reports |
| Sales-led acquisition | Retention and revenue by CRM lead source and segment | UTMs don't capture outbound deals |
| Retention is already well tracked and the pain is revenue | Net revenue retention by plan and signup cohort | Answers the open question |
| No UTM tagging discipline | Channel from CRM lead source only, plus a fix-tagging recommendation | First touch would be mostly "unknown" |
| Suspicious usage (free-credit farming across many teams) is the bigger business problem | Free-credit abuse rate: teams sharing devices, payment fingerprints or email domains that each burn the free grant and never pay | The role lists suspicious-usage investigations; it reuses the identity graph |
