#!/usr/bin/env python3
"""Rules-based restaurant review scorer. Python 3 standard library only.

Every decision comes from rules.json (any restaurant or bar) plus the client's
client.json (its menu items and any extra words). Same input, same output, every
time. RULES.md explains the rules in plain words.

Usage:
  python3 scorer.py REVIEWS.json [--profile client.json] [--rules rules.json]
                    [--out DIR] [--grade]

REVIEWS.json is either a list of reviews or {"reviews": [...]}. Each review:
  {"id": "...", "stars": 1-5, "text": "...", optional "date", "author",
   "subratings": {"food": 1-5, "service": 1-5, "atmosphere": 1-5},
   optional "expected": {"sentiment", "flags", "praise"} for --grade}

Writes results.json, results.csv, results.md and summary.json to --out
(default: ./out), plus grade.md with --grade.
"""
import argparse
import csv
import json
import os
import re
import sys
from collections import Counter, OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))
WORD_RX = re.compile(r"__p\d+__|[a-z0-9$À-ɏ]+(?:'[a-z]+)?|[,()]")


def norm(s):
    return (s or "").replace("’", "'").replace("‘", "'").replace(
        "“", '"').replace("”", '"').replace("…", "...")


def literal_rx(term):
    body = r"\s+".join(re.escape(w) for w in term.split())
    return re.compile(r"(?<![a-z0-9'])" + body + r"(?![a-z0-9])")


class Rules:
    def __init__(self, rules, profile=None):
        profile = profile or {}
        rules = dict(rules)
        rules["category_labels"] = {**rules["category_labels"], **profile.get("category_labels", {})}
        rules["neutral"] = rules.get("neutral", []) + profile.get("neutral", [])
        rules["alert"] = {**rules["alert"], "red_flags": rules["alert"]["red_flags"] + profile.get("red_flags", []),
                          "red_flags_alert": profile.get("alert_on_red_flags", rules["alert"].get("red_flags_alert", False))}
        self.r = rules
        entries = OrderedDict()  # term -> {"topics": set, "w": int|None, "cat": str|None, "item": bool}

        def entry(term):
            key = term if term.startswith("re:") else norm(term).lower()
            return entries.setdefault(key, {"topics": set(), "w": None, "cat": None, "item": False})

        for cat, terms in rules["topics"].items():
            for t in terms:
                entry(t)["topics"].add(cat)
        for cat, terms in profile.get("topics", {}).items():
            for t in terms:
                entry(t)["topics"].add(cat)
        for t, cat in profile.get("items", {}).items():
            e = entry(t)
            e["topics"].add(cat)
            e["item"] = True
        for t, w, cat in rules["sentiment"] + profile.get("sentiment", []):
            e = entry(t)
            e["w"] = w
            e["cat"] = cat
            if cat:
                e["topics"].add(cat)
        for t in rules.get("neutral", []):
            entry(t)  # matched and consumed, no effect

        self.phrases, self.words, self.prefixes = [], {}, []
        regex_phrases, literal_phrases = [], []
        for term, e in entries.items():
            e["term"] = term
            if term.startswith("re:"):
                regex_phrases.append((re.compile(term[3:]), e))
            elif " " in term or "-" in term:
                literal_phrases.append((term, e))
            elif term.endswith("*"):
                self.prefixes.append((term[:-1], e))
            else:
                self.words[term] = e
        literal_phrases.sort(key=lambda x: -len(x[0]))
        self.phrases = regex_phrases + [(literal_rx(t), e) for t, e in literal_phrases]

        neg = rules["negation"]
        self.neg_words = set(neg["words"])
        self.neg_window = neg["window"]
        self.blockers = set(neg["blockers"])
        cw = "|".join(rules["contrast_words"])
        self.contrast_rx = re.compile(r"\s*,?\s*\b(?=(?:%s)\b)" % cw, re.I)
        self.suggest_rx = [re.compile(p) for p in rules["suggestion"]]
        self.red_flags = []
        for t in rules["alert"]["red_flags"]:
            if t.endswith("*"):
                self.red_flags.append((t, re.compile(r"\b" + re.escape(t[:-1]))))
            else:
                self.red_flags.append((t, literal_rx(t)))

    def lookup(self, tok):
        e = self.words.get(tok)
        if e is None:
            for p, pe in self.prefixes:
                if tok.startswith(p):
                    return pe
        return e

    def is_negator(self, tok):
        return tok in self.neg_words or tok.endswith("n't")


