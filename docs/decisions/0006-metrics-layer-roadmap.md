# 0006: Grow the metrics layer in three stages, from tested metric tables to MetricFlow

- **Status:** Accepted
- **Date:** 2026-12-16 (replaces the short entry of 2026-12-14 in other.md)
- **See:** [dbt/models/metrics](../../dbt/models/metrics), [agent/SKILL.md](../../agent/SKILL.md), [0025](0025-reuse-existing-mcp-server.md)

## Context

Hops wants people and AI agents to answer their own questions from the same numbers. That needs one definition per metric that everyone reads: a semantic layer. The question is how much of it to build now.

What we know: the brief asks for three example metrics. The role includes keeping AI-agent skills working and investigating wrong agent answers. The data is synthetic, so we cannot know which slices Hops will ask for. What we assume: the metric count starts small and grows with demand; Hops runs dbt Core, not dbt's paid platform; no BI tool with its own metric definitions (such as Looker) is in heavy use.

The tools: MetricFlow is dbt's metrics engine. You define each metric once in YAML, and it writes the SQL for any slice you ask for. dbt Labs made it open source (Apache 2.0) in October 2025. dbt's paid platform adds the hosted query service (APIs and ready-made integrations); on dbt Core we would serve it ourselves. Cube is a separate semantic layer that serves metrics to applications, with caching.

## Options considered

| Option | For | Against |
|---|---|---|
| Only tested metric tables, kept that way | Least machinery; every number traces to readable SQL | Each new slice is a new table; tables multiply; agents write their own SQL for everything else |
| **Three stages: tested metric tables now, definitions in MetricFlow YAML at launch, MetricFlow serving queries once triggers fire** | Smallest thing that works today; each step is cheap and keeps what came before; moves on evidence, not on a guess | Two forms of the definition during stage 2, which must be kept in step; the move to stage 3 is real work |
| MetricFlow from day one | Any slice from one definition; a "query this metric" tool for agents | More to set up, learn and defend for three metrics; serving it on dbt Core is unproven here |
| Cube | Strong at serving metrics to an app, with caching | A second tool beside dbt; definitions live outside the dbt project |

## Decision

The semantic layer is a plan in three stages. The prototype is stage 1.

| Stage | What | Moves on when |
|---|---|---|
| **1. Now (built)** | Each metric is a dbt model at a fixed grain with its breakdowns. Its definition is written in the SQL header and in `_metrics.yml`, and it is tested against the answer key. The agent reads it through the skill; golden questions guard it. | Real Hops data arrives |
| **2. At launch** | Also write each metric as a MetricFlow semantic model and metric in YAML. Nothing new is served. The YAML becomes the written definition, and a test checks that the metric table and MetricFlow give the same number. | Any trigger below |
| **3. Scale** | MetricFlow answers metric questions for the agent (a "query this metric" tool) and for dashboards. The hand-built metric tables retire, apart from any kept for speed. | — |

**Triggers for stage 3**, checked monthly by the analytics engineer:
- About ten or more metrics.
- New breakdowns requested more than a few times a month.
- Wrong agent answers traced to its own SQL on the marts more than once a month (from the wrong-answer loop in 0025).
- Unofficial questions being promoted to official metrics often (see below).

**Official and unofficial questions.** The semantic layer comes first, not only. Official numbers always come from it. A new question is still allowed: the agent writes SQL on the clean, tested marts (never raw data), and the answer says it left the official metrics. A question asked often is promoted to an official metric, with a definition and tests. Governance comes from labelling answers, not from blocking questions. Promotion is also what drives the move to stage 3.

## Why

- Stage 1 gives the property that matters, one tested definition read by people and agents, with the least machinery. Three metrics do not justify more.
- Stage 2 is small (our estimate: about a day for three metrics) and makes stage 3 a switch, not a rewrite. The marts and definitions carry over unchanged.
- Stage 3 waits for evidence. The triggers are things we measure, so the move is a decision with data behind it.
- Unofficial questions keep people and agents able to explore. Without them, the analytics engineer becomes the bottleneck for every new question.

## What we give up

- Arbitrary slicing of official metrics until stage 3. Until then, a slice nobody pre-built is answered from the marts and labelled unofficial.
- Stage 2 is not built in the prototype (scope, 0024). The definitions are in `_metrics.yml` descriptions, not MetricFlow YAML.
- During stage 2 a definition exists twice, as SQL and as YAML. The equality test keeps them in step.
- Serving MetricFlow on dbt Core is not tested here. On dbt's paid platform it comes ready-made.

## Likely challenges and our answers

- **"This isn't a real semantic layer."** It is stage 1 of one: one tested definition per metric, read by people and agents. Stage 2 puts the definitions in MetricFlow's format at launch, and stage 3 serves them once the triggers fire.
- **"Why not MetricFlow now?"** For three metrics it adds setup and learning without changing a single answer. The triggers say when it starts paying off, and stage 2 makes the move cheap.
- **"Doesn't a semantic layer stop people exploring?"** Not here. Official numbers come from it; anything else runs on the clean marts and is labelled unofficial. Popular unofficial questions become official metrics.
- **"How do you know when to move?"** The four triggers above, reviewed monthly. The wrong-answer log from 0025 measures the third one directly.
- **"MetricFlow needs dbt's paid platform."** Not any more: it has been open source since October 2025. The paid platform adds the hosted service; without it, we run the query service ourselves.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Hops already uses Looker and people rely on its definitions | Define metrics in Looker (LookML) and point the agent at them; skip stage 3 | One place for definitions; don't build a second one |
| Hops pays for dbt's platform | Move to stage 3 earlier | The hosted query service and its integrations come ready-made |
| Metrics must be served inside the product, with caching | Cube instead of MetricFlow at stage 3 | Built for serving metrics to applications |
| The metric count stays small and agents rarely go wrong | Stay at stage 2 | The extra machinery would not pay for itself |
| Many metrics and slices are needed from the start | Start at stage 2 on day one and plan stage 3 for the first quarter | The triggers would fire almost immediately |
