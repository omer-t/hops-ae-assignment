# 0015: Every decision shows the best choice under other assumptions

- **Status:** Accepted
- **Date:** 2026-12-14
- **Plan section:** [2. Assumptions](../plan.md#2-assumptions-to-state-in-the-hand-in), [14. If our assumptions are wrong](../plan.md#14-if-our-assumptions-are-wrong)

## Context

Most decisions rest on assumptions about Hops that we can't check (A1 to A7). The brief says the interviewers will challenge assumptions and change requirements during the discussion. A decision presented without its alternatives looks brittle the moment an assumption is challenged.

## Options considered

| Option | For | Against |
|---|---|---|
| State assumptions once, decide, move on | Short | Each challenge in the interview needs an answer made up on the spot |
| **Each decision lists the alternative assumptions that matter and the best choice under each; the final document highlights them** | Changes in requirements are already answered; shows we understand why, not just what | Longer documents |

## Decision

Every decision record ends with an "If our assumptions are wrong" table: the alternative assumption, the best choice then, and why. The plan, and later the README, carry a highlighted summary of these, so a reader sees which choices are firm and which depend on facts we don't have.

## Why

- It turns "what if X?" questions into prepared answers.
- It separates what we believe from what we assumed, which is what the interviewers say they will test.

## What we give up

Length. We keep each table to the assumptions that would actually change the choice.

## Likely challenges and our answers

- **"So which one would you actually do?"** The recommended choice under our stated assumptions, every time. The tables say what would move us, and the pre-commitment checks (plan section 9) say how we would find out.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| The interviewers prefer one firm answer with no hedging | Keep the tables in the decision records, and lead the README with the recommendation only | The alternatives stay available without diluting the pitch |