def split_clauses(rules, text):
    t = norm(text)
    out = []
    for sent in re.split(r"\.{2,}|[.!?;]+(?=\s|$|[\"')])|\n+", t):
        for c in rules.contrast_rx.split(sent):
            c = c.strip(" ,:-\"'")
            if re.search(r"[A-Za-z]", c):
                out.append(c)
    return out


def analyze_clause(rules, clause):
    t = " " + clause.lower() + " "
    ph = {}

    for rx, e in rules.phrases:
        def rep(m, e=e):
            k = "__p%d__" % len(ph)
            ph[k] = (e, m.group(0).strip())
            return " %s " % k
        t = rx.sub(rep, t)
    tokens = WORD_RX.findall(t)

    topics, items, hits, tpos = set(), [], [], []
    for i, tok in enumerate(tokens):
        if tok in ph:
            e, surface = ph[tok]
        else:
            e, surface = rules.lookup(tok), tok
        if not e:
            continue
        topics |= e["topics"]
        for c in e["topics"]:
            tpos.append((i, c))
        if e["item"]:
            items.append(surface)
        if e["w"]:
            w = e["w"]
            negated = False
            for j in range(i - 1, max(-1, i - 1 - rules.neg_window), -1):
                if tokens[j] in rules.blockers:
                    break
                if rules.is_negator(tokens[j]):
                    negated = True
                    break
            if negated:
                w = -w
            hits.append({"w": w, "cat": e["cat"], "word": surface, "negated": negated, "pos": i})
    # nearest topic for each general word (looked up after all topics are known)
    for h in hits:
        if not h["cat"]:
            cand = sorted((abs(p - h["pos"]), p, c) for p, c in tpos)
            h["nearest"] = cand[0][2] if cand else None
    suggestion = any(rx.search(clause.lower()) for rx in rules.suggest_rx)
    return topics, items, hits, suggestion


def trim(s, n):
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= n else s[: n - 3].rstrip() + "..."


def score_review(rules, rv):
    R = rules.r
    stars = rv.get("stars")
    stars = int(stars) if stars not in (None, "") else None
    text = (rv.get("text") or "").strip()
    rating_only = not text
    truncated = text.endswith("...") or text.endswith("…")
    praised, flagged = [], []
    P = C = 0
    if not rating_only:
        for clause in split_clauses(rules, text):
            topics, items, hits, suggestion = analyze_clause(rules, clause)
            phrase = trim(clause, R["phrase_chars"])
            pos_cats, neg_cats = set(), set()
            # A word tied to a category (slow -> wait) goes to that category. A general
            # word (great, frustrating) goes to every topic in the clause; but when the
            # clause also has category-tied words of the same sign, it goes to those
            # categories plus the topic nearest to it. No topic at all -> overall.
            tied = {1: {h["cat"] for h in hits if h["cat"] and h["w"] > 0},
                    -1: {h["cat"] for h in hits if h["cat"] and h["w"] < 0}}
            for h in hits:
                sign = 1 if h["w"] > 0 else -1
                if h["cat"]:
                    cats = {h["cat"]}
                elif tied[sign]:
                    cats = tied[sign] | ({h["nearest"]} if h.get("nearest") else set())
                else:
                    cats = topics or {"overall"}
                if h["w"] > 0:
                    P += h["w"]
                    pos_cats |= cats
                else:
                    C += -h["w"]
                    neg_cats |= cats
            for c in sorted(pos_cats):
                praised.append({"category": c, "phrase": phrase, "items": items})
            for c in sorted(neg_cats):
                flagged.append({"category": c, "kind": "complaint", "phrase": phrase, "items": items})
            if suggestion and not neg_cats:
                for c in sorted(topics or {"overall"}):
                    flagged.append({"category": c, "kind": "suggestion", "phrase": phrase, "items": items})

    text_cats = {f["category"] for f in flagged}
    for cat, v in (rv.get("subratings") or {}).items():
        if v <= 2 and cat not in text_cats:
            flagged.append({"category": cat, "kind": "sub-rating", "phrase": "Rated %s %d of 5" % (cat, v), "items": []})

    text_score = None if (P + C) == 0 else 2.0 * (P - C) / (P + C)
    if stars is None:  # a bundled alert email can hide which reviewer gave which stars
        star = None
        final = text_score if text_score is not None else 0.0
    else:
        star = R["star_points"][str(stars)]
        final = star if text_score is None else R["blend"]["star"] * star + R["blend"]["text"] * text_score
    score = int(round((final + 2) * 25))
    b = R["bands"]
    sentiment = "positive" if score >= b["positive_min"] else ("negative" if score < b["negative_below"] else "mixed")

    alert = []
    if stars is None:
        alert.append("stars unknown: open the review to check")
    elif stars <= R["alert"]["max_stars"]:
        alert.append("%d stars (3 or less)" % stars)
    low = norm(text).lower()
    words = [t.rstrip("*") for t, rx in rules.red_flags if rx.search(low)]
    # Ryan, Dec 9: the take-action email is for 3 stars or less only. A red-flag word in a
    # 4 or 5 star review goes to the human check instead, unless the client turns it on.
    if alert or R["alert"].get("red_flags_alert", False):
        alert += ["red-flag word: %s" % w for w in words]

    hc = R["human_check"]
    check = []
    if stars is None:
        pass
    elif text_score is not None and stars >= hc["high_stars_min"] and text_score < 0:
        check.append("words read more negative than the stars")
    if stars is not None and text_score is not None and stars <= hc["low_stars_max"] and text_score > 0:
        check.append("words read more positive than the stars")
    if stars is not None and stars >= hc["high_stars_min"] and any(f["category"] == "price" and f["kind"] == "complaint" for f in flagged):
        check.append("price complaint in a high-star review (possible sarcasm)")
    if not alert:
        check += ["red-flag word: %s (no take-action email at 4 or 5 stars)" % w for w in words]

    return OrderedDict([
        ("id", rv.get("id")), ("author", rv.get("author")), ("date", rv.get("date")),
        ("text", text), ("reply_link", rv.get("reply_link")), ("source", rv.get("source")),
        ("date_precision", rv.get("date_precision")), ("owner_replied", rv.get("owner_replied")),
        ("stars", stars), ("score", score), ("sentiment", sentiment),
        ("rating_only", rating_only), ("truncated", truncated),
        ("alert", alert), ("check", check),
        ("praised", praised), ("flagged", flagged),
        ("praised_categories", sorted({p["category"] for p in praised})),
        ("flagged_categories", sorted({f["category"] for f in flagged})),
        ("points", {"star": star, "praise_hits": P, "complaint_hits": C,
                    "text": None if text_score is None else round(text_score, 2)}),
    ])


