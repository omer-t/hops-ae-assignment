# Decision log

Every non-trivial decision in this project gets a record here, so it can be explained and defended. Each one states the context, the options, the decision, why, what we give up, the challenges we expect, and an **"If our assumptions are wrong"** table with the best choice under other assumptions. The most important of those are summarised in [plan section 14](../plan.md#14-if-our-assumptions-are-wrong).

**Thirteen decisions have full records and are listed first, grouped by the part of the brief they answer. The five that carry the design are 0002, 0007, 0020, 0027 and 0025. The other nine are short entries in [other.md](other.md).** New decisions copy [0000-template.md](0000-template.md) and take the next number; a lesser one is added to `other.md` instead. Numbers are IDs: gaps are fine. When a decision changes, its record is edited in place so each one reads on its own; git keeps the history.

## Main decisions

| Brief | # | Decision | Status |
|---|---|---|---|
| Alternatives | [0002](0002-retire-amplitude-warehouse-centric.md) | Replace Amplitude with a warehouse-centric stack, every part managed | Proposed |
| Scope | [0024](0024-scope-build-core-describe-rest.md) | Build the core, describe the rest | Accepted |
| Example metrics | [0008](0008-definition-of-active.md) | "Active" means a meaningful product action, in ISO weeks (UTC) | Accepted |
| Example metrics | [0007](0007-identity-stitching.md) | Own identity stitching in dbt with explicit rules | Accepted |
| Example metrics | [0020](0020-metrics-for-credit-pricing.md) | Metrics follow Hops' credit pricing and team accounts | Accepted |
| Example metrics | [0010](0010-third-metric-retention-by-channel.md) | Third metric is week-4 retention and revenue by acquisition channel | Accepted |
| Example metrics | [0027](0027-dbt-models-tested-against-answer-key.md) | The dbt models build one row per user, and plain dbt tests prove them against the answer key | Accepted |
| Example metrics | [0006](0006-metrics-layer-roadmap.md) | Define the three metrics once in MetricFlow, checked on every build against tested metric tables | Accepted |
| Example metrics | [0030](0030-incremental-event-models.md) | Event models are incremental, with a three-day lookback and re-stitching when a device signs in | Accepted |
| Example metrics | [0025](0025-reuse-existing-mcp-server.md) | Reuse an existing MCP server; govern with a restricted database and a skill | Accepted |
| Ongoing ownership | [0017](0017-data-quality-gates-and-few-alerts.md) | Data quality checks in every build, publish only when they pass, few alerts with one owner | Proposed |
| Ongoing ownership | [0018](0018-event-changes-through-git.md) | Event and schema changes go through git: tracking plan, alias table, model contracts | Proposed |
| Ongoing ownership | [0022](0022-bigquery-native-access-controls.md) | Sensitive data uses BigQuery's own, auditable controls | Proposed |

## On demand, all in [other.md](other.md)

| # | Decision | Status |
|---|---|---|
| [0003](other.md#0003-keep-rudderstack) | Keep RudderStack for collection and route it to the warehouse | Proposed |
| [0005](other.md#0005-prototype-on-duckdb-and-dbt) | Build the prototype on DuckDB and dbt | Accepted |
| [0011](other.md#0011-synthetic-data-with-an-answer-key) | Synthetic data with planted messy cases and an answer key | Accepted |
| [0014](other.md#0014-scheduled-dbt-builds-no-orchestrator-or-streaming) | Scheduled dbt builds in CI; no orchestrator, no streaming | Proposed |
| [0016](other.md#0016-honest-estimates) | Estimate from list prices and stated inputs; do not claim a saving we cannot show | Proposed |
| [0021](other.md#0021-cdc-for-app-data) | App data arrives by CDC; updates and deletes are handled explicitly | Proposed |
| [0026](other.md#0026-generator-shape-and-scope) | The generator simulates a clean world, derives the answer key from it, then plants a short list of problems | Accepted |
| [0028](other.md#0028-proof-it-runs-saved-output-optional-agent-step) | Proof it runs: `make demo`'s saved output on a slide in the talk; seeing the agent answer is optional (live, recorded or skipped) | Accepted |
| [0029](other.md#0029-keep-amplitudes-history) | Export Amplitude's history once into BigQuery before the contract ends | Proposed |
| [0031](other.md#0031-browse-the-models-with-duckdbs-built-in-viewer) | Browse the models with DuckDB's built-in viewer: `make view` | Accepted |

**Status:** "Accepted" means the prototype is built on it. "Proposed" means it is our recommendation for Hops' production setup, described but not built, and open to their input.
