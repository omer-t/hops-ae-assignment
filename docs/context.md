# What we know about Hops and the role

Collected on 2026-12-14 from public sources (listed at the end). It replaces several of the guesses in [plan section 2](plan.md#2-assumptions-to-state-in-the-hand-in). Facts are marked as facts; everything else is our reading of them.

## The company and product (facts)

- Hops is a collaborative AI workspace: teams share chats, documents, tables, custom apps and reusable work methods ("skills"), with an AI teammate that works inside them. Sensitive actions and external sends need human approval.
- Public launch on 10 November 2026, after more than 2,500 teams used it in early access. Web, desktop and mobile.
- Built by For Good AI, led by founder and CEO Andrew Filev (founder of Wrike, and of Zencoder). About 30 engineers plus AI agents rebuilt the collaboration stack in a year.
- **Pricing is usage-based, not per seat**: $0 per user per month, 5,000 free credits, top-ups of 20,000 credits for $20 from a shared team balance, per-teammate spending limits, purchased credits expire after 12 months. Chat, documents and collaboration don't use credits; AI work does.
- Enterprise tier (sales-led): SSO, SCIM, audit controls, security review, custom terms, bring your own API key.
- More than 2,000 integrations. Hops runs its own CRM, support desk, IT requests and project tracking on Hops.
- Remote-first; the role is in Europe (one listing says Stockholm).

## The role (facts from the job listing)

- Own the **BigQuery / dbt** analytics layer on **GCP**: project structure, testing, platform improvements.
- Define metrics and build models and reports such as **MRR and churn**.
- Combine **marketing, attribution, CRM, product and subscription** data in the warehouse.
- Maintain shared data models and definitions **plus AI-agent skills for self-service analytics**, and **investigate wrong AI-agent answers** and fix the root cause in the models or logic.
- Coordinate schema, tracking and CRM changes with other teams before launches.
- Support engineering and security with models, alerts and **investigations of suspicious usage**.
- Manage warehouse access and sensitive-data protections with **auditable controls**: role-based access, row- or column-level controls, masking, data separation.
- Experience with **CDC or other ELT ingestion, including the effects of source updates and deletions**.

## From the interview process (not public)

- Building in-house is part of Hops' culture: it prefers replacing external services with its own (heard in an earlier interview round). See [0002](decisions/0002-retire-amplitude-warehouse-centric.md).
- The role is about enablement: the analytics engineer keeps the context that people and AI agents rely on, so analytics still represents the business truly.

## What this changes in our plan

| Topic | Before (assumed) | Now | Decision |
|---|---|---|---|
| Warehouse | Unknown; "reuse, else BigQuery or Snowflake" | BigQuery on GCP, with dbt | Settled; no decision needed |
| Business model | Seats with trial then subscription (Stripe-like) | Free credits, prepaid credit top-ups per team, enterprise contracts | [0020](decisions/0020-metrics-for-credit-pricing.md) |
| Account grain | Workspace | Team (shared credit balance) is the paying unit | 0020 |
| Active | Generic "create, edit, share" | Collaboration actions and AI actions, reported apart | [0008](decisions/0008-definition-of-active.md) |
| App data ingestion | Managed ELT | CDC, with updates and deletes handled explicitly | [0021](decisions/other.md#0021-cdc-for-app-data) |
| Sensitive data | Generic roles and hashing | BigQuery policy tags, masking, row access policies, audit logs, EU region | [0022](decisions/0022-bigquery-native-access-controls.md) |
| Agent access | MCP server | MCP server plus an analytics skill for Hops' own agents, and a wrong-answer loop | [0025](decisions/0025-reuse-existing-mcp-server.md) |
| Scale | 50k MAU assumed | Early: 2,500 teams before launch. A5 stays as an upper planning figure | none |

## Our reading (not facts)

- The interview is likely to probe exactly what the role lists: MRR and churn on usage-based pricing, attribution, CDC deletes, access controls, and why an agent gave a wrong answer. The prototype should show each of these at least once.
- With prepaid credits, "MRR" is not obvious. Cash from top-ups and credits consumed are different numbers; we should define both and say which one we call revenue (0020).
- 5,000 free credits per team invites abuse (many teams created to farm free credits). "Suspicious usage" in the listing may mean this. It is a good alternative third metric (see 0010's alternatives).
- Hops runs its CRM on Hops itself, so "CRM data" may arrive from Hops' own database through the same CDC path. A question for them.

## New questions for Hops

1. How is MRR defined today for prepaid credits: top-up cash, credits consumed, or enterprise contract value?
2. Which events or tables mark AI usage (agent runs, skill runs, credits consumed), and are they server-side?
3. Is the CRM a Hops workspace, or an external tool (HubSpot, Salesforce)?
4. How is the app database replicated to BigQuery today (Datastream, Fivetran, custom), and how are hard deletes handled?
5. What counts as suspicious usage today, and who looks at it?

## Sources

- Job listing mirror (Greenhouse job 5309166007): <https://remoteleaf.com/company/hops/analytics-engineer-europe/>. The Greenhouse page itself could not be fetched on 2026-12-14 because of a fetch-service rate limit; worth re-reading the original.
- Company profile: <https://simplify.jobs/c/Hops>
- Launch article: <https://unite.ai/hops-opens-collaborative-ai-workspace-for-shared-teamwork>
- Company page with location: <https://remoteleaf.com/company/hops/>
