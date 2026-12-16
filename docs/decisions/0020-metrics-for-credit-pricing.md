# 0020: Metrics follow Hops' credit pricing and team accounts

- **Status:** Accepted
- **Date:** 2026-12-14
- **See:** [README: the three metrics](../../README.md#the-three-metrics); context in [context.md](../context.md)

## Context

We assumed seats with a trial, then a subscription. Hops actually charges per use: every team gets 5,000 free credits, buys prepaid top-ups (20,000 credits for $20) into a shared team balance, credits expire after 12 months, and chat and documents are free while AI work uses credits. Enterprise customers sign sales-led contracts. The role asks for MRR and churn on top of this.

## Options considered

| Topic | Options | Chosen |
|---|---|---|
| "Paid" | First credit consumption past the free grant; first top-up purchase; enterprise contract | **First top-up purchase (net of a full refund within 14 days), or CRM closed-won for enterprise, whichever comes first** |
| Paying unit | User; team | **Team**, since the balance is shared. Two kinds of signup: a team-creator signup starts a new team (`role = 'owner'` in the app); an invited signup joins an existing team. Both are reported. The funnel follows team-creator signups (the brief asks for signup), with "paid" and revenue credited once per team, to its creator |
| Revenue | Cash from top-ups; credits consumed valued at purchase price; enterprise contract value | **Report two numbers: bookings (cash in) and usage revenue (credits consumed × price paid per credit, free credits at $0)**. Enterprise contract value is added as monthly contract value |
| "MRR" | Bookings per month; usage revenue per month; trailing 3-month average | **Usage revenue per month, plus enterprise monthly contract value**. Bookings shown beside it |
| Active | Any meaningful action; AI actions only | **Meaningful collaboration or AI action** (message sent, doc edited, agent run, skill run, teammate invited), with "AI-active" as a breakdown (described, not built) |

## Decision

- **Funnel:** team-creator signup (from the app users table; invited signups are counted beside it, not in the conversion base) → first key action (first agent or skill run, within 14 days) → paid (team's first top-up purchase not fully refunded within 14 days, or enterprise closed-won, within 30 days).
- **Revenue in metric 3 and MRR:** usage revenue per month (credits consumed × the price paid for those credits, oldest credits consumed first, free credits worth $0), plus enterprise contract value per month. Bookings reported beside it.
- **Churn (for the role's MRR/churn question):** a paying team with no credit consumption for 60 days, or whose balance expired unused.
- **WAU:** the rule in 0008, with the allowlist above. The AI-active breakdown is described, not built.

**In the prototype** (`int_consumption_valued`): each team's credits form one queue. The free grant and each top-up cover a range of it in purchase order, each consumption takes the next range in time order, and the overlap of the two ranges is the credits it used from that lot, valued at the lot's price. Plain window sums, no loops. Example: 5,000 free credits, then a $20 top-up of 20,000. A first use of 4,000 credits is all free, so $0. A second use of 3,000 takes the last 1,000 free credits and 2,000 paid ones at $0.001, so $2. Enterprise deals and churn are described, not built ([0024](0024-scope-build-core-describe-rest.md)).

## Why

- Bookings swing with top-up timing (one $200 top-up can last months), so they are a poor monthly measure of the business. Credits consumed track value delivered and match how usage-based companies usually report revenue.
- Free credits at $0 keep revenue honest: heavy free usage is engagement, not revenue.
- The team is the unit that pays, so revenue and churn are team-level; the user funnel still answers the brief's question.
- AI actions are the paid product, so splitting AI-active from collaboration-active shows whether free usage leads to paid usage.

## What we give up

- Simplicity: two revenue numbers instead of one. We must explain which to use for what.
- Accuracy of "oldest credits first": if Hops spends credits in another order, usage revenue shifts slightly.

## Likely challenges and our answers

- **"Why isn't MRR just the top-ups this month?"** Because a team that tops up $200 in January and uses it until June would show as churned from February. Consumption reflects ongoing use.
- **"Is this how finance recognises revenue?"** Probably close, but finance owns that. We'd confirm and align (new question 1 in context.md).
- **"What about breakage, credits that expire unused?"** Recognised as a separate line when they expire; they are not usage revenue. Expiry also feeds the churn rule.
- **"An invited teammate joins a team that already paid. Do they count as converted?"** They are a signup, an invited one, but not a conversion. Paying and revenue are credited once, to the team's creator, and a dbt test fails if two users of one team are marked paid. Mixing both kinds of signup gives 63 of 614 (10.3%) instead of 41 of 503 (8.2%): invited signups add to the base and their team's payment is counted again. A golden question pins this trap.
- **"Aren't invited signups still worth counting?"** Yes: the funnel table reports them per week (`invited_signups`), they count in WAU, and their channel is `invite`, so invites show up as a growth source. They are just not new paying teams, so they stay out of the conversion base.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Finance defines MRR as bookings | Report bookings as MRR, keep usage revenue as a health metric | Match the company's definition |
| Most revenue is enterprise contracts | Contract MRR from CRM/billing as the headline; usage as an expansion signal | Revenue follows contracts |
| Credits are spent newest first, or per teammate | Change the consumption rule in one model | One place to change |
| Users pay individually, not as a team | User-level paid and revenue | Unit follows who pays |
| Hops wants a conversion rate for invited signups too | A separate invited funnel (invite → active → team paid), never mixed into team-creator conversion | Answers the question without double-counting payment |
