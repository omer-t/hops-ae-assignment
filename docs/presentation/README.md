# Interview presentation

Slide deck (21 slides in the talk, 6 answer slides, 27 in all): [deck.pdf](deck.pdf). The same deck with speaker notes: [deck.pptx](deck.pptx). Both are exported from the working copy of the deck, which is edited in Claude.

The main slides follow the brief's four parts in order (requirements and scope, alternatives, example metrics, ongoing ownership). The deck is built from the [README](../../README.md); every slide has speaker notes and points to its decision record. The numbers on the metric slides are the prototype's real output (`metrics.*` tables, equal to `expected/`).

## Plan for 90 minutes

| Minutes | What |
|---|---|
| About 5 | Hellos |
| About 46 | Slides 1 to 19 with questions along the way (about 28 minutes of my own talking): the brief, proposal, keep/replace/retire, alternatives (all managed, nothing self-hosted), architecture, dbt model lineage (where Amplitude's data meets app and billing data), identity example and its real-life cases (slide 9), three metrics, the metrics in MetricFlow (slide 13), trust, the AI agent and what agents can reach (slide 16), ownership, assumptions, checks before committing. Each note opens with a time cue (⏱), and five notes carry a checkpoint (⏲: by 10, 22, 34, 46 and 54 minutes) that says what to shorten if running late |
| About 6 | Saved output of `make demo` on slide 20, as proof it runs. Seeing the agent answer is optional: live, recorded or skipped, decided before the interview. Setup, recording and script: [demo-setup.md](demo-setup.md) |
| About 26 | Open discussion from slide 21, a numbered menu of the six answer slides beside three questions for Hops; its notes map each likely question to a slide. The answer slides: cost (22), if requirements change (23), managed or self-hosted, part by part (24), known limits and weak points (25), revenue when pricing is prepaid credits (26), the agent's own answers to four test questions (27). Slides 5 and 18 each end with a one-line offer of the matching answer slide. Other topics are answered from the speaker notes and the decision records |
| About 7 | Wrap-up and my questions: two questions about the role, from the notes of slide 21 |

[demo-output.txt](demo-output.txt) is the saved output of `make demo`, captured on 2026-12-16 (shown on slide 20). If the agent step is skipped or fails, its golden questions already show the answers.

[agent-answers.txt](agent-answers.txt) is the agent's full answers to four test questions, asked on 2026-12-17 through Claude Code with only the skill and the read-only connector (shortened on slide 27).

## Before the interview

1. Make the recorded agent run once ([demo-setup.md](demo-setup.md), section 2). The agent should answer 69. This is the hand-checked run the README and the slides refer to, whether or not it is shown.
2. Do one timed rehearsal and replace the estimated ⏱ and ⏲ times in the notes with your own.
3. Decide the agent step on slide 20: live, recorded or neither.

[check_note_refs.py](check_note_refs.py) checks that every "slide N “headline”" pointer in the speaker notes still matches the slide order. It is run before each deck update and each PDF/PPTX export: `python3 docs/presentation/check_note_refs.py <deck project folder>`.
