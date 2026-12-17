# Interview presentation

Slide deck (21 slides in the talk, 5 answer slides, 26 in all): [deck.pdf](deck.pdf). The same deck with speaker notes: [deck.pptx](deck.pptx). Both are exported from the working copy of the deck, which is edited in Claude.

The main slides follow the brief's four parts in order (requirements and scope, alternatives, example metrics, ongoing ownership). The deck is built from the [README](../../README.md); every slide has speaker notes, made to be read in real time. Each note holds only a time cue (⏱, and ⏲ for a checkpoint), ▶ lines to read aloud, and, under a Q&A separator, ↪ likely questions with • short answers that need no other document. The numbers on the metric slides are the prototype's real output (`metrics.*` tables, equal to `expected/`).

## Plan for 90 minutes

| Minutes | What |
|---|---|
| About 5 | Hellos |
| About 50 | Slides 1 to 20 with questions along the way (about 30 minutes of my own talking): the brief, proposal, keep/replace/retire, alternatives (all managed, nothing self-hosted), architecture, dbt model lineage (where Amplitude's data meets app and billing data), identity example and its real-life cases (slide 9), three metrics, the metrics in MetricFlow (slide 13), how the numbers are checked (slide 14), the saved output of `make demo` as proof it runs (slide 15), how the agent works, with what it reads, what it can reach and two of its real answers (slide 16), the one answer that was wrong at first and how it was traced and fixed (slide 17), ownership, assumptions, checks before committing. Nothing runs live. Each note opens with a time cue (⏱), and four notes carry a checkpoint (⏲: by 10, 22, 34 and 50 minutes) that says what to shorten if running late |
| About 28 | Open discussion from slide 21, a numbered menu of the five answer slides beside three questions for Hops. The answer slides: cost (22), if requirements change (23), managed or self-hosted, part by part (24), known limits and weak points (25), revenue when pricing is prepaid credits (26). Slides 5 and 19 each end with a one-line offer of the matching answer slide. Other topics are answered from the speaker notes and the decision records |
| About 7 | Wrap-up and my questions: two questions about the role, from the notes of slide 21 |

[demo-output.txt](demo-output.txt) is the saved output of `make demo`, captured on 2026-12-16 (shown on slide 15).

[agent-answers.txt](agent-answers.txt) is the agent's full answers to four test questions, asked on 2026-12-17 through Claude Code with its own file and command tools off, so only the skill and the read-only connector were in use (slide 16 shows two of them, shortened). The first answer to question 1 led with 64 and kept 69 in a caveat; slide 17 tells that story, and the full first answer is at the end of the file.

## Before the interview

1. Ask the agent the four questions yourself once ([demo-setup.md](demo-setup.md), section 2), so the story on slide 17 is first-hand.
2. Do one timed rehearsal and replace the estimated ⏱ and ⏲ times in the notes with your own. Say slide 17 aloud twice.

[check_note_refs.py](check_note_refs.py) checks that every "slide N “headline”" pointer in the speaker notes still matches the slide order. It is run before each deck update and each PDF/PPTX export: `python3 docs/presentation/check_note_refs.py <deck project folder>`.
