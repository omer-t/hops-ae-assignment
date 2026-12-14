# 0013: PII stays in staging and one restricted model; role-based access

- **Status:** Superseded by [0022](0022-bigquery-native-access-controls.md): same principles, BigQuery-native mechanisms
- **Date:** 2026-12-14
- **Plan section:** [8. Sensitive data](../plan.md#sensitive-data)

## Context

Moving event data into a warehouse next to CRM and billing means more people and agents can reach personal data than in Amplitude. The brief asks about sensitive-data access.

## Options considered

| Option | For | Against |
|---|---|---|
| Trust warehouse users | Simple | Agents and broad analyst access make leaks likely |
| Mask everything everywhere | Safe | Breaks legitimate support lookups |
| **PII read only in staging; hashed or dropped in marts; one restricted `dim_users_pii`; roles for AE, analysts and the agent** | Small surface to protect; agents never see PII | Needs discipline in model reviews |

## Decision

Emails, names and IPs are used in staging for joins, then hashed or dropped. Only `dim_users_pii` keeps them, readable by a restricted role. The agent's role reads marts and metrics only. A test fails the build if an email-shaped string appears in marts. Deletion requests run through a documented procedure keyed on `user_id` plus the identity graph.

## Why

- Protecting one model is easier than auditing every column.
- Agents are the widest audience, so they get the narrowest access.
- The scan test catches the most common leak: free text or emails in event properties.

## What we give up

Convenience: support lookups by email go through the restricted model.

## Likely challenges and our answers

- **"A product engineer adds `email` as an event property tomorrow."** The tracking plan review should catch it; if not, the PII scan test fails the build before it reaches marts.
- **"GDPR deletion?"** Delete by `user_id` across raw tables, and by all mapped `anonymous_id`s via the identity graph; RudderStack suppression stops new data.

## If our assumptions are wrong

| Alternative assumption | Best choice then | Why |
|---|---|---|
| Regulated data (HIPAA, data residency) (question 5) | Column-level encryption, region-pinned storage, stricter audit | Compliance requires it |
| No PII in events at all, verified by audit | Drop the PII scan test frequency, keep the role split | Less risk, same structure |
| Support needs frequent user lookups by email | A support role with access to the PII model, logged | Convenience with an audit trail |
