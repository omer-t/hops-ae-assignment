# Interview presentation

Slide deck (18 main slides, 8 backup): [deck.pdf](deck.pdf). The same deck with speaker notes: [deck.pptx](deck.pptx). Both are exported from the working copy of the deck, which is edited in Claude.

The main slides follow the brief's four parts in order (requirements and scope, alternatives, example metrics, ongoing ownership). The deck is built from the [README](../../README.md); every slide has speaker notes and points to its decision record. The numbers on the metric slides are the prototype's real output (`metrics.*` tables, equal to `expected/`).

## Plan for 90 minutes

| Minutes | What |
|---|---|
| About 5 | Hellos |
| About 42 | Slides 1 to 17 with questions along the way (about 26 minutes of my own talking): the brief, proposal, keep/replace/retire, alternatives (all managed, nothing self-hosted), architecture, dbt model lineage (where Amplitude's data meets app and billing data), identity example, three metrics, the metrics in MetricFlow (slide 12), trust, agents, ownership, assumptions, checks before committing. Each note opens with a time cue (⏱), and four notes carry a checkpoint (⏲: by 10, 20, 32 and 42 minutes) that says what to shorten if running late |
| About 6 | Demo, slide 18: walk through the saved output of `make demo`, then play the short recording of the agent loading the skill and answering through the connector; run it live only if asked. Setup, recording and script: [demo-setup.md](demo-setup.md) |
| About 30 | Open discussion. Slide 19 is a numbered menu of the answer slides, shown after the demo; its notes map each likely question to a slide. The eight answer slides: cost (20), agents and the semantic layer (21), saved demo output (22), identity in real life (23), if requirements change (24), managed or self-hosted, part by part (25), known limits and weak points (26), revenue when pricing is prepaid credits (27). Slides 5, 8 and 16 each end with a one-line offer of the matching answer slide. Other topics are answered from the speaker notes and the decision records |
| About 7 | Wrap-up and my questions |

[demo-output.txt](demo-output.txt) is the saved output of `make demo`, captured on 2026-12-16 (also slide 22). If the recording won't play, its golden questions already show the answers.

[check_note_refs.py](check_note_refs.py) checks that every "slide N “headline”" pointer in the speaker notes still matches the slide order. It is run before each deck update and each PDF/PPTX export: `python3 docs/presentation/check_note_refs.py <deck project folder>`.
