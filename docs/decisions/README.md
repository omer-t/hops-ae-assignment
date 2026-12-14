# Decision log

Every non-trivial decision in this project gets a short record here, so we can explain and defend it in the interview. Each one states the context, the options, the decision, why, what we give up, the challenges we expect, and an **"If our assumptions are wrong"** table with the best choice under other assumptions. The most important of those are summarised in [plan section 14](../plan.md#14-if-our-assumptions-are-wrong).

New decisions copy [0000-template.md](0000-template.md) and take the next number. When a decision changes, its record is edited in place so each one reads on its own; git keeps the history.

| # | Decision | Status | Priority |
|---|---|---|---|
| [0002](0002-retire-amplitude-warehouse-centric.md) | Replace Amplitude with a warehouse-centric stack | Proposed | **Learn first** |
| [0003](0003-keep-rudderstack.md) | Keep RudderStack for collection and route it to the warehouse | Proposed | On demand |
| [0005](0005-prototype-duckdb-dbt.md) | Build the prototype on DuckDB and dbt | Accepted | On demand |
| [0006](0006-semantic-layer-metric-models.md) | Semantic layer in the prototype is dbt metric models plus a catalog | Proposed | On demand |
| [0007](0007-identity-stitching.md) | Own identity stitching in dbt with explicit rules | Accepted | **Learn first** |
| [0008](0008-definition-of-active.md) | "Active" means a meaningful product action, in ISO weeks (UTC) | Accepted | **Learn first** |
| [0010](0010-third-metric-retention-by-channel.md) | Third metric is week-4 retention and revenue by acquisition channel | Accepted | **Learn first** |
| [0011](0011-synthetic-data-with-answer-key.md) | Synthetic data with planted messy cases and an answer key | Proposed | On demand |
| [0014](0014-batch-orchestration-no-streaming.md) | Scheduled dbt builds in CI; no orchestrator, no streaming | Proposed | On demand |
| [0016](0016-estimate-method-and-honest-savings-claim.md) | Estimate from list prices and stated inputs; do not claim a saving we cannot show | Proposed | On demand |
| [0017](0017-data-quality-gates-and-alerting.md) | Data quality gates in the build, volume checks, and few alerts with an owner | Proposed | On demand |
| [0018](0018-event-change-control.md) | Event and schema changes go through git: tracking plan, alias seed, model contracts | Proposed | On demand |
| [0020](0020-metrics-for-credit-pricing.md) | Metrics follow Hops' credit pricing and team accounts | Accepted | **Learn first** |
| [0021](0021-cdc-for-app-data.md) | App data arrives by CDC; updates and deletes are handled explicitly | Proposed | On demand |
| [0022](0022-bigquery-native-access-controls.md) | Sensitive data uses BigQuery's native, auditable controls | Proposed | On demand |
| [0024](0024-scope-build-core-describe-rest.md) | Build the core, describe the rest | Accepted | **Learn first** |
| [0025](0025-reuse-existing-mcp-server.md) | Reuse an existing MCP server; govern with a restricted database and a skill | Accepted | **Learn first** |
| [0026](0026-generator-shape-and-scope.md) | The generator simulates a clean world, derives the answer key from it, then plants a short list of problems | Accepted | On demand |
| [0027](0027-dbt-models-tested-against-answer-key.md) | The dbt models build one row per user, and plain dbt tests prove them against the answer key | Accepted | **Learn first** |

"Proposed" means it is in the plan and not yet confirmed by the person; it becomes "Accepted" once confirmed or once the prototype is built on it. "Learn first" marks the decisions the interview is most likely to probe (plan section 0).