def ranked(counter, n=None):
    """Most common first; ties in name order, so the output never depends on Python's hash seed."""
    return sorted(counter.items(), key=lambda kv: (-kv[1], str(kv[0])))[:n]


def summarize(rules, results):
    labels = rules.r["category_labels"]
    s = OrderedDict()
    s["reviews"] = len(results)
    known = [r["stars"] for r in results if r["stars"] is not None]
    s["average_stars"] = round(sum(known) / max(1, len(known)), 2)
    s["sentiment"] = dict(Counter(r["sentiment"] for r in results))
    s["alerts"] = [r["id"] for r in results if r["alert"]]
    s["human_check"] = [r["id"] for r in results if r["check"]]
    pc = Counter(c for r in results for c in r["praised_categories"] if c != "overall")
    # each category counts once per review
    fc = Counter(c for r in results for c in {f["category"] for f in r["flagged"]
                                              if f["kind"] == "complaint" and f["category"] != "overall"})
    sc = Counter(c for r in results for c in {f["category"] for f in r["flagged"] if f["kind"] == "suggestion"})
    s["praised"] = [{"category": labels.get(c, c), "reviews": n} for c, n in ranked(pc, None)]
    s["complaints"] = [{"category": labels.get(c, c), "reviews": n} for c, n in ranked(fc, None)]
    s["suggestions"] = [{"category": labels.get(c, c), "reviews": n} for c, n in ranked(sc, None)]
    ip = Counter(i.lower() for r in results for i in {x for p in r["praised"] for x in p["items"]})
    ifl = Counter(i.lower() for r in results for i in {x for f in r["flagged"] for x in f["items"]})
    s["items_praised"] = ranked(ip, 10)
    s["items_flagged"] = ranked(ifl, 10)
    return s


def grade(results, reviews):
    by_id = {r["id"]: r for r in results}
    rows, tot = [], Counter()
    for rv in reviews:
        exp = rv.get("expected")
        if not exp:
            continue
        r = by_id[rv["id"]]
        got_f = {f["category"] for f in r["flagged"] if f["kind"] in ("complaint", "suggestion") and f["category"] != "overall"}
        got_p = {c for c in r["praised_categories"] if c != "overall"}
        ef, ep = set(exp.get("flags", [])), set(exp.get("praise", []))
        row = {
            "id": rv["id"], "stars": r["stars"] or 0, "score": r["score"],
            "sentiment": r["sentiment"], "expected": exp["sentiment"],
            "sentiment_ok": r["sentiment"] == exp["sentiment"],
            "missed_flags": sorted(ef - got_f), "extra_flags": sorted(got_f - ef),
            "missed_praise": sorted(ep - got_p), "extra_praise": sorted(got_p - ep),
        }
        tot["n"] += 1
        tot["sent_ok"] += row["sentiment_ok"]
        tot["flags_exp"] += len(ef)
        tot["flags_hit"] += len(ef & got_f)
        tot["flags_extra"] += len(got_f - ef)
        tot["praise_exp"] += len(ep)
        tot["praise_hit"] += len(ep & got_p)
        tot["praise_extra"] += len(got_p - ep)
        rows.append(row)
    return rows, tot


