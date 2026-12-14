# 0011: Synthetic data with planted messy cases and an answer key

- **Status:** Proposed
- **Date:** 2026-12-14
- **Plan section:** [7.2 Synthetic data](../plan.md#72-synthetic-data)

## Context

There is no real data. The brief asks how we would check the numbers are right. Synthetic data is only convincing if it contains the problems real data has.

## Options considered

| Option | For | Against |
|---|---|---|
| Clean random data | Quick | Proves nothing about handling real problems |
| A public sample dataset | Real-looking | Wrong shape (not RudderStack); no billing/CRM join; no known truth |
| **Our own generator in RudderStack's schema, with planted messy cases and an answer key of true values** | Tests prove the models recover the truth through the mess | More work; the mess is only what we thought of |

## Decision

A Python generator with a fixed seed writes RudderStack-shaped events, app, billing and CRM tables. It plants duplicates, clock skew, late events, multi-device and shared-device users, internal users, bots, a renamed event, dropped client events, email casing and billing edge cases. It also writes the true metric values from the clean truth. dbt tests compare model output to that answer key.

## Why

- It turns "how do you know it's right?" into a passing test.
- Matching RudderStack's real schema means the staging models are the ones we'd use in production.
- Each planted case maps to one rule and one test, which gives us a clear story in the interview.

## What we give up

Real-data surprises we didn't think of. The answer key only proves we handle the cases we planted. Real validation happens in the parallel run with Amplitude (plan section 9).

## Likely challenges and our answers

- **"You wrote both the data and the models, so of course they agree."** The answer key is computed from the clean truth before noise is added, and the models only see the noisy data. Still, it can't catch problems we didn't imagine, which is why the parallel run exists.
- **"What messy case did you leave out?"** We should name a few (for example account merges, timezone-shifted cohorts) rather than claim completeness.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| A real data sample from Hops is available | Validate on the real sample, keep the generator for tests of edge cases | Real data has surprises we can't plant |
| Interviewers care more about speed than rigour | Same generator, fewer planted cases (duplicates, identity, rename) | The answer-key method is the point, not the count |
