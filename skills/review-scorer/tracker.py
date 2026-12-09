#!/usr/bin/env python3
"""Review tracker: the countdown of unanswered reviews, the 24-hour checks and the
weekly or monthly update for the owner, all worked out by code from one tracker file.
Python 3 standard library only. No AI.

Usage:
  python3 tracker.py add out/results.json            # add or refresh scored reviews
  python3 tracker.py draft REVIEW_ID drafts/x.txt     # note that a reply draft is ready
  python3 tracker.py quickdrafts                      # one-line drafts for rating-only reviews
  python3 tracker.py posted REVIEW_ID [--at ISO]      # the reply was posted
  python3 tracker.py waiting REVIEW_ID                # low-star draft sent to the owner
  python3 tracker.py handled REVIEW_ID                # the owner handled a low-star review
  python3 tracker.py noreply REVIEW_ID                # decided not to reply
  python3 tracker.py status [--now ISO]               # countdown, overdue, reminders due
  python3 tracker.py digest --days 7 [--now ISO]      # weekly update text (30 for monthly)
  python3 tracker.py export tracker.csv               # one row per review, for the sheet

Options: --file tracker.json (default: tracker.json beside this script).
Names: client.json beside this script (business, owner, poster).
Rules: rules.json "tracker" section (freshness target in hours).
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))


def now_utc(s=None):
    return parse(s) if s else datetime.now(timezone.utc)


def parse(s):
    if not s:
        return None
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def iso(d):
    return d.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load(path):
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {"reviews": {}}


def save(path, data):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(tmp, path)


def client():
    path = os.path.join(HERE, "client.json")
    c = json.load(open(path)) if os.path.exists(path) else {}
    return {"business": c.get("business") or "Our", "owner": c.get("owner") or "the owner",
            "poster": c.get("poster") or "us"}


def label(cat):
    """Category name as written in rules.json and client.json, such as "Service and staff"."""
    with open(os.path.join(HERE, "rules.json")) as f:
        labels = json.load(f).get("category_labels", {})
    cpath = os.path.join(HERE, "client.json")
    if os.path.exists(cpath):
        labels.update(json.load(open(cpath)).get("category_labels", {}))
    return labels.get(cat, cat)


def target_hours():
    with open(os.path.join(HERE, "rules.json")) as f:
        return json.load(f).get("tracker", {}).get("freshness_hours", 24)


def first_name(author):
    parts = (author or "").split()
    return parts[0] if parts and len(parts[0]) > 1 else ""


def fill(line, author):
    """Put the reviewer's first name in; drop it cleanly when there's no usable name."""
    first = first_name(author)
    if first:
        return line.replace("{first}", first)
    line = line.replace(", {first}", "").replace("{first}, ", "")
    return line[:1].upper() + line[1:]


def cmd_quickdrafts(data, a):
    """Rating-only reviews (Ryan, Dec 9): 4-5 stars get a one-line thank-you, 3 or less one line
    inviting them to say what fell short. Lines rotate so no two in a row read the same."""
    cpath = os.path.join(HERE, "client.json")
    bank = json.load(open(cpath)).get("rating_only_replies", {}) if os.path.exists(cpath) else {}
    used = data.setdefault("quickdraft_next", {"high": 0, "low": 0})
    made = 0
    for r in sorted(data["reviews"].values(), key=lambda r: (r.get("date") or "", r["id"])):
        if not r.get("rating_only") or r["status"] != "new" or r.get("stars") is None:
            continue
        kind = "high" if r["stars"] >= 4 else "low"
        lines = bank.get(kind) or []
        if not lines:
            print("No %s rating-only lines in client.json; %s left for a hand draft" % (kind, r["id"]))
            continue
        r["draft_text"] = fill(lines[used[kind] % len(lines)], r.get("author"))
        used[kind] += 1
        r["status"] = "drafted"
        made += 1
        print("%s (%d stars): %s" % (r["id"], r["stars"], r["draft_text"]))
    print("%d one-line drafts made" % made)


def is_low(r):
    return r.get("stars") is not None and r["stars"] <= 3 or bool(r.get("alert"))


def open_reviews(data):
    return [r for r in data["reviews"].values() if r["status"] not in ("posted", "no reply")]


# How far apart two dates can be and still be the same review, by how exact the newer date is.
# The weekly read only knows "3 weeks ago", so its dates are rough.
WINDOW_DAYS = {None: 2, "day": 3, "week": 10, "month": 45, "year": 400}


def split_id(rid):
    """'jane-doe-2026-12-07' -> ('jane-doe', '2026-12-07'); ids from the reader and the weekly read."""
    m = re.match(r"^(.*)-(\d{4}-\d{2}-\d{2}|undated)$", rid or "")
    return (m.group(1), m.group(2)) if m else (rid, None)


def match(data, res):
    """The tracker key for this result: the same id, or the same reviewer close enough in time."""
    if res["id"] in data["reviews"]:
        return res["id"]
    who = split_id(res["id"])[0]
    when = parse(res.get("date"))
    best, gap = None, None
    for key in sorted(data["reviews"]):
        r = data["reviews"][key]
        if split_id(key)[0] != who:
            continue
        if res.get("stars") and r.get("stars") and res["stars"] != r["stars"]:
            continue
        then = parse(r.get("date"))
        if not when or not then:
            continue
        d = abs((when - then).total_seconds()) / 86400
        if d <= WINDOW_DAYS.get(res.get("date_precision"), 2) and (gap is None or d < gap):
            best, gap = key, d
    return best or res["id"]


def cmd_add(data, a):
    with open(a.results) as f:
        results = json.load(f)
    added = 0
    for res in results:
        key = match(data, res)
        keep = data["reviews"].get(key, {})
        rec = {k: res.get(k) for k in ("id", "author", "date", "stars", "score", "sentiment", "text",
                                       "reply_link", "alert", "check", "praised_categories",
                                       "flagged_categories", "rating_only", "truncated", "source")}
        rec["id"] = key
        rec["praised"] = [{"category": p["category"], "phrase": p["phrase"]} for p in res.get("praised", [])]
        rec["flagged"] = [{"category": x["category"], "kind": x["kind"], "phrase": x["phrase"]} for x in res.get("flagged", [])]
        if keep:
            # An alert email's date and reply link are exact; the weekly read has neither.
            for k in ("date", "reply_link", "stars", "source"):
                if keep.get(k) and (not rec.get(k) or res.get("date_precision") not in (None, "day")):
                    rec[k] = keep[k]
            # A cut-short alert text never replaces the full text from the weekly read.
            if rec.get("truncated") and keep.get("text") and not keep.get("truncated"):
                for k in ("text", "score", "sentiment", "praised", "flagged", "praised_categories",
                          "flagged_categories", "check", "truncated", "rating_only"):
                    rec[k] = keep.get(k)
        for k in ("status", "draft", "draft_text", "posted_at", "handled_at", "added_at", "reply_seen"):
            if k in keep:
                rec[k] = keep[k]
        rec.setdefault("status", "new")
        rec.setdefault("added_at", iso(now_utc(a.now)))
        if res.get("owner_replied"):
            rec["reply_seen"] = True
            if rec["status"] in ("new", "drafted") or rec["status"].startswith("waiting on"):
                rec["status"] = "posted"
                rec.setdefault("posted_at", None)
        if not keep:
            added += 1
        data["reviews"][key] = rec
    print("%d new, %d refreshed" % (added, len(results) - added))


def set_status(data, key, status, a, field=None, value=None):
    if key not in data["reviews"]:
        sys.exit("No review %s in the tracker" % key)
    r = data["reviews"][key]
    r["status"] = status
    if field:
        r[field] = value
    print("%s: %s" % (key, status))


def hours_open(r, now):
    start = parse(r.get("date")) or parse(r.get("added_at"))
    return (now - start).total_seconds() / 3600 if start else None


def cmd_status(data, a):
    now = now_utc(a.now)
    t = target_hours()
    rows = sorted(open_reviews(data), key=lambda r: (not is_low(r), -(hours_open(r, now) or 0)))
    print("Unanswered reviews: %d" % len(rows))
    for r in rows:
        h = hours_open(r, now)
        flags = []
        if is_low(r):
            flags.append("LOW STAR, take action")
        if h is not None and h > t:
            flags.append("past %dh" % t)
        print("- %s, %s stars, %s, open %s: %s%s" % (
            r["id"], r.get("stars") if r.get("stars") is not None else "?", r["status"],
            "%.0fh" % h if h is not None else "?", ", ".join(flags) or "on time",
            "\n  reply page: %s" % r["reply_link"] if r.get("reply_link") else "\n  reply page: no alert email yet, so reply from the Reviews list in Google Business Profile"))
        if r.get("draft_text"):
            print("  draft: %s" % r["draft_text"])
    due = [r["id"] for r in rows if is_low(r) and (hours_open(r, now) or 0) > t and r["status"] != "handled"]
    c = client()
    print("Reminders due to %s and %s: %s" % (c["owner"], c["poster"], ", ".join(due) if due else "none"))


def ranked(counter, n=None):
    """Most common first; ties in name order, so the output never depends on Python's hash seed."""
    return sorted(counter.items(), key=lambda kv: (-kv[1], str(kv[0])))[:n]


