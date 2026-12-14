# Working rules for this repository

This repository is a take-home assignment for an Analytics Engineer interview. The brief is in `ASSIGNMENT.md`; the plan is in `docs/plan.md`. What we know about Hops and the role (BigQuery + dbt on GCP, prepaid credit pricing, the role's duties) is in `docs/context.md`; prefer it over the plan's original assumptions.

1. **Optimise for the interview.** Everything here should help the candidate demonstrate, explain and defend the decisions. Prefer what can be explained in a sentence over what is clever.
2. **Record every non-trivial decision** in `docs/decisions/`, copying `0000-template.md` with the next number, and add it to the index in `docs/decisions/README.md`. When a decision changes, edit its record in place so each record reads on its own; git keeps the history. Only choices an interviewer is likely to ask about get a record. Include the options, what we give up, likely interview challenges with answers, and an "If our assumptions are wrong" table: the best choice under each alternative assumption that would change it.
3. **Ponytail principles**: build the smallest thing that fully solves the task, reuse before building, never cut validation, PII protection or tests, and name what is skipped.
4. **Highlight assumption-dependent choices in the final documents.** The plan (section 14) and the README carry a highlighted summary of which decisions would change under which assumptions. Update it whenever a decision record changes.
5. **Keep scope small** (decision 0024, plan section 0): build only what the three metrics need end to end, describe the rest. Reuse existing tools instead of writing code. Every addition costs usage budget, build time, the candidate's learning time and the interviewers' attention.
6. Keep `ASSIGNMENT.md` unchanged. `README.md` describes the solution.
