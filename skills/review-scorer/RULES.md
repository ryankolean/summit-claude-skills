# Review scoring rules (Summit template)

These rules turn a review into a score, a label, what went well and what to fix. The scorer (`scorer.py`) applies them the same way every time, with no AI judgment. The word lists live in `rules.json` (shared by every client) and `client.json` (this client's menu items and any extra words). Change a list there and the scorer follows.

## 1. Stars
Stars are the guest's own verdict, so they carry half the score.

| Stars | Points |
|---|---|
| 5 | +2 |
| 4 | +1 |
| 3 | 0 |
| 2 | -1 |
| 1 | -2 |

## 2. Words
The review is cut into clauses at sentence ends and at contrast words (but, however, although, albeit, unfortunately), so "the fish was amazing but the wait was long" scores as two separate thoughts.

- Each praise word or phrase adds a point (amazing, delicious, friendly, will be back, can't wait, melts in your mouth).
- Each complaint word or phrase takes a point away (slow, overpriced, forgot, cramped, huge miss, left a lot to be desired, save your money).
- A "not", "no", "never" or "n't" word up to 5 words before flips it ("wasn't very good" counts as a complaint). A comma, a bracket or "and" stops the flip.
- Longer phrases are matched before single words, so "can't wait" counts as praise, "wait staff" counts as service, and "Old Bay" counts as nothing.
- Text score = 2 x (praise - complaints) / (praise + complaints), from -2 to +2.

## 3. Score and label
- With text: score = half the star points + half the text score. Rating only, or text with no praise or complaint words: stars alone.
- Shown as 0 to 100: (points + 2) x 25.
- Positive: 70 or more. Mixed: 40 to 69. Negative: under 40.

## 4. What went well and what to fix
Each praise or complaint lands in a category:

- Food (dishes are named from the client's menu list in client.json)
- Drinks
- Service and staff
- Wait and pace (including reservation waits)
- Price and value
- Atmosphere and space (seating, noise, bathroom)
- Menu range and concept
- Catering and events
- Overall experience (words like experience, evening, night, visit, or nothing more specific named)

How a word finds its category:
- Some words belong to one category on their own: slow is Wait, overpriced is Price, cramped is Atmosphere, friendly is Service.
- A general word (great, frustrating) goes to the categories named in the same clause. If the clause also has a category word of the same kind, it goes there plus the nearest topic.
- The guest's own clause is kept as the phrase, so the report shows their words.

Suggestions: a clause with "my advice", "need to", "should", "wish", "rethink", "had we known", "would have been", "hope they", "if only" or "please" is listed as a suggestion for its category, unless the same clause is already a complaint there. Suggestions don't change the score.

Google sub-ratings: when a review rates Food, Service or Atmosphere 2 or less and the text didn't already flag it, that category is flagged as a low sub-rating. Sub-ratings don't change the score, because Google's alert emails don't include them.

## 5. Alerts and human checks
- Alert (the same-day "take action now" email to the owner): 3 stars or less. Ryan decided on Dec 9 that this email is for low stars only.
- Red-flag words (scam, robbed, food poisoning, got sick, allergic reaction, hair in, bug in, health department, racist, discrimination, lawsuit, refund): in a 3-star-or-less review they're listed in the alert. In a 4 or 5 star review they don't send the email; the review goes to the human check instead. A client can turn the email on for them with `alert_on_red_flags` in client.json.
- Human check (read it before replying): a red-flag word in a 4 or 5 star review; 4 or 5 stars but the words lean negative; 1 or 2 stars but the words lean positive; or a price complaint in a 4 or 5 star review, which is often sarcasm.
- Stars unknown: a bundled alert email that mixes star levels doesn't say who gave which, so those reviews get an alert to open and check. With stars unknown, the score comes from the words alone.
- Cut-off text (ends in "..."): marked, because the alert email only shows the start. Read the full review before relying on the label.

## 5b. Rating-only reviews
Ryan decided on Dec 9 that every review gets a reply, including stars with no words. Code writes these, not Claude:
- 4 or 5 stars: a one-line thank-you.
- 3 stars or less: one line inviting the guest to say what fell short. These still send the take-action email first.
- The lines live in `client.json` under `rating_only_replies`, in the client's voice. `tracker.py quickdrafts` takes them in turn, so no two replies in a row read the same, and puts the reviewer's first name in.

## 6. Shared rules and client words
- `rules.json` is shared. A change there changes every client, so run the tests after it (they check the shared rules against the labelled reviews in `examples/`).
- Anything that only fits one client goes in that client's `client.json`: menu items, extra topic words, extra praise or complaint words, extra red-flag words, phrases to ignore, and new category names.
- The categories are built for restaurants, bars and tasting rooms. A different kind of business needs its own topics and category names in `client.json`.

## The other tools
- `ingest_full.py`: reads the weekly full-text read of the public Google reviews (done in Claude's own cloud browser, signed in to nothing; Ryan, Dec 9) into the same reviews shape, with the full text, the stars, a date worked out from Google's "3 weeks ago", and whether a reply already shows. `tracker.py add` matches each one to the review from the alert emails by name, stars and date, so a review is counted once and keeps the alert's reply page. A reply seen on Google marks the review posted.
- `ingest_alerts.py`: reads Google's review alert emails into a reviews file (author, stars, the start of the text, rating only or not, and the link to that review's reply page). No AI.
- `tracker.py`: keeps `tracker.json`, one record per review with its status (new, drafted, waiting on the owner, handled, posted, no reply). It prints the countdown of unanswered reviews with each reply-page link, which reviews are past the 24-hour target, which low-star reviews need the reminder to the owner and the person who posts, and the weekly (`--days 7`) or monthly (`--days 30`) update. `export` writes the same rows as a CSV for the tracker sheet.
- `apps-script/`: the take-action alert script that runs in the Google account that gets the review alerts. `make_alert_script.py` builds it from client.json and rules.json; it emails the owner the same day for 3 stars or less and reminds past 24 hours until the email's thread gets the Reviews/Handled label. It starts in test mode.
- `run.sh`: one command for the weekly run (emails to reviews to scores to tracker to countdown). `sh run.sh read.json --full` does the same for the weekly read.
- `tests/run_tests.py`: run it after any change to the rules. It fails if the shared rules get worse on the labelled reviews in `examples/` or the email reader breaks, and it reports how the client's own labelled reviews score.

The only step left to a model is writing reply drafts for reviews with words.

## Run it
```
sh run.sh alerts.json
python3 scorer.py reviews.json --profile client.json --out out
python3 scorer.py test_reviews.json --profile client.json --out out --grade
```
Outputs: `results.md` (readable), `results.csv`, `results.json`, `summary.json` (counts for the weekly and monthly update) and, with `--grade`, `grade.md`.
