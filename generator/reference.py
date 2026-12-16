"""Definitions shared by the generator's answer key and the dbt seeds (dbt reads these CSVs as seeds from generator/reference, see seed-paths)."""
import csv
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlparse

REF = Path(__file__).parent / "reference"


@lru_cache(maxsize=None)
def _read(name):
    with open(REF / name, newline="") as f:
        return tuple(csv.DictReader(f))


def event_catalog():
    """event_text -> flags. meaningful = counts as active; key = key action; lifecycle = not product usage."""
    return {r["event_text"]: {"meaningful": r["is_meaningful"] == "true", "key": r["is_key_action"] == "true",
                              "lifecycle": r["is_lifecycle"] == "true"} for r in _read("event_catalog.csv")}


def classify_touch(utm_source, utm_medium, referrer):
    """Channel of a page view: UTM rule first, then referrer domain, else direct."""
    s, m = (utm_source or "").strip().lower(), (utm_medium or "").strip().lower()
    rules = _read("channel_mapping.csv")
    for r in rules:
        if r["match_type"] == "utm" and (s, m) == (r["source"], r["medium"]):
            return r["channel"]
    dom = urlparse(referrer or "").netloc.lower().removeprefix("www.")
    for r in rules:
        if r["match_type"] == "referrer_domain" and r["source"] == dom:
            return r["channel"]
    return "direct"
