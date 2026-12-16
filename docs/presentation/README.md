# Interview presentation

Slide deck (19 slides in the talk, 7 answer slides, 26 in all): [deck.pdf](deck.pdf). The same deck with speaker notes: [deck.pptx](deck.pptx). Both are exported from the working copy of the deck, which is edited in Claude.

The main slides follow the brief's four parts in order (requirements and scope, alternatives, example metrics, ongoing ownership). The deck is built from the [README](../../README.md); every slide has speaker notes and points to its decision record. The numbers on the metric slides are the prototype's real output (`metrics.*` tables, equal to `expected/`).

## Plan for 90 minutes

| Minutes | What |
|---|---|
| About 5 | Hellos |
| About 42 | Slides 1 to 17 with questions along the way (about 26 minutes of my own talking): the brief, proposal, keep/replace/retire, alternatives (all managed, nothing self-hosted), architecture, dbt model lineage (where Amplitude's data meets app and billing data), identity example, three metrics, the metrics in MetricFlow (slide 12), trust, agents, ownership, assumptions, checks before committing. Each note opens with a time cue (⏱), and four notes carry a checkpoint (⏲: by 10, 20, 32 and 42 minutes) that says what to shorten if running late |
| About 6 | Saved output of `make demo` on slide 18, as proof it runs. Seeing the agent answer is optional: live, recorded or skipped, decided before the interview. Setup, recording and script: [demo-setup.md](demo-setup.md) |
| About 30 | Open discussion from slide 19, a numbered menu of the seven answer slides beside my questions for Hops; its notes map each likely question to a slide. The answer slides: cost (20), agents and the semantic layer (21), identity in real life (22), if requirements change (23), managed or self-hosted, part by part (24), known limits and weak points (25), revenue when pricing is prepaid credits (26). Slides 5, 8 and 16 each end with a one-line offer of the matching answer slide. Other topics are answered from the speaker notes and the decision records |
| About 7 | Wrap-up and my questions |

[demo-output.txt](demo-output.txt) is the saved output of `make demo`, captured on 2026-12-16 (shown on slide 18). If the agent step is skipped or fails, its golden questions already show the answers.

[check_note_refs.py](check_note_refs.py) checks that every "slide N “headline”" pointer in the speaker notes still matches the slide order. It is run before each deck update and each PDF/PPTX export: `python3 docs/presentation/check_note_refs.py <deck project folder>`.
