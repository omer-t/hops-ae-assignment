# Interview presentation

Slide deck (18 main slides, 4 backup): [deck.pdf](deck.pdf). The same deck with speaker notes: [deck.pptx](deck.pptx). Both are exported from the working copy of the deck, which is edited in Claude.

The main slides follow the brief's four parts in order (requirements and scope, alternatives, example metrics, ongoing ownership). The deck is built from the [README](../../README.md); every slide has speaker notes and points to its decision record. The numbers on the metric slides are the prototype's real output (`metrics.*` tables, equal to `expected/`).

## Plan for 90 minutes

| Minutes | What |
|---|---|
| About 20 | Slides 1 to 17: the brief, proposal, keep/replace/retire, alternatives (all managed, nothing self-hosted), architecture, dbt model lineage (where Amplitude's data meets app and billing data), identity example, three metrics, the metrics in MetricFlow (slide 12), trust, agents, ownership, assumptions, checks before committing |
| About 3 | Demo, slide 18: walk through the saved output of `make demo`, then play the short recording of the agent loading the skill and answering through the connector; run it live only if asked. Setup, recording and script: [demo-setup.md](demo-setup.md) |
| 55 to 60 | Discussion, using the four backup slides when asked (cost, agents and the semantic layer, saved demo output, identity in real life); other topics are answered from the speaker notes and the decision records |

[demo-output.txt](demo-output.txt) is the saved output of `make demo`, captured on 2026-12-16 (also slide 22). If the recording won't play, its golden questions already show the answers.

[check_note_refs.py](check_note_refs.py) checks that every "slide N “headline”" pointer in the speaker notes still matches the slide order. It is run before each deck update and each PDF/PPTX export: `python3 docs/presentation/check_note_refs.py <deck project folder>`.