def cmd_digest(data, a):
    now = now_utc(a.now)
    since = now - timedelta(days=a.days)
    t = target_hours()
    allr = list(data["reviews"].values())
    new = [r for r in allr if (parse(r.get("date")) or now) >= since]
    posted = [r for r in allr if r.get("posted_at") and parse(r["posted_at"]) >= since]
    waiting = open_reviews(data)
    stars = [r["stars"] for r in new if r.get("stars") is not None]
    L = ["%s reviews, %s to %s" % (client()["business"], since.strftime("%b %-d"), now.strftime("%b %-d")), ""]
    L.append("New reviews: %d%s" % (len(new), (", average %.1f stars" % (sum(stars) / len(stars))) if stars else ""))
    mix = Counter(r["sentiment"] for r in new)
    if new:
        L.append("Positive %d, mixed %d, negative %d" % (mix["positive"], mix["mixed"], mix["negative"]))
    pc = Counter(c for r in new for c in r.get("praised_categories", []) if c != "overall")
    fc = Counter(c for r in new for c in {x["category"] for x in r.get("flagged", [])
                                         if x["kind"] in ("complaint", "suggestion") and x["category"] != "overall"})
    if pc:
        L.append("Guests praised: " + ", ".join("%s (%d)" % (label(c), n) for c, n in ranked(pc, 5)))
    if fc:
        L.append("Guests flagged: " + ", ".join("%s (%d)" % (label(c), n) for c, n in ranked(fc, 5)))
    quotes = []
    for r in sorted(new, key=lambda r: r.get("score", 0)):
        for x in r.get("flagged", [])[:1]:
            if x["kind"] != "sub-rating":
                quotes.append("To look at (%s): \"%s\"" % (label(x["category"]), x["phrase"]))
    for r in sorted(new, key=lambda r: -r.get("score", 0)):
        for p in r.get("praised", [])[:1]:
            quotes.append("Went well (%s): \"%s\"" % (label(p["category"]), p["phrase"]))
    if quotes:
        L.append("")
        L += ["- " + q for q in quotes[:6]]
    L.append("")
    L.append("Replies posted: %d. Still waiting: %d." % (len(posted), len(waiting)))
    low = [r for r in allr if is_low(r) and (parse(r.get("date")) or now) >= since]
    for r in low:
        L.append("Take-action review from %s: %s" % (r.get("author") or r["id"], r["status"]))
    fresh = [(parse(r["posted_at"]) - parse(r["date"])).total_seconds() / 3600
             for r in posted if r.get("date")]
    if fresh:
        on_time = sum(1 for h in fresh if h <= t)
        L.append("Time to reply: average %.0f hours; %d of %d within %d hours." % (
            sum(fresh) / len(fresh), on_time, len(fresh), t))
    print("\n".join(L))


