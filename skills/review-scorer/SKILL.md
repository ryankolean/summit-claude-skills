---
name: review-scorer
description: >
  Rules-based Google review scorer and reply workflow for a restaurant, bar or tasting-room client.
  Code scores every review the same way every time (0 to 100, positive, mixed or negative), lists
  what went well and what to fix by category, flags 3-star-or-lower reviews for a same-day
  take-action email to the owner, tracks the 24-hour reply target, writes one-line replies to
  rating-only reviews, and builds the weekly and monthly update. Claude only drafts replies to
  reviews that have words.
when_to_use: >
  Triggers on "set up review tracking for <client>", "score these reviews", "review scorer",
  "weekly review run", "which reviews need a reply", "review digest for <owner>", or when adding
  a new Summit client that wants its Google reviews watched and answered.
---

# Review Scorer

A kit of plain Python 3 (standard library only) plus one Google Apps Script. No AI judges a
review: the rules in `rules.json` and `RULES.md` do, so the same review always gets the same
score. Full setup steps are in `README.md`; every rule is explained in `RULES.md`.

## Rules for Claude

1. Never put client data in this repository. A client's kit (its `client.json`, `tracker.json`,
   labelled reviews and outputs) lives in that client's own private folder. `examples/demo/` here
   is a made-up restaurant.
2. Make a client kit with `python3 new_client.py DEST --business "Name" --owner FirstName`.
   Re-running it on an existing kit updates the code and shared rules and keeps the client's files.
3. Client-only words (menu items, local phrases) go in that kit's `client.json`, never in the shared
   `rules.json`. Change `rules.json` only here, then run `python3 tests/run_tests.py`.
4. Reading reviews is read only: reply to no review, change no listing, sign in to nothing. The
   weekly full-text read uses Google's public reviews in Claude's own browser. If Google shows a
   sign-in wall or a human check, stop and say so.
5. Replies are posted by a person, never by Claude. Claude drafts replies to reviews with words, in
   the client's voice as `client.json` and the client's agreed checklist describe.
6. The take-action alert script (`apps-script/`) runs in the Google account that receives Google's
   review alert emails. Build it with `make_alert_script.py`; it starts in test mode. Install it,
   turn off test mode, or send any email only on the account owner's explicit yes.

## The weekly run

1. `sh run.sh alerts.json` with the week's Google review alert emails.
2. `sh run.sh read.json --full` with the weekly full-text read (shape in `ingest_full.py`).
3. Read the countdown it prints: low-star reviews first, then anything past 24 hours. Draft the
   replies that need words; rating-only reviews already have a one-line draft.
4. `python3 tracker.py digest --days 7` (or `--days 30`) for the owner's update.

## Checks

`python3 tests/run_tests.py` holds the shared rules to each labelled set's baseline, checks that two
runs give byte-identical output, and tests the alert reader, the weekly-read matching, the
rating-only drafts and, when node is installed, the alert script against a fake Gmail.
