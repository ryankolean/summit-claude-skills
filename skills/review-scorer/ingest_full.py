#!/usr/bin/env python3
"""Turn the weekly full-text read of a client's public Google reviews into a reviews file
for scorer.py. Python 3 standard library only. No AI: the same file always gives the
same output.

The weekly read (Ryan, Dec 9, 2026): Claude opens the client's public Google reviews in
its own cloud browser, sorted by newest, signed in to nothing, and copies each review
from the last few weeks into a file shaped like this:

  {"read_at": "2026-12-14T14:00:00Z",
   "reviews": [{"author": "Jane Doe", "stars": 5, "age": "2 days ago",
                "text": "Full review text...", "owner_replied": false}]}

"age" is what Google shows beside the review ("a day ago", "3 weeks ago", "a month
ago"). An exact "date" can be given instead. "owner_replied" is true when the public
page shows a response from the owner under the review.

Output: {"reviews": [...]} with id, date, date_precision, full text, stars and
owner_replied. tracker.py matches each one to the same review from the alert emails by
the reviewer's name and the date, so one review never shows up twice.

Usage: python3 ingest_full.py read.json --out reviews.json
"""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone

from ingest_alerts import slug

UNITS = {"minute": (timedelta(minutes=1), "day"), "hour": (timedelta(hours=1), "day"),
         "day": (timedelta(days=1), "day"), "week": (timedelta(weeks=1), "week"),
         "month": (timedelta(days=30), "month"), "year": (timedelta(days=365), "year")}


def parse_iso(s):
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def from_age(age, read_at):
    """'3 weeks ago' -> (date, precision). Unknown wording -> (None, None)."""
    low = (age or "").lower().replace("edited", "").strip()
    if low in ("new", "just now", "today"):
        return read_at, "day"
    if low == "yesterday":
        return read_at - timedelta(days=1), "day"
    m = re.match(r"^(a|an|one|\d+)\s+(minute|hour|day|week|month|year)s?\s+ago$", low)
    if not m:
        return None, None
    n = 1 if m.group(1) in ("a", "an", "one") else int(m.group(1))
    step, precision = UNITS[m.group(2)]
    if m.group(2) == "day" and n > 6:
        precision = "week"
    return read_at - n * step, precision


def convert(data):
    read_at = parse_iso(data["read_at"])
    out, seen = [], set()
    for rv in data.get("reviews", []):
        author = (rv.get("author") or "").strip()
        if rv.get("date"):
            when, precision = parse_iso(rv["date"]), "day"
        else:
            when, precision = from_age(rv.get("age"), read_at)
        text = (rv.get("text") or "").strip()
        day = when.strftime("%Y-%m-%d") if when else "undated"
        rid = "%s-%s" % (slug(author), day)
        if rid in seen:
            continue
        seen.add(rid)
        out.append({
            "id": rid, "author": author, "stars": rv.get("stars"), "text": text,
            "rating_only": not text,
            "date": when.strftime("%Y-%m-%dT%H:%M:%SZ") if when else None,
            "date_precision": precision, "source": "google-public", "truncated": False,
            "reply_link": None, "owner_replied": bool(rv.get("owner_replied")),
        })
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("read")
    ap.add_argument("--out", default="reviews.json")
    a = ap.parse_args(argv)
    with open(a.read) as f:
        data = json.load(f)
    reviews = convert(data)
    with open(a.out, "w") as f:
        json.dump({"reviews": reviews}, f, indent=2, ensure_ascii=False)
    undated = sum(1 for r in reviews if not r["date"])
    print("Read %d reviews from the weekly read -> %s (%d undated)" % (len(reviews), a.out, undated))
    return 0


if __name__ == "__main__":
    sys.exit(main())
