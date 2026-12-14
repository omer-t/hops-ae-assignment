# Decision log

Every non-trivial decision in this project gets a record here, so we can explain and defend it in the interview. Each one states the context, the options, the decision, why, what we give up, the challenges we expect, and an **"If our assumptions are wrong"** table with the best choice under other assumptions. The most important of those are summarised in [plan section 14](../plan.md#14-if-our-assumptions-are-wrong).

**Eight decisions are the ones the interview is most likely to probe; they have full records and are listed first. The other eleven are short entries in [other.md](other.md).** New decisions copy [0000-template.md](0000-template.md) and take the next number; a lesser one is added to `other.md` instead. Numbers are IDs: gaps are fine. When a decision changes, its record is edited in place so each one reads on its own; git keeps the history.

## Learn first

| # | Decision | Status |
|---|---|---|
| [0002](0002-retire-amplitude-warehouse-centric.md) | Replace Amplitude with a warehouse-centric stack | Proposed |
| [0007](0007-identity-stitching.md) | Own identity stitching in dbt with explicit rules | Accepted |
| [0008](0008-definition-of-active.md) | "Active" means a meaningful product action, in ISO weeks (UTC) | Accepted |
| [0010](0010-third-metric-retention-by-channel.md) | Third metric is week-4 retention and revenue by acquisition channel | Accepted |
| [0020](0020-metrics-for-credit-pricing.md) | Metrics follow Hops' credit pricing and team accounts | Accepted |
| [0024](0024-scope-build-core-describe-rest.md) | Build the core, describe the rest | Accepted |
| [0025](0025-reuse-existing-mcp-server.md) | Reuse an existing MCP server; govern with a restricted database and a skill | Accepted |
| [0027](0027-dbt-models-tested-against-answer-key.md) | The dbt models build one row per user, and plain dbt tests prove them against the answer key | Accepted |

## On demand, all in [other.md](other.md)

| # | Decision | Status |
|---|---|---|
| [0003](other.md#0003-keep-rudderstack) | Keep RudderStack for collection and route it to the warehouse | Proposed |
| [0005](other.md#0005-prototype-on-duckdb-and-dbt) | Build the prototype on DuckDB and dbt | Accepted |
| [0006](other.md#0006-semantic-layer-is-dbt-metric-models) | Semantic layer in the prototype is dbt metric models plus a catalog | Proposed |
| [0011](other.md#0011-synthetic-data-with-an-answer-key) | Synthetic data with planted messy cases and an answer key | Proposed |
| [0014](other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming) | Scheduled dbt builds in CI; no orchestrator, no streaming | Proposed |
| [0016](other.md#0016-honest-estimates) | Estimate from list prices and stated inputs; do not claim a saving we cannot show | Proposed |
| [0017](other.md#0017-data-quality-gates-and-few-alerts) | Data quality gates in the build, volume checks, and few alerts with an owner | Proposed |
| [0018](other.md#0018-event-changes-through-git) | Event and schema changes go through git: tracking plan, alias seed, model contracts | Proposed |
| [0021](other.md#0021-cdc-for-app-data) | App data arrives by CDC; updates and deletes are handled explicitly | Proposed |
| [0022](other.md#0022-bigquery-native-access-controls) | Sensitive data uses BigQuery's native, auditable controls | Proposed |
| [0026](other.md#0026-generator-shape-and-scope) | The generator simulates a clean world, derives the answer key from it, then plants a short list of problems | Accepted |

"Proposed" means it is in the plan and not yet confirmed by the person; it becomes "Accepted" once confirmed or once the prototype is built on it.
