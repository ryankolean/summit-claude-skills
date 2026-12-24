#!/usr/bin/env python3
"""Run after any change to rules.json, client.json or the code.

1. Reference check (every kit): the shared rules must still score each hand-labelled set in
   examples/ at least as well as the "baseline" in its test_reviews.json. examples/demo is a
   made-up restaurant.
2. Same-answer check: two runs must give byte-for-byte the same output.
3. Take-action rule: 3 stars or less alerts; a red-flag word at 4-5 stars only goes to the human check.
   The alert script is tested in node with a fake Gmail.
3b. Alert reader check: the sample Google alert emails still parse the same way.
3c. Weekly read check: a made-up weekly read merges with the alerts, one record per review.
4. Client check (when the kit has test_reviews.json with hand labels): prints how this
   client's own labelled reviews score. It reports, it doesn't fail, until you set
   "min_sentiment" in that file.
"""
import json, os, re, shutil, subprocess, sys, tempfile
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
tmp = tempfile.mkdtemp()
ok = True


def run(*a):
    subprocess.run([sys.executable, *a], cwd=D, check=True, stdout=subprocess.DEVNULL)


def graded(reviews, profile, out):
    run("scorer.py", reviews, "--profile", profile, "--out", out, "--grade")
    g = open(os.path.join(out, "grade.md")).read()
    sent = tuple(map(int, re.search(r"Sentiment matched: (\d+) of (\d+)", g).groups()))
    flags = tuple(map(int, re.search(r"Problem categories found: (\d+) of (\d+)", g).groups()))
    return sent, flags


# Every labelled set in examples/ must score at least as well as its baseline.
REFS = sorted(d for d in os.listdir(os.path.join(D, "examples"))
              if os.path.exists(os.path.join(D, "examples", d, "test_reviews.json")))
for name in REFS:
    data = json.load(open(os.path.join(D, "examples", name, "test_reviews.json")))
    base = data.get("baseline", {})
    sent, flags = graded("examples/%s/test_reviews.json" % name, "examples/%s/client.json" % name, os.path.join(tmp, "ref_" + name))
    if sent[0] < base.get("sentiment", sent[1] - 1): print("FAIL %s sentiment" % name, sent); ok = False
    if flags[0] < base.get("problem_categories", flags[1]): print("FAIL %s problem categories" % name, flags); ok = False

# The other checks use the made-up demo client.
DEMO = "examples/demo"

# Same input, same output: two runs under different Python hash seeds must match byte for byte.
outs = []
for seed in ("1", "2"):
    o = os.path.join(tmp, "seed" + seed)
    subprocess.run([sys.executable, "scorer.py", DEMO + "/test_reviews.json", "--profile",
                    DEMO + "/client.json", "--out", o], cwd=D, check=True, stdout=subprocess.DEVNULL,
                   env={**os.environ, "PYTHONHASHSEED": seed})
    outs.append([open(os.path.join(o, f), "rb").read() for f in sorted(os.listdir(o))])
if outs[0] != outs[1]: print("FAIL output changes between runs"); ok = False

# Take-action email is for 3 stars or less (Ryan, Dec 9). A red-flag word at 4-5 stars goes to the human check.
sys.path.insert(0, D)
import scorer
rules = scorer.Rules(json.load(open(os.path.join(D, "rules.json"))), json.load(open(os.path.join(D, DEMO, "client.json"))))
hi = scorer.score_review(rules, {"id": "t1", "stars": 5, "text": "Lovely night but I got sick after."})
lo = scorer.score_review(rules, {"id": "t2", "stars": 2, "text": "I got sick after."})
if hi["alert"] or not any("red-flag" in c for c in hi["check"]): print("FAIL red flag at 5 stars", hi["alert"], hi["check"]); ok = False
if not lo["alert"]: print("FAIL 2 stars should alert"); ok = False

# The alert script (Google Apps Script) is checked in node with a fake Gmail.
if shutil.which("node"):
    if subprocess.run(["node", "tests/test_alert_script.js"], cwd=D).returncode: print("FAIL alert script"); ok = False
else:
    print("Skipped the alert script check (node not installed)")

