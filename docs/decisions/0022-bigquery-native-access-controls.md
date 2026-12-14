# 0022: Sensitive data uses BigQuery's native, auditable controls

- **Status:** Proposed (supersedes [0013](0013-pii-and-access.md); same principles, concrete mechanisms)
- **Date:** 2026-12-14
- **Plan section:** [8. Sensitive data](../plan.md#sensitive-data); context in [context.md](../context.md)

## Context

The role asks for warehouse access management with auditable controls: role-based access, row- or column-level controls, masking, data separation. Hops is a workspace product, so customer content (messages, document text) is far more sensitive than usual product events. The company says it doesn't train on customer data and enforces per-file permissions for its AI; analytics must not be the weak spot. The role is in Europe (GDPR).

## Options considered

| Option | For | Against |
|---|---|---|
| Hashing in dbt only (0013) | Simple | Not auditable; relies on every model being right |
| **BigQuery policy tags with column-level security and dynamic masking, row access policies, separate datasets per sensitivity, IAM groups, audit logs** | Enforced by the warehouse; auditable; standard on GCP | Setup and naming discipline |

## Decision

- **Never ingest customer content** (message or document text) into analytics. Events carry ids, types and counts only. Enforced by the tracking plan and a scan test.
- Datasets by sensitivity: `raw` (engineers only), `staging`, `marts`, `metrics`, `pii` (restricted).
- Policy tags on PII columns (email, name, IP) with masking for most roles; only a small group sees clear values.
- Row access policies where needed (for example enterprise customers who require data separation).
- IAM groups: data team, analysts, GTM, agent service account (metrics and marts only, never `pii`).
- BigQuery audit logs exported and reviewed; the agent's own tool-call log ties each query to the asking person.
- EU region.

## Why

- Controls enforced by the warehouse hold even when a model is wrong.
- Not ingesting content at all is the simplest strong protection, and matches Hops' public privacy promises.

## What we give up

Some convenience for support lookups. Setup work on policy tags.

## Likely challenges and our answers

- **"How do you prove who saw what?"** BigQuery audit logs, plus the agent log mapping each agent query to a person.
- **"An engineer adds message text as an event property."** The tracking plan rejects it; if it slips through, the PII and content scan test fails the build before marts.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Enterprise customers require full data separation | Per-customer row access policies, or separate datasets for those customers | Contractual separation |
| Analytics needs content signals (for example topic of AI requests) | Classify in the product, send only the label, never the text | Signal without content |
| Strict data residency per customer | Regional datasets | Residency is per dataset |
