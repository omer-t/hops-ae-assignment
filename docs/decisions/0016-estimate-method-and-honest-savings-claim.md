# 0016: Estimate from list prices and stated inputs; do not claim a saving we cannot show

- **Status:** Proposed
- **Date:** 2026-12-14
- **Plan section:** [10. Estimates](../plan.md#10-estimates-method-shown-real-numbers-to-be-verified); full working in [estimates.md](../estimates.md)

## Context

The brief says "use estimates where information is missing and show how you arrived at them". We do not know Hops' event volume, Amplitude contract or loaded engineering cost. The brief's problem statement says Amplitude is "expensive", but we cannot see the bill (A5, A6).

## Options considered

| Option | For | Against |
|---|---|---|
| Quote vendor list prices only | Simple, citable | Ignores people cost, which dominates at this size |
| **Bottom-up from stated inputs (users, events, bytes), public list prices, plus people cost, with a flip table** | Every number can be changed in the interview; honest about what is unknown | Longer to write; some lines stay unpriced (ELT, BI) |
| Claim a large saving | Persuasive | Not supported: at 30M events on Amplitude Plus list price the totals are about break-even |

## Decision

Estimate volume, warehouse cost, people and Amplitude cost with inputs listed. State plainly that at our assumed volume cost is roughly break-even against Amplitude Plus list price and the case rests on flexibility and agent access. List what flips it, and list the unpriced lines as gaps.

## Why

- An interviewer will change an input; a model with visible inputs survives that, a single figure does not.
- People cost ($30k a year upkeep) is far larger than warehouse cost (about $0.3k a year). Leaving it out would flatter the design.
- Credibility: saying "this is not mainly a cost play at our volume" is stronger than a number that collapses on the first question.

## What we give up

A simple "saves X%" headline. Also, list prices read from cached page copies; Hops' real prices will differ.

## Likely challenges and our answers

- **"The brief says Amplitude is expensive; where is the saving?"** It depends on the contract. Plus list price at 30M events is about $29k a year; Growth or Enterprise is higher but not public. Below about $25k the cost case is negative, above about $60k it is strong ([estimates section 5](../estimates.md#5-does-it-save-money-an-honest-answer)). Question 6 asks for the contract.
- **"Why is your Amplitude number an interpolation?"** The public calculator gives three points ($720 at 10M, $5,865 at 70M); 30M sits between and the curve is not linear. We label it rough.
- **"Why $3,000 an engineer-week?"** An assumed $150k loaded annual cost; the table lets you substitute.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Amplitude is on Growth or Enterprise, above about $60k a year | Lead the pitch with cost and payback | Savings cover year-1 build cost |
| Hops is under 10M events a month (A5) | Argue for flexibility only; consider PostHog Cloud or Amplitude Free | Platform cost is tiny either way, people cost dominates |
| Hops already has a warehouse and a data person (A6) | Count only the marginal upkeep (about 0.1 FTE) | People cost mostly sunk |
| Loaded engineer cost is far lower or higher | Rerun the table | Input changes, method does not |
