# 0001: How we make decisions (Ponytail principles)

- **Status:** Accepted
- **Date:** 2026-12-14
- **Plan section:** [Intro](../plan.md), [11. What we deliberately skip](../plan.md#11-what-we-deliberately-skip)

## Context

The brief asks for a design we can defend under challenge, and for a prototype. A large design gives interviewers more to attack and us more to explain. We need one rule that decides "build it or not" so every choice is consistent.

## Options considered

| Option | For | Against |
|---|---|---|
| Show breadth: include every component a mature data platform has | Looks thorough | Each extra piece must be defended; many would be unjustified at the assumed scale |
| Ponytail principles: the smallest thing that fully solves the brief, reuse before building, never cut validation, security or tests | Every component has a reason; omissions are named | Can look thin if the omissions are not explained |

## Decision

Follow the [Ponytail](https://github.com/DietrichGebert/ponytail) ladder for every component: does it need to exist, does it already exist (RudderStack, an existing warehouse), is there a standard tool, only then build the minimum. Never cut data validation, PII protection or tests. Name what we skip and why.

## Why

- The interview rewards understanding and defending choices. A small design is fully understandable.
- "We skipped X because Y; we add it when Z" is a stronger answer than defending X.
- Data correctness and sensitive data are where cutting corners costs most, so they are explicitly protected from the rule.

## What we give up

A design that looks less like an enterprise reference architecture. Interviewers may ask "what about Kafka / Airflow / a feature store?" and we must answer from the skip list.

## Likely challenges and our answers

- **"Isn't this too simple for production?"** Each skipped item has a trigger for adding it (plan section 11). The design grows by adding pieces at their trigger, not by rebuilding.
- **"Did you skip tests to keep it small?"** No. Tests and validation are the one thing the rule never cuts; the answer-key tests (decision 0011) are the strongest part of the prototype.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| The interviewers want to see breadth across a mature platform, not a defended minimum | Same small core, plus a short "how it grows" section that sketches each skipped piece and its trigger | Breadth is shown on paper without building things we can't justify |
| Hops is a large company with a platform team already running Airflow, Kafka and a catalog | Reuse those tools (ladder rung 2) instead of the minimal ones | Reusing existing infrastructure beats adding even a small new piece |
