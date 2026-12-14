# Decision log

Every non-trivial decision in this project gets a short record here, so we can explain and defend it in the interview. Each one states the context, the options, the decision, why, what we give up, the challenges we expect, and an **"If our assumptions are wrong"** table with the best choice under other assumptions. The most important of those are summarised in [plan section 14](../plan.md#14-if-our-assumptions-are-wrong).

New decisions copy [0000-template.md](0000-template.md) and take the next number. A changed decision gets a new record that supersedes the old one, so the reasoning trail stays visible.

| # | Decision | Status |
|---|---|---|
| [0001](0001-how-we-decide.md) | How we make decisions (Ponytail principles) | Accepted |
| [0002](0002-retire-amplitude-warehouse-centric.md) | Replace Amplitude with a warehouse-centric stack | Proposed |
| [0003](0003-keep-rudderstack.md) | Keep RudderStack for collection and route it to the warehouse | Proposed |
| [0004](0004-warehouse-choice.md) | Production warehouse: reuse what Hops has, else BigQuery or Snowflake | Proposed |
| [0005](0005-prototype-duckdb-dbt.md) | Build the prototype on DuckDB and dbt | Proposed |
| [0006](0006-semantic-layer-metric-models.md) | Semantic layer in the prototype is dbt metric models plus a catalog | Proposed |
| [0007](0007-identity-stitching.md) | Own identity stitching in dbt with explicit rules | Proposed |
| [0008](0008-definition-of-active.md) | "Active" means a meaningful product action, in ISO weeks (UTC) | Proposed |
| [0009](0009-funnel-sources-of-truth.md) | Funnel uses the app database for signups and billing for paid | Proposed |
| [0010](0010-third-metric-retention-by-channel.md) | Third metric is week-4 retention and revenue by acquisition channel | Proposed |
| [0011](0011-synthetic-data-with-answer-key.md) | Synthetic data with planted messy cases and an answer key | Proposed |
| [0012](0012-agent-access-mcp.md) | Agents access data through a small MCP server, governed metrics first | Proposed |
| [0013](0013-pii-and-access.md) | PII stays in staging and one restricted model; role-based access | Proposed |
| [0014](0014-batch-orchestration-no-streaming.md) | Scheduled dbt builds in CI; no orchestrator, no streaming | Proposed |
| [0015](0015-show-alternatives-under-other-assumptions.md) | Every decision shows the best choice under other assumptions | Accepted |
| [0016](0016-estimate-method-and-honest-savings-claim.md) | Estimate from list prices and stated inputs; do not claim a saving we cannot show | Proposed |
| [0017](0017-data-quality-gates-and-alerting.md) | Data quality gates in the build, volume checks, few alerts with an owner | Proposed |
| [0018](0018-event-change-control.md) | Event and schema changes go through git: tracking plan, alias seed, model contracts | Proposed |

"Proposed" means it is in the plan and not yet confirmed by the person; it becomes "Accepted" once confirmed or once the prototype is built on it.
