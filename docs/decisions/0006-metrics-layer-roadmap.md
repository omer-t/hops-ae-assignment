# 0006: Define the metrics once in MetricFlow, checked against tested metric tables

- **Status:** Accepted (built: [dbt/models/semantic/_semantic.yml](../../dbt/models/semantic/_semantic.yml), checked by `make metricflow`, which `make test`, `make demo` and CI run)
- **Date:** 2026-12-16 (replaces the two-stage roadmap of the same day, which put MetricFlow off until about ten metrics)
- **See:** [dbt/models/metrics](../../dbt/models/metrics), [dbt/check_metricflow.py](../../dbt/check_metricflow.py), [agent/SKILL.md](../../agent/SKILL.md), [0025](0025-reuse-existing-mcp-server.md)

*In plain words: each metric is written down once, in one file, and a tool turns that definition into the right query for any breakdown someone asks for. Hand-built tables of the same numbers stay as the tested answer, and every build checks the two agree.*

## Context

Hops wants people and AI agents to answer their own questions from the same numbers. That needs one definition per metric that everyone reads: a semantic layer. Hard-coding one table per metric and breakdown does not scale: every new slice is a new table.

MetricFlow is dbt's metrics engine. You describe the tables (semantic models: their keys, dimensions and measures) and the metrics in YAML, and it writes the SQL for any slice you ask for: by week or month, by channel, by any user attribute. dbt Labs made it open source (Apache 2.0) in October 2025; `dbt-metricflow` installs beside dbt Core and gives the `mf` command. dbt's paid platform adds a hosted query service (APIs and ready-made integrations); on dbt Core we run queries ourselves. Before this project I had read MetricFlow's docs, not run it in production; it now runs in the prototype.

## Options considered

| Option | For | Against |
|---|---|---|
| Only tested metric tables | Least machinery; every number traces to readable SQL | Each new slice is a new table; definitions are hard-coded per table; agents write their own SQL for everything else |
| **MetricFlow definitions for the three metrics, beside the tested metric tables, with a check that they agree** | One definition per metric, any slice from it; the tables stay as proof; small (one YAML file, one check script) | Two forms of each metric to keep in step (the check enforces it); one more tool to learn |
| MetricFlow only, no metric tables | One form per metric | Loses the readable SQL and the answer-key tests on metric tables; rules with dates in them are awkward in YAML |
| Wait until about ten metrics | Least to learn now | Hard-coded tables in the meantime; the move later is a rewrite under pressure |

## Decision

The three metrics are defined once in MetricFlow ([_semantic.yml](../../dbt/models/semantic/_semantic.yml)), on two semantic models: `events` (from `fct_events`) and `users` (from `dim_users`). Metrics: `active_users` and `broad_active_users` (WAU when asked by week, MAU by month), `signups` (both kinds), `team_creator_signups`, `invited_signups`, `key_action_14d_users`, `paid_30d_users`, `retained_w4_users`, `usage_revenue_usd_30d`, and the rates `key_action_rate`, `paid_rate` and `retention_w4_rate`.

- **Rules with dates stay in SQL.** "Key action within 14 days", "active on days 22 to 28", "paid within 30 days, not refunded" are per-user facts computed once in `dim_users`. MetricFlow counts and divides them. This keeps the hardest logic in readable, tested SQL and the metric definitions short.
- **The metric tables stay**, tested against the answer key. `make metricflow` asks MetricFlow for each metric by week (and channel) and fails if any row differs from the tables: 16 weeks for WAU and the funnel, 64 week-and-channel cells for retention.
- **Any other slice comes from the definitions**: `make demo` ends with active users by month and channel, a breakdown nobody built a table for.
- **A slice no table holds must still add up.** The same check asks MetricFlow for active users split by channel, and by kind of signup, and fails unless the parts add back up to the tested weekly totals, every week. Each user has one channel and one kind of signup, so a join that drops or doubles users would break the sum.
- **Agents** still read the metric tables through the MCP server (0025). Next step: give the agent a "query this metric" tool backed by MetricFlow, so it asks for a metric and a breakdown instead of writing SQL.