def cmd_export(data, a):
    cols = ["id", "date", "author", "stars", "score", "sentiment", "status", "praised_categories",
            "flagged_categories", "alert", "check", "draft", "draft_text", "posted_at", "reply_link", "text"]
    with open(a.csv, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in sorted(data["reviews"].values(), key=lambda r: r.get("date") or ""):
            w.writerow(["; ".join(r.get(c) or []) if isinstance(r.get(c), list) else r.get(c) for c in cols])
    print("Wrote %s" % a.csv)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=os.path.join(HERE, "tracker.json"))
    ap.add_argument("--now")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("add"); p.add_argument("results")
    p = sub.add_parser("draft"); p.add_argument("id"); p.add_argument("path")
    sub.add_parser("quickdrafts")
    p = sub.add_parser("posted"); p.add_argument("id"); p.add_argument("--at")
    p = sub.add_parser("waiting"); p.add_argument("id")
    p = sub.add_parser("handled"); p.add_argument("id")
    p = sub.add_parser("noreply"); p.add_argument("id")
    sub.add_parser("status")
    p = sub.add_parser("digest"); p.add_argument("--days", type=int, default=7)
    p = sub.add_parser("export"); p.add_argument("csv")
    a = ap.parse_args(argv)
    data = load(a.file)
    n = iso(now_utc(a.now))
    if a.cmd == "add":
        cmd_add(data, a)
    elif a.cmd == "draft":
        set_status(data, a.id, "drafted", a, "draft", a.path)
    elif a.cmd == "quickdrafts":
        cmd_quickdrafts(data, a)
    elif a.cmd == "posted":
        set_status(data, a.id, "posted", a, "posted_at", a.at or n)
    elif a.cmd == "waiting":
        set_status(data, a.id, "waiting on " + client()["owner"], a)
    elif a.cmd == "handled":
        set_status(data, a.id, "handled", a, "handled_at", n)
    elif a.cmd == "noreply":
        set_status(data, a.id, "no reply", a)
    elif a.cmd == "status":
        return cmd_status(data, a)
    elif a.cmd == "digest":
        return cmd_digest(data, a)
    elif a.cmd == "export":
        return cmd_export(data, a)
    save(a.file, data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
