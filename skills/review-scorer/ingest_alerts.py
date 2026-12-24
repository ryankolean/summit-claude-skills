#!/usr/bin/env python3
"""Turn Google Business Profile review alert emails into a reviews file for scorer.py.
Python 3 standard library only. No AI: the same email always gives the same output.

Input: a JSON file holding a list of messages, each with "id", "date" and
"plaintextBody" (the shape Gmail's get_thread returns), or {"messages": [...]}.
Output: {"reviews": [...]} with author, stars, text, rating_only, reply_link,
received date and the alert's message id.

Usage: python3 ingest_alerts.py alerts.json --out reviews.json

What the alert emails can and can't tell (checked Dec 9, 2026):
- A single-review alert says "you got a new N-star review", so the stars are known.
- A bundled alert only counts reviews per star level ("2 five-star reviews"). When
  every review in the bundle has the same stars, they are assigned; otherwise stars
  are left unknown and the scorer raises "stars unknown: open the review to check".
- Review text is cut after a line or two (ends in "..."). The weekly full-text read
  (ingest_full.py) replaces it, and fills in stars a mixed bundle left unknown.
- Each review has its own "Reply to review" link, which opens that review's reply page.
"""
import argparse
import json
import re
import sys

WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5}
MARKERS = ("we'll let", "we’ll let", "reviews can provide", "replying to reviews")


def clean_link(url):
    # keep the page address, drop Google's click-tracking parameter
    return re.sub(r"[&?]trk=[^&>\s]*", "", url)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def parse_message(msg):
    body = (msg.get("plaintextBody") or "").replace("\r\n", "\n")
    paras = [p.strip() for p in re.split(r"\n\s*\n", body)]
    single = re.search(r"you got a new (\d)-star review", body, re.I)
    levels = {WORDS.get(w.lower(), None) for _, w in
              re.findall(r"\b(\d+) (one|two|three|four|five)-star reviews?\b", body, re.I)}
    levels.discard(None)
    reviews, block = [], []
    for p in paras:
        low = p.lower()
        if low.startswith("reply to review"):
            m = re.search(r"<(https://business\.google\.com/[^>]+)>", p)
            if block:
                author = block[0].replace("\n", " ").strip()
                text = " ".join(block[1:]).replace("\n", " ").strip()
                rating_only = (not text) or text.lower().startswith("this user only left a rating")
                reviews.append({"author": author, "text": "" if rating_only else text,
                                "rating_only": rating_only,
                                "reply_link": clean_link(m.group(1)) if m else None})
            block = []
        elif "<http" in p or low.startswith(MARKERS) or not p:
            block = []
        else:
            block.append(p)
    if single and len(reviews) == 1:
        stars = int(single.group(1))
    elif len(levels) == 1:
        stars = levels.pop()
    else:
        stars = None
    day = (msg.get("date") or "")[:10]
    for r in reviews:
        r["stars"] = stars
        r["date"] = msg.get("date")
        r["source"] = "gmail-alert"
        r["alert_message_id"] = msg.get("id")
        r["truncated"] = r["text"].endswith("...") or r["text"].endswith("…")
        r["id"] = "%s-%s" % (slug(r["author"]), day)
    return reviews


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("alerts")
    ap.add_argument("--out", default="reviews.json")
    a = ap.parse_args(argv)
    with open(a.alerts) as f:
        data = json.load(f)
    msgs = data.get("messages", data) if isinstance(data, dict) else data
    reviews, seen = [], set()
    for m in msgs:
        for r in parse_message(m):
            if r["id"] not in seen:
                seen.add(r["id"])
                reviews.append(r)
    with open(a.out, "w") as f:
        json.dump({"reviews": reviews}, f, indent=2, ensure_ascii=False)
    unknown = sum(1 for r in reviews if r["stars"] is None)
    print("Read %d reviews from %d emails -> %s (%d with unknown stars)" % (len(reviews), len(msgs), a.out, unknown))
    return 0


if __name__ == "__main__":
    sys.exit(main())
