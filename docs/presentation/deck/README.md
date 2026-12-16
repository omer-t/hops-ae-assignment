# Deck backup

An offline copy of the interview deck. The main copy is the Claude Slides deck (link in [../README.md](../README.md)); edit there, then refresh this copy.

| File | What it is |
|---|---|
| [deck.pdf](deck.pdf) | All 26 slides, for presenting or sharing without Claude |
| [deck.html](deck.html) | The same slides; open in any browser (Print → Save as PDF also works) |
| [speaker-notes.md](speaker-notes.md) | The speaker notes of every slide, in order |
| `deck.json`, `deck.css`, `slides/*.html` | The deck's source files, copied as they are. They can be loaded into a new Slides deck or edited by hand |

## Refresh after editing the deck

1. Copy the deck's `project/deck.json`, `project/deck.css` and `project/slides/*.html` over the files here (in a Claude session: read them from the artifact).
2. Run `node build.js --pdf` in this folder. It rewrites `deck.html` and `speaker-notes.md`, and `deck.pdf` when Playwright is installed (without `--pdf` it needs only Node).
3. Commit.

An editable PowerPoint comes only from the Slides deck itself: Share → Export → PowerPoint, then save it here as `deck.pptx`.

Saved from deck version 1797370979-463c on 2026-12-16.
