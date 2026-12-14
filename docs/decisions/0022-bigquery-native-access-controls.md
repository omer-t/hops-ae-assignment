# 0022: Sensitive data uses BigQuery's own, auditable controls

- **Status:** Proposed (described; the prototype shows the agent-only database and a PII check on it)
- **Date:** 2026-12-14
- **See:** [operations.md section 3](../operations.md#3-sensitive-data-access), [0025](0025-reuse-existing-mcp-server.md)

<sub>In plain words: we don't collect what people write, personal data is removed early, and BigQuery itself decides who can see what and keeps a log of who looked.</sub>

## Context

The brief asks for sensitive-data access. The role lists role-based access, row- and column-level controls, masking, data separation and auditable controls. Hops is EU-based, so GDPR applies; it stores customers' chats and documents, and promises privacy publicly. AI agents add a new kind of reader that must see less than the people who own the data.

## Options considered

| Option | For | Against |
|---|---|---|
| Rules in the BI tool and the agent's prompt | Quick | Bypassed by anyone with SQL; not auditable |
| **Never ingest content; PII dropped in staging; BigQuery datasets by sensitivity, IAM groups, policy tags with masking, row access policies, audit logs; EU region** | Enforced by the warehouse even when a model is wrong; native to GCP; auditable | Setup work for policy tags; some support lookups get slower |
| A separate privacy or governance tool (Immuta, Privacera) | Central policies across many systems | A licence and a tool for one warehouse |
| Encrypt or tokenise PII at the source | Strongest | Engineering work in the app; joins get harder |

## Decision

- **Don't collect content.** Events carry ids, types and counts, never message or document text. The tracking plan and a scan test enforce it.
- **PII stops in staging.** Emails are normalised for joins, then replaced by a salted hash; free-text properties are dropped unless allowlisted. One restricted model (`dim_users_pii`) holds what support needs.
- **Datasets by sensitivity** (`raw`, `staging`, `marts`, `metrics`, `pii`), each granted to IAM groups: analysts and PMs read marts and metrics; support gets time-limited, logged access to `pii`; loaders write raw only.
- **Policy tags with masking** on PII columns; **row access policies** where a group should see only some customers.
- **Agents** use their own service account that sees `metrics` and `marts` only, with a cap on bytes scanned per query; every tool call is logged with the asking person.
- **Audit logs** exported and reviewed monthly; data stays in the EU region; deletion requests follow a written procedure (operations.md).

In the prototype, the agent's database holds only five tables with no PII columns, and `make demo` checks that before answering.

## Why

- Controls the warehouse enforces still hold when a model or a prompt is wrong.
- Not ingesting content is the simplest strong protection, and it matches Hops' public privacy promises.
- Everything is native to BigQuery, so access is auditable in one place and there is no extra tool to run.

## What we give up

- Some convenience for support lookups, which need a logged grant.
- Setup time for policy tags and groups.
- Not built in the prototype; it is described.

## Likely challenges and our answers

- **"How do you prove who saw what?"** BigQuery audit logs for direct access, plus the agent's tool-call log that ties each query to a person.
- **"A user asks to be deleted. What happens?"** Find all their ids through the identity map, delete their rows from raw sources, suppress new events in RudderStack, rebuild, and log the request. Published aggregates stay as they were.
- **"An engineer adds `email` to an event."** The scan test fails the build on email-shaped text in marts, and the tracking-plan review should catch it first.
- **"Can the agent see one customer's data?"** Only through the marts, which have no PII. If support needs per-customer answers, a separate service account with a row access policy.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Enterprise customers require full data separation | Per-customer row access policies, or datasets | Contractual separation |
| Analytics needs content signals (topics, sentiment) | Classify in the product and send only the label | Keep content out of the warehouse |
| Strict per-customer data residency | Regional datasets | Residency follows the customer |
| Regulated data (health, finance) | Column encryption and stricter audit | Higher bar for compliance |