# Rating-only reviews get rotating one-line drafts (Ryan, Dec 9).
import tracker
tracker.HERE = os.path.join(D, DEMO)
data = {"reviews": {}}
for i, (who, st) in enumerate([("Morgan Sample", 5), ("Jo Lee", 5), ("D", 4), ("Sam Ray", 2)]):
    data["reviews"]["r%d" % i] = {"id": "r%d" % i, "author": who, "stars": st, "rating_only": True,
                                  "status": "new", "date": "2026-12-0%d" % (i + 1)}
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    tracker.cmd_quickdrafts(data, None)
d = [data["reviews"]["r%d" % i].get("draft_text", "") for i in range(4)]
bank = json.load(open(os.path.join(D, DEMO, "client.json")))["rating_only_replies"]
if d[0] == d[1] or "Morgan" not in d[0] or "{first}" in "".join(d) or not d[2][:1].isupper(): print("FAIL quickdrafts", d); ok = False
if not any(tracker.fill(l, "Sam Ray") == d[3] for l in bank["low"]): print("FAIL low-star quickdraft", d[3]); ok = False

run("ingest_alerts.py", "tests/sample_alerts.json", "--out", os.path.join(tmp, "a.json"))
a = json.load(open(os.path.join(tmp, "a.json")))["reviews"]
exp = [("casey-sample-2026-12-07", 5, False), ("morgan-sample-2026-11-26", 5, True),
       ("riley-sample-2026-11-26", 5, False), ("pat-example-2026-12-01", None, False), ("lee-example-2026-12-01", None, False)]
got = [(r["id"], r["stars"], r["rating_only"]) for r in a]
if got != exp: print("FAIL alert reader", got); ok = False
if any("trk=" in (r["reply_link"] or "") for r in a): print("FAIL tracking left in link"); ok = False

# Weekly read (Ryan, Dec 9: Claude's own cloud browser, Google's public reviews). Alerts first, then
# the read: each review must land once, the read's full text and stars fill in what the alert lacked,
# and a reply seen on Google marks the review posted.
tf = os.path.join(tmp, "tracker.json")
run("ingest_full.py", "tests/sample_full_read.json", "--out", os.path.join(tmp, "f.json"))
for src in ("a.json", "f.json"):
    o = os.path.join(tmp, "out_" + src)
    run("scorer.py", os.path.join(tmp, src), "--profile", DEMO + "/client.json", "--out", o)
    run("tracker.py", "--file", tf, "--now", "2026-12-08T15:00:00Z", "add", os.path.join(o, "results.json"))
t = json.load(open(tf))["reviews"]
want = {"casey-sample-2026-12-07", "morgan-sample-2026-11-26", "riley-sample-2026-11-26",
        "pat-example-2026-12-01", "lee-example-2026-12-01", "new-example-2026-12-06", "old-example-2026-09-09"}
pat, lee = t.get("pat-example-2026-12-01", {}), t.get("lee-example-2026-12-01", {})
if set(t) != want: print("FAIL weekly read matching", sorted(set(t) ^ want)); ok = False
elif pat.get("stars") != 2 or not pat.get("alert") or "40 minutes" not in pat.get("text", "") or not pat.get("reply_link"):
    print("FAIL weekly read did not fill the alert's gaps", pat); ok = False
elif lee.get("status") != "posted" or t["pat-example-2026-12-01"]["status"] != "new":
    print("FAIL reply seen on Google", lee.get("status")); ok = False
elif t["morgan-sample-2026-11-26"]["date"] != "2026-11-26T08:05:29Z":
    print("FAIL alert date should stay exact"); ok = False

own = os.path.join(D, "test_reviews.json")
if os.path.exists(own) and os.path.exists(os.path.join(D, "client.json")):
    data = json.load(open(own))
    revs = data["reviews"] if isinstance(data, dict) else data
    if any("expected" in r for r in revs):
        s, f = graded("test_reviews.json", "client.json", os.path.join(tmp, "own"))
        print("Client reviews: sentiment %d of %d, problem categories %d of %d (details: out/grade.md after a --grade run)" % (s + f))
        m = data.get("min_sentiment") if isinstance(data, dict) else None
        if m is not None and s[0] < m: print("FAIL client sentiment below", m); ok = False

print("All checks passed" if ok else "Some checks failed")
sys.exit(0 if ok else 1)
