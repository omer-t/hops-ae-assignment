# 0026: The generator simulates a clean world, derives the answer key from it, then plants a short list of problems

- **Status:** Accepted (refines [0011](0011-synthetic-data-with-answer-key.md))
- **Date:** 2026-12-14
- **Plan section:** [7.2 Synthetic data](../plan.md#72-synthetic-data)

## Context

0011 chose synthetic data with an answer key. The person then asked us to keep scope small: limited budget, limited time to build, limited time to learn the details, limited tester attention (see [0024](0024-scope-build-core-describe-rest.md)). The plan now lists six planted problems and names the rest as production concerns. Hops charges by prepaid credit (assumption A1, [0020](0020-metrics-for-credit-pricing.md)), so billing is a credit ledger, not subscriptions.

## Options considered

| Option | For | Against |
|---|---|---|
| Every messy case in the first plan table (13 of them) | Looks thorough | More code to read, more to explain, more to defend; the dbt thread would carry all of it too |
| Faker or a data-generation library | Less hand-written code | Does not give RudderStack's schema, a credit ledger or an answer key; adds a dependency |
| **One short module with six planted problems, billing as a credit ledger, one table per RudderStack type** | About 400 lines, readable in one sitting; each problem has one rule and one test | The mess is only what we planted; the rest is described, not shown |

## Decision

`generator/generate.py` simulates a clean world, derives the answer key from it, then wraps the rows in RudderStack envelopes and plants six problems: duplicate delivery, anonymous browsing then identify, one user on two devices, internal and test users, a dropped `credits_purchased` event (about 10 percent), and a refunded first top-up. Billing is a credit ledger (free grant, purchase, consumption, refund) plus a purchases table. One user per team. USD only. Channel comes from UTM and referrer on pre-signup page views only. The shared definitions (event catalog, channel rules) live in `generator/reference/*.csv`, which dbt copies as seeds.

**Answer key:** `expected/user_truth.csv` has one row per user and every total is a sum of it, so a failing dbt test can be diffed by user. A pytest recomputes weekly WAU and the paid count from the noisy raw tables with independent SQL and requires an exact match, which proves the key is reachable. Event times stay at least 30 seconds from day boundaries so delivery jitter cannot flip a day or week.

## Why

- Each planted problem is a sentence in the interview and a test in the repo. Thirteen would dilute that.
- The ledger drives behaviour: AI actions burn credits, a team that runs out pays or stops. This gives a realistic funnel (key action, then wall, then top-up) without a billing simulator.
- Reference CSVs mean the key and the dbt models cannot drift apart on what "meaningful" or "paid search" mean.

## What we give up

- Clock skew, late events, bots, renames, shared devices, email casing, CDC changes, non-USD, expiry and enterprise deals are not demonstrated. The plan names how production handles each.
- One table for all events instead of per-event tables: staging models that read `tracks` only are what we would write anyway.
- No invited teammates, so "paid" at team level and user level coincide in the demo. The rule is still written at team level.
- Volumes are smaller than the plan's first draft: about 3,000 visitors and 780 signups, so many week-and-channel cells are under 20 and flagged.

## Likely challenges and our answers

- **"You left out the cases that hurt most (clock skew, late data)."** Yes, on purpose, to keep the demo explainable. Both are one staging rule each (RudderStack's own timestamp formula; a lookback window), listed in the plan as production work. If asked live, adding either is under 20 lines in `raw_tables()` plus a test.
- **"Why are your cells so small?"** Volume was cut for speed and readability. The `small_cell` flag is the feature: the agent must not over-read them. Raising `N_VISITORS` is one constant.
- **"You wrote the data, the key and the models. Of course they agree."** The key comes from the clean world before noise and the models only see raw tables; the recoverability test shows the noise does not break the key. It cannot catch a misread business rule, which is what the written definitions and the parallel run (plan section 9) are for.
- **"Why no CRM?"** Channel comes from UTM on page views and "paid" from the ledger, so nothing in the three metrics needs it. Enterprise deals and lead-source fallback are described in 0020 as the sales-led variant.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Interviewers want to see robustness to messy data (more than speed) | Add clock skew, late events and a rename (about 60 lines, three tests) | These are the three cases a data engineer asks about first |
| Most revenue is sales-led (see [0020](0020-metrics-for-credit-pricing.md)) | Add `crm.deals` and a fallback channel from CRM lead source | Paid and channel would then depend on the CRM |
| Real Hops data is available | Sample it, compare with a trusted reference report, keep the key for edge cases | Real data has the surprises we cannot plant |
| Teams usually have many members | Add invited teammates | Team-level paid and revenue then differ from user-level |
