# Summit review scorer: template for every client

A rules-based kit that reads a client's Google reviews and says, the same way every time, how each review scores, what went well, what to fix, and which reviews need the owner today. No AI judges the reviews. Code also writes the one-line replies to rating-only reviews. The only step left to Claude is drafting replies to reviews with words.

Built first for a Summit restaurant client in December 2026 and saved as a Summit template on Dec 9, 2026.

## What's in a kit
- `scorer.py`: scores reviews from the rules (0 to 100, positive, mixed or negative), lists what went well and what to fix by category, and raises alerts and human checks.
- `rules.json` and `RULES.md`: the shared rules, as data and in plain words.
- `client.json`: this client's names (business, owner, who posts replies) and menu items.
- `ingest_alerts.py`: turns Google's review alert emails into a reviews file.
- `ingest_full.py`: turns the weekly full-text read of the public Google reviews into a reviews file.
- `tracker.py`: the countdown of unanswered reviews, the 24-hour checks, reminders, and the weekly and monthly update text.
- `apps-script/`: the take-action alert script (Google Apps Script) and the tool that builds it for a client.
- `run.sh`: the weekly run in one command.
- `tests/`: checks to run after any change.
- `examples/`: hand-labelled reviews the shared rules are checked against, one folder per set, each with a `baseline` the tests hold it to. `examples/demo/` is a made-up restaurant, so it is safe to share.

## Set up a new client
1. Make the kit:
   `python3 new_client.py /mnt/project-files/CLIENT/reviews/scorer --business "Client Name" --owner OwnerFirstName`
   (`--poster` defaults to Ryan.)
2. Write 5 to 8 one-line replies for rating-only reviews in `client.json` under `rating_only_replies` (thank-yous under `high`, invitations to say what fell short under `low`), in the client's voice. Then list the client's menu items in `client.json` under `items`, each mapped to `food` or `drink`. Use the words guests use ("fish tacos", "old fashioned").
3. Optional but worth it: save 20 to 30 of the client's public reviews as `test_reviews.json`, with every review under 5 stars, and hand-label them (see `examples/demo/test_reviews.json` for the shape). Then run `python3 tests/run_tests.py` and look at the client's score.
4. If a review scores wrong because of a word only this client's guests use, add it to `client.json` (`sentiment`, `topics`, `neutral` or `red_flags`), not to `rules.json`.
5. Weekly, in this order:
   - `sh run.sh alerts.json`, where alerts.json holds that week's Google review alert emails.
   - `sh run.sh read.json --full`, where read.json is the weekly read (below). It fills in the full text and stars the alert emails cut off, adds any review that had no alert, and marks reviews that already show a reply on Google.
6. Take-action emails: fill `owner_email` and `alert_match` (the business name as Google's alert emails write it) in `client.json`, then `python3 apps-script/make_alert_script.py`. That writes `apps-script/ReviewAlerts.gs`; its top comment has the install steps. It starts in test mode, so every email goes to the account running it until test mode is turned off. Install it only with Ryan's go-ahead.

## Take-action email rules
- 3 stars or less: the owner gets an email the same day with the review, its reply page and "How would you like to handle it? Once you tell me, I'll post the reply."
- A bundled alert that mixes star levels: if one of the levels is 3 or less, the owner gets all of that email's reviews, since Google doesn't say which is which.
- Reminder once the review is past the 24-hour target, then once a day, three at most, in the same email thread.
- Done: put the Gmail label Reviews/Handled on the email's thread after the reply is posted.
- Red-flag words in a 4 or 5 star review don't send the email (Ryan, Dec 9); they go to the human check.

## The weekly read
Ryan chose on Dec 9, 2026 to run it in Claude's own cloud browser, from Google's public reviews, because that needs no sign-in and no one's computer has to be on.
- Open the client's public Google reviews, sort by newest, and copy every review from the last three weeks into `read.json` in the shape `ingest_full.py` describes: name, stars, the age Google shows ("2 days ago"), the full text, and whether a reply from the owner shows under it.
- Read only: sign in to nothing, reply to nothing, and change nothing on the listing. Replies are still posted by hand from Google Business Profile.
- If Google stops showing the reviews to the cloud browser (a sign-in wall or a human check), stop and say so. The alert emails still cover the week; the read just fills in the full text.
- The public page shows "3 weeks ago", not a date, so the tracker matches the read to the alert emails by the reviewer's name, the stars and a date window (3 days for "days ago", 10 for weeks, 45 for months).

## Change the shared rules
`rules.json` is shared by every client. Change it in this template, run `python3 tests/run_tests.py`, then bring each client kit up to date with `python3 new_client.py THAT_KIT --business ... --owner ...`. That copies the latest code and shared rules and keeps the kit's own `client.json`, `tracker.json` and `test_reviews.json`.

## Limits to know
- Google's alert emails cut the review text short and, when one email bundles several reviews of different star levels, don't say who gave which. The weekly read fills both in; until it runs, those reviews are flagged to open and check.
- Two reviews by people with the same name within a few days could be matched as one. The weekly read keeps the alert's exact date and reply page when it matches.
- Sarcasm can fool word rules (one of the first client's 28 labelled reviews). The human check catches the usual signs: a high star rating with negative words, or a price complaint in a 4 or 5 star review.
- The categories fit restaurants, bars and tasting rooms. Another kind of business needs its own categories in `client.json`.
