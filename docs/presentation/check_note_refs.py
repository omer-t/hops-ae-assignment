"""Check that every 'slide N “Headline”' in the speaker notes points to the slide with that headline.

Usage: python3 check_note_refs.py <deck project folder holding deck.json and slides/>
Run before each deck publish and each PDF/PPTX refresh. Exits 1 on any mismatch.
"""
import html, json, re, sys
from pathlib import Path

root = Path(sys.argv[1])
order = json.loads((root / "deck.json").read_text())["order"]
heads, notes = {}, {}
for n, sid in enumerate(order, 1):
    t = (root / "slides" / f"{sid}.html").read_text()
    h = re.search(r"<h[12][^>]*>(.*?)</h[12]>", t, re.S)
    heads[n] = html.unescape(re.sub(r"<[^>]+>", "", h.group(1))).strip() if h else ""
    a = re.search(r"<aside>(.*?)</aside>", t, re.S)
    notes[n] = html.unescape(a.group(1)) if a else ""
bad = 0
for n, text in notes.items():
    for m in re.finditer(r"slide (\d+)(?: “([^”]+)”)?", text):
        ref, title = int(m.group(1)), m.group(2)
        if title is None:
            print(f"slide {n} ({order[n-1]}): 'slide {ref}' has no headline"); bad += 1
        elif heads.get(ref) != title:
            print(f"slide {n} ({order[n-1]}): 'slide {ref} “{title}”' but slide {ref} is “{heads.get(ref)}”"); bad += 1
print("OK: all note references match" if not bad else f"{bad} bad reference(s)")
sys.exit(1 if bad else 0)
