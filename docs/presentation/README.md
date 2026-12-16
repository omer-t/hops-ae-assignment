# Interview presentation

Slide deck (18 main slides, 3 backup): https://claude.ai/artifact/6pfbcpFDQE5DDm7wCGYejt

Offline backup, saved 2026-12-16: [deck.pdf](deck.pdf) and [deck.pptx](deck.pptx) (speaker notes inside). The Claude deck stays the main copy.

The main slides follow the brief's four parts in order (requirements and scope, alternatives, example metrics, ongoing ownership). The deck is built from the [README](../../README.md); every slide has speaker notes and points to its decision record. The numbers on the metric slides are the prototype's real output (`metrics.*` tables, equal to `expected/`).

## Plan for 90 minutes

| Minutes | What |
|---|---|
| About 20 | Slides 1 to 17: the brief, proposal, keep/replace/retire, alternatives (all managed, nothing self-hosted), architecture, dbt model lineage (where Amplitude's data meets app and billing data), identity example, three metrics, the metrics roadmap (slide 12), trust, agents, ownership, assumptions, checks before committing |
| About 3 | Demo, slide 18: play the 60 to 90 second recording of `make demo` and the agent, talking over it and pausing on the key lines; run it live only if asked. Setup, recording and script: [demo-setup.md](demo-setup.md) |
| 55 to 60 | Discussion, using the three backup slides when asked (cost, agents and the semantic layer, saved demo output); other topics are answered from the speaker notes and the decision records |

If the recording won't play or a live run fails, show [demo-output.txt](demo-output.txt), captured from `make demo` on 2026-12-15 (also backup 3).