**Official and unofficial questions.** Official numbers come from the metric definitions. A new question is still allowed: the agent writes SQL on the clean, tested marts (never raw data), and the answer says it left the official metrics. A question asked often is promoted to an official metric, with a definition and a check.

## Why

- It removes hard-coding where it matters: a new breakdown is a query, not a table.
- Keeping the tables makes MetricFlow provable. "How do you know MetricFlow is right?" has an answer that runs on every build.
- Small: one YAML file, a daily calendar model MetricFlow needs, and a 70-line check.
- Rules with dates are where MetricFlow gets awkward; computing them per user in SQL and counting them in MetricFlow plays to each tool's strength.

## What we give up

- Each metric exists twice, as SQL and as YAML, until the tables are retired. The check keeps them equal.
- One more dependency (`dbt-metricflow`, pinned) and one more concept to learn: semantic models, entities, dimensions, measures.
- The agent does not query MetricFlow yet; it reads the tables.
- A slice no table holds, for example by month and channel, cannot be compared row by row. The check covers it in two indirect ways: the definitions are proven at the grain the tables hold (by week; retention by week and channel), and a split by a user attribute must add back up to the tested weekly totals. A different time grain, such as month, rests on the checked definition alone.
- `retention_w4_rate` counts every signup whose week 4 has passed, a slightly larger group than the "complete cohorts" in the golden question (25.5% against 25.4% for partner). The counts by cohort week are identical; only the choice of cohorts differs.

## Likely challenges and our answers

- **"Why keep the hand-built tables?"** They are the tested answer: the answer-key tests run on them, and they prove MetricFlow. Once the team trusts the definitions, the tables can retire, apart from any kept for speed.
- **"A new breakdown has no table. How do you know it is right?"** Two ways. The definitions it uses are proven row by row against the tested tables. And the check asks for active users split by channel, and by kind of signup, and the parts must add back up to the tested weekly totals; a join that dropped or doubled users would fail there. A different time grain, such as month, is not checked directly.
- **"Why not put the 14-day and day-22-to-28 rules in MetricFlow?"** They are per-user facts with dates. Written once in SQL in `dim_users`, they are readable and tested; MetricFlow then only counts. Fewer places for a rule to hide.
- **"Show me a slice nobody built."** `mf query --metrics active_users --group-by metric_time__month,user__channel`: it is the last thing `make demo` prints.
- **"How does an agent use it?"** Today through the tables. Next, a "query this metric" tool backed by MetricFlow, so the agent picks a metric and breakdown instead of writing SQL; dbt's own MCP server offers this for its paid platform.
- **"How would you build that tool, and why isn't it built?"** Three small pieces: a short script that wraps `mf query` and accepts only the metric and breakdown names in the definitions file; a few lines in the agent's skill (official numbers come from the tool, its own SQL is for follow-ups and is labelled unofficial); and golden questions that go through the tool. It is left out by choice: the prototype builds only what the three metrics need ([0024](0024-scope-build-core-describe-rest.md)), the agent runs on an existing server with no custom code ([0025](0025-reuse-existing-mcp-server.md)), and MetricFlow first had to be proven equal to the tested tables, which the check now does.
- **"MetricFlow needs dbt's paid platform."** Not any more: it is open source and runs here on dbt Core. The paid platform adds the hosted service.
- **"Have you used it in production?"** No. It runs in this prototype and is checked against tested tables on every build, which is how I would introduce it at Hops too.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Hops already uses Looker and people rely on its definitions | Define metrics in Looker (LookML) and point the agent at them | One place for definitions; don't build a second one |
| Hops pays for dbt's platform | Use its hosted semantic layer and its MCP server for agents | The query service and integrations come ready-made |
| Metrics must be served inside the Hops product itself, with caching | Look at a semantic layer built for serving applications | MetricFlow is built for analytics, not for serving an app |
| The team prefers one form per metric | Retire the metric tables once MetricFlow has matched them for a few months; keep the answer-key tests on `dim_users` | The per-user facts carry the logic, and they stay tested |
