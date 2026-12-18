# Interview presentation

Slide deck (21 slides): [deck.pdf](deck.pdf). The same deck with speaker notes: [deck.pptx](deck.pptx). Both are exported from the working copy of the deck, which is edited in Claude.

The main slides follow the brief's four parts in order (requirements and scope, alternatives, example metrics, ongoing ownership). The deck is built from the [README](../../README.md); every slide has speaker notes, made to be read in real time. Each note holds only a time cue (⏱, and ⏲ for a checkpoint), ▶ lines to read aloud, and, on most slides, under a Q&A separator, ↪ likely questions with • short answers that need no other document. Where a question is likely, the ▶ lines answer it up front, so some slides have no Q&A. The numbers on the metric slides are the prototype's real output (`metrics.*` tables, equal to `expected/`).

## Plan for 90 minutes

| Minutes | What |
|---|---|
| About 5 | Hellos |
| About 50 | Slides 1 to 20 with questions along the way (about 30 minutes of my own talking): the brief, proposal, keep/replace/retire, alternatives (all managed, nothing self-hosted), architecture, dbt model lineage (where Amplitude's data meets app and billing data), identity example and its real-life cases (slide 9), three metrics (slides 10 to 12), how the numbers are checked, with synthetic data and an answer key (slide 13), the saved output of `make demo` as proof it runs (slide 14), how the agent works, with what it reads and its real answers to four plain questions (slide 15), the one answer that was wrong at first and how it was traced and fixed (slide 16), the metrics in MetricFlow, shown as one worked example (slide 17), the checks on real data before switching off Amplitude (slide 18), ownership (slide 19), assumptions (slide 20). Nothing runs live. Each note opens with a time cue (⏱), and four notes carry a checkpoint (⏲: by 10, 22, 32 and 50 minutes) |
| About 28 | Open discussion from slide 21, the closing slide, which shows four topics to go deeper on and three questions for Hops. There are no separate answer slides: likely questions are answered from the speaker notes (↪ lines) and the decision records. The notes of slide 5 cover why not another tool and why not self-host; the notes of slide 20 cover which assumption matters most and where the cost numbers come from; the notes of slide 21 cover what was left out and what comes next, and list which slide to jump to for each topic |
| About 7 | Wrap-up and my questions: two of the three questions about the role in the notes of slide 21 |

[demo-output.txt](demo-output.txt) is the saved output of `make demo`, captured on 2026-12-16 (shown on slide 14).

[agent-answers.txt](agent-answers.txt) is the agent's full answers to four test questions, asked on 2026-12-17 through Claude Code with its own file and command tools off, so only the skill and the read-only connector were in use (slide 15 shows all four, shortened). The first answer to question 1 led with 64 and kept 69 in a caveat; slide 16 tells that story, and the full first answer is at the end of the file.

## Before the interview

1. Ask the agent the four questions yourself once ([demo-setup.md](demo-setup.md), section 2), so the story on slide 16 is first-hand.
2. Do one timed rehearsal and replace the estimated ⏱ and ⏲ times in the notes with your own. Say slide 16 aloud twice.

[check_note_refs.py](check_note_refs.py) checks that every "slide N “headline”" pointer in the speaker notes still matches the slide order. It is run before each deck update and each PDF/PPTX export: `python3 docs/presentation/check_note_refs.py <deck project folder>`.