def write_outputs(rules, results, summary, out):
    os.makedirs(out, exist_ok=True)
    labels = rules.r["category_labels"]
    with open(os.path.join(out, "results.json"), "w") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    with open(os.path.join(out, "results.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "stars", "score", "sentiment", "alert", "check", "praised", "flagged",
                    "flag phrases", "rating_only", "truncated"])
        for r in results:
            w.writerow([r["id"], r["stars"], r["score"], r["sentiment"], "; ".join(r["alert"]),
                        "; ".join(r["check"]), ", ".join(r["praised_categories"]),
                        ", ".join(r["flagged_categories"]),
                        " | ".join("%s: %s" % (x["category"], x["phrase"]) for x in r["flagged"]),
                        r["rating_only"], r["truncated"]])
    L = ["# Review scores", ""]
    for r in sorted(results, key=lambda x: (x["score"], x["id"] or "")):
        L.append("## %s, %s stars, score %d (%s)" % (r["id"], r["stars"] if r["stars"] is not None else "unknown", r["score"], r["sentiment"]))
        if r["rating_only"]:
            L.append("- Rating only, no text.")
        if r["truncated"]:
            L.append("- Text was cut off, so read the full review before relying on this.")
        if r["alert"]:
            L.append("- Alert: " + "; ".join(r["alert"]))
        if r["check"]:
            L.append("- Human check: " + "; ".join(r["check"]))
        for p in r["praised"]:
            L.append("- Went well, %s: \"%s\"" % (labels.get(p["category"], p["category"]), p["phrase"]))
        for x in r["flagged"]:
            kind = {"complaint": "To fix", "suggestion": "Suggestion", "sub-rating": "Low sub-rating"}[x["kind"]]
            L.append("- %s, %s: \"%s\"" % (kind, labels.get(x["category"], x["category"]), x["phrase"]))
        L.append("")
    with open(os.path.join(out, "results.md"), "w") as f:
        f.write("\n".join(L))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reviews")
    ap.add_argument("--rules", default=os.path.join(HERE, "rules.json"))
    ap.add_argument("--profile")
    ap.add_argument("--out", default="out")
    ap.add_argument("--grade", action="store_true")
    a = ap.parse_args(argv)
    with open(a.rules) as f:
        rj = json.load(f)
    prof = None
    if a.profile:
        with open(a.profile) as f:
            prof = json.load(f)
    rules = Rules(rj, prof)
    with open(a.reviews) as f:
        data = json.load(f)
    reviews = data["reviews"] if isinstance(data, dict) else data
    results = [score_review(rules, rv) for rv in reviews]
    summary = summarize(rules, results)
    write_outputs(rules, results, summary, a.out)
    print("Scored %d reviews -> %s" % (len(results), a.out))
    print(json.dumps(summary["sentiment"]), "alerts:", len(summary["alerts"]), "checks:", len(summary["human_check"]))
    if a.grade:
        rows, t = grade(results, reviews)
        L = ["# Scorer vs hand labels", ""]
        L.append("- Sentiment matched: %d of %d" % (t["sent_ok"], t["n"]))
        L.append("- Problem categories found: %d of %d (extra flags: %d)" % (t["flags_hit"], t["flags_exp"], t["flags_extra"]))
        L.append("- Praised categories found: %d of %d (extra praise: %d)" % (t["praise_hit"], t["praise_exp"], t["praise_extra"]))
        L.append("")
        L.append("| review | stars | score | got | expected | missed flags | extra flags | missed praise | extra praise |")
        L.append("|---|---|---|---|---|---|---|---|---|")
        for r in rows:
            L.append("| %s | %d | %d | %s | %s%s | %s | %s | %s | %s |" % (
                r["id"], r["stars"], r["score"], r["sentiment"], r["expected"],
                "" if r["sentiment_ok"] else " (miss)", ", ".join(r["missed_flags"]),
                ", ".join(r["extra_flags"]), ", ".join(r["missed_praise"]), ", ".join(r["extra_praise"])))
        with open(os.path.join(a.out, "grade.md"), "w") as f:
            f.write("\n".join(L) + "\n")
        print("\n".join(L[2:5]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
