# Honest persuasion library

One list for marketing copy, client sites and apps: which persuasion patterns we use, what real
data each one needs, and which deceptive patterns we keep out. The copywriter (Role 4), the growth
analyst (Role 5) and the `summit-website` skill (step 7 Check) all read this file. Do not rewrite
it per project; change it here.

## The rule

**Every number, result, review and deadline comes from a record. Missing data produces nothing.**

- A pattern whose data is missing is not used. It never falls back to softer wording with an
  invented figure. The page or post just has one pattern fewer.
- Nothing is estimated, rounded up, carried over from another business, or written "for now" to be
  corrected later.
- If the only way to make a pattern work is to bend a fact, the pattern is in Part 2.

Examples below use `example.com` and `{placeholders}`. A placeholder is filled from the named
record or the line is deleted. Never ship a placeholder and never replace one with a guess.

## Not legal advice

This file reports what the cited sources say, with section or page, as read on 2027-01-01. It is
not legal advice and it does not say whether a given page is lawful. Laws and agency guidance
change, and several sources below are staff guidance that is not binding. Ask a lawyer before:

- launching a subscription, free trial or any plan that renews on its own
- running a sweepstakes, contest, paid random reward or anything with odds
- paying for, rewarding or soliciting reviews beyond a plain request to all customers
- selling tickets or short-term lodging with any fee on top of the listed price
- collecting consent for selling or sharing personal data, or marketing to children
- selling outside the state the business is in, when another state's rules may apply
- any case where a source below and the plan in front of you seem to disagree

## Sources

| Key | Source | Notes |
|---|---|---|
| FTC-DP | [FTC staff report, Bringing Dark Patterns to Light (September 2022)](https://www.ftc.gov/system/files/ftc_gov/pdf/P214800+Dark+Patterns+Report+9.14.2022+-+FINAL.pdf) | Staff report. Appendix A (pages 21 to 26) names the patterns. |
| FTC-REV | [FTC, Consumer Reviews and Testimonials Rule: Questions and Answers (November 2024)](https://www.ftc.gov/business-guidance/resources/consumer-reviews-testimonials-rule-questions-answers) | Staff answers on 16 CFR Part 465, in effect October 21, 2024. Says of itself that it is not definitive and is no safe harbor. |
| FTC-FEES | [FTC, Rule on Unfair or Deceptive Fees: Frequently Asked Questions (May 2025)](https://www.ftc.gov/business-guidance/resources/rule-unfair-or-deceptive-fees-frequently-asked-questions) | Staff view of 16 CFR Part 464, effective May 12, 2025. Covers live-event tickets and short-term lodging only. |
| MCPA | [Michigan Consumer Protection Act, 1976 PA 331, section 3 (MCL 445.903)](https://www.legislature.mi.gov/documents/mcl/pdf/MCL-ACT-331-OF-1976.pdf) | Statute. Subsection (1) lists the unlawful practices by letter. |
| CCR-7004 | [California Code of Regulations, title 11, section 7004](https://www.law.cornell.edu/regulations/california/11-CCR-7004) | Regulation on methods for CCPA requests and consumer consent. Binding only on businesses the CCPA covers; we use it as the standard for any consent screen. |
| BROWNE | [Browne and Swarbrick Jones, What works in e-commerce: a meta-analysis of 6700 online experiments (2017)](https://www.gwern.net/doc/economics/advertising/2017-browne.pdf) | Vendor study of large retail and travel sites. |
| LUGURI | [Luguri and Strahilevitz, Shining a Light on Dark Patterns](https://oag.ca.gov/sites/all/files/agweb/pdfs/privacy/shining-a-light-on-dark-patterns.pdf) | The linked copy is the August 5, 2019 draft; page numbers below are from that draft. |

What the two studies say, and what they do not:

- BROWNE (section 1.1 and the table in 2.2.2): average uplift in revenue per visitor was 2.9
  percent for scarcity (stock pointers), 2.3 percent for social proof, 1.5 percent for urgency
  (countdown timers) and 1.1 percent for abandonment recovery (messages to keep users on the
  site). Color, button and call-to-action wording changes averaged zero or slightly below. 90 percent of all
  experiments moved revenue by less than 1.2 percent either way. The paper does not say whether
  the stock, activity or deadline messages tested were true, so it is evidence that these
  patterns earn a little on big sites, not that false versions are needed to earn it.
- LUGURI (pages 21 to 25): with a plain accept or decline choice, 11.3 percent accepted a plan
  they had been enrolled in. Mild dark patterns raised that to 25.8 percent and aggressive ones to
  41.9 percent. The aggressive group reported significantly worse mood and was more likely to
  write something angry; the mild group did not differ from the control group. So the mild
  versions do not announce themselves through complaints. We keep them out because they are
  untrue or unfair, not because a metric will flag them.

## Part 1: patterns to use

Each entry: what it does, the real data it needs, when not to use it, a neutral example, and how
to tell if it worked. "How to tell" is subject to Part 4: on a small site most of these cannot be
measured one at a time.

### U1. True stock or batch count

- **What it does:** tells the buyer how many are left, so they can decide now or plan around it.
- **Real data it needs:** a count read from live inventory or the order count at render time, and
  the size of the batch if the copy mentions it. No live count, no pattern.
- **When not to use it:** stock is effectively unlimited or restocked on demand; the count is
  typed by hand and can go stale; the limit is artificial. MCPA (1)(h) lists advertising goods
  with intent not to supply reasonably expectable demand unless the quantity limit is disclosed
  next to the ad, so a real limit belongs in the copy.
- **Example:** `example.com/sourdough`: "{count} of today's {batch_size} loaves left. Next bake:
  {next_bake_day}."
- **How to tell:** sell-through time per batch and the share of batches that sell out, before and
  after. Also count messages from people who arrived after the count said some were left.

### U2. Real deadline

- **What it does:** says when an offer ends and why, so the buyer can act in time.
- **Real data it needs:** a fixed end date and time with a timezone, a stated reason (season ends,
  supplier price changes, event date), and a rule that removes the offer and the message when the
  date passes.
- **When not to use it:** the offer will be extended, repeated next week, or has no reason beyond
  pressure; nobody owns taking it down.
- **Example:** `example.com/holiday-boxes`: "Orders close {end_date} at {end_time} because we bake
  to order for {event}." After `{end_date}` the block does not render.
- **How to tell:** orders per day across the whole window compared with a similar window without a
  deadline, and confirm from the built page that the block is gone after the date.

### U3. Verified reviews

- **What it does:** lets buyers hear from other customers.
- **Real data it needs:** reviews from real customers, published without filtering out the bad
  ones, each traceable to an order or a platform record. Any reward and any relationship (owner,
  staff, family, agency) disclosed in the review itself.
- **When not to use it:** there are too few reviews to show a fair mix; the reviews were collected
  only from customers expected to be happy; a quote cannot be traced to a person who agreed to it.
  FTC-REV says asking only likely-happy customers, and using non-representative reviews in
  marketing, are not barred by the rule itself but could violate the FTC Act.
- **Example:** `example.com/reviews`: "{review_count} reviews from verified orders, newest first.
  Average {average_rating}." One review begins: "I am the owner's cousin."
- **How to tell:** review count and rating spread over time, and whether the page mix matches the
  full set on the source platform.

### U4. True activity numbers

- **What it does:** shows how many people bought, booked or joined, as a fact the reader can check.
- **Real data it needs:** a number from a named system, with the date it was read and the period
  it covers.
- **When not to use it:** the number is small enough to identify people, cannot be dated, or would
  need rounding up to sound good.
- **Example:** `example.com`: "{orders_last_30_days} orders in the 30 days to {as_of_date}. Source:
  our order system."
- **How to tell:** hard to isolate on a small site. Check instead that the number on the page
  matches the source on the stated date.

### U5. Price anchor

- **What it does:** puts the regular price next to today's price so the saving is clear.
- **Real data it needs:** a regular price that was really charged, with the period it was charged
  for, from the order or price history. MCPA (1)(i) lists false or misleading statements about the
  reasons for, existence of, or amounts of price reductions.
- **When not to use it:** the item never sold at the higher price, sold at it only briefly to set
  up the sale, or the "regular" price comes from another seller or from memory.
- **Example:** `example.com/granola`: "{sale_price} this week. Regular price {regular_price},
  charged from {regular_from} to {regular_to}."
- **How to tell:** units per week at the sale price against the weeks at the regular price, and
  whether sales return to the earlier level afterward.

### U6. Price ladder

- **What it does:** offers two or three options so the buyer can pick a size instead of a yes or no.
- **Real data it needs:** the full price of each option, shown first and including mandatory
  charges; a stated reason for the suggestion (for example, the most ordered option, from order
  data).
- **When not to use it:** there is really one product; the options differ only to make one look
  cheap; the suggested one is simply the most profitable. FTC-DP Appendix A (page 25) lists
  showing the most expensive option automatically under preselection, and LUGURI (page 20) notes
  that an unexplained "recommended" label leaves people unsure who is recommending and why.
- **Example:** `example.com/boxes`: three boxes at `{price_small}`, `{price_medium}`,
  `{price_large}`. The middle one is labeled "Our suggestion: {reason_from_order_data}."
- **How to tell:** the mix of options chosen and average order value, with refunds and downgrade
  requests watched as the check that people got what they wanted.

### U7. Clear default

- **What it does:** preselects the option most people want, so they do less work.
- **Real data it needs:** evidence that most people pick it (order or form data), and confirmation
  that the default costs nothing extra and shares no data.
- **When not to use it:** the default adds a charge, an add-on, a subscription, a marketing
  opt-in or any data sharing. Those start unselected. See K8.
- **Example:** `example.com/checkout`: pickup time defaults to the next open slot; "Add a gift
  note" and "Email me offers" start unchecked.
- **How to tell:** checkout completion and the rate at which people change the default. A default
  that most people change is the wrong default.

### U8. Reminder for an abandoned cart or form

- **What it does:** reminds someone of a cart or form they left, once.
- **Real data it needs:** a record that this person agreed to hear from us, what they left, and a
  working way to stop in every message. This is a house rule; consent rules for email and text are
  outside the sources above, so ask a lawyer before the first send.
- **When not to use it:** the address was typed into a form that was never submitted; the item is
  gone or the price changed; a reminder has already been sent.
- **Example:** from `hello@example.com`: "You left {item} in your cart at example.com. It is still
  {price}. Stop these reminders: {unsubscribe_link}."
- **How to tell:** recovered orders per reminder sent, with the unsubscribe and complaint rate
  beside it. BROWNE's "abandonment" figure is for on-site messages, not email, so it is not a
  benchmark for this.

### U9. Reminder before a renewal or price change

- **What it does:** tells a subscriber what will be charged and when, before it happens.
- **Real data it needs:** the renewal date, the exact amount, the old amount if it is changing,
  and a cancel link that works.
- **When not to use it:** never skipped for a plan that renews on its own. FTC-DP (page 11)
  summarizes the federal requirement for online plans that renew: clear disclosure of material
  terms before billing details are taken, express informed consent before charging, and a simple
  way to stop recurring charges.
- **Example:** from `billing@example.com`: "Your {plan} renews on {renewal_date} for {amount}
  (was {old_amount}). Cancel any time: {cancel_link}."
- **How to tell:** refund requests, chargebacks and "I did not know" messages after renewal dates.
  Fewer is the goal; some cancellations after a reminder are the reminder working.

### U10. Easy pause and cancel

- **What it does:** lets a subscriber pause or leave as easily as they joined.
- **Real data it needs:** a cancel path in the same place people signed up, and the count of steps
  for each. FTC-DP (page 14) says cancellation should be at least as easy as signing up, through
  the same medium, without save attempts that cause unreasonable delay.
- **When not to use it:** never withheld. A save offer is allowed only beside a cancel button that
  is just as visible, and only once.
- **Example:** `example.com/account`: "Pause for {weeks} weeks" and "Cancel subscription" side by
  side, same size. Cancel takes effect in one confirmation.
- **How to tell:** steps to cancel against steps to sign up, pause uptake, and returning
  subscribers within a set period.

### U11. Well-timed ask

- **What it does:** asks for a review, a notification permission or a follow at a moment when the
  person has just had a good result.
- **Real data it needs:** an event that shows something went well (order delivered, booking
  completed), and a record of the answer so a no is never asked again.
- **When not to use it:** before any value has been delivered; after a complaint; when the only
  choices are yes and later. FTC-DP Appendix A (page 24) lists repeated prompts that cannot be
  permanently declined as nagging.
- **Example:** `example.com/orders/{order_id}` after pickup: "How was it? Leave a review" with
  "No thanks" as an equal button. A "No thanks" is stored and the ask does not return.
- **How to tell:** acceptance rate of the ask and the count of repeat asks per person, which
  should be zero.

### U12. Less work

- **What it does:** removes steps and fields so people who want to buy can finish.
- **Real data it needs:** the current step and field count, and where people drop out (form or
  checkout analytics).
- **When not to use it:** a field is required by law or needed to deliver the order; removing a
  step would hide a price, a term or a consent choice.
- **Example:** `example.com/checkout`: guest checkout, one page, only the fields needed to make
  and hand over the order. FTC-DP Appendix A (page 24) lists forced account creation as a dark
  pattern.
- **How to tell:** completion rate from cart to order. This is the one change on this list that is
  often large enough to see on a small site.

## Part 2: patterns to keep out

Each entry says how to spot the pattern in a review, the rule it breaks with the source, and the
Part 1 pattern that serves the same business goal. Entries are for recognition only.

### K1. Fake stock, demand or "people viewing" numbers

- **Spot it:** a stock, cart or viewer count with no data source behind it, that is the same for
  every visitor, changes on reload, or never reaches zero.
- **Rule it breaks:** [FTC-DP](https://www.ftc.gov/system/files/ftc_gov/pdf/P214800+Dark+Patterns+Report+9.14.2022+-+FINAL.pdf)
  Appendix A, pages 21 to 22: false activity messages, false low stock message, false high demand
  message. [MCPA](https://www.legislature.mi.gov/documents/mcl/pdf/MCL-ACT-331-OF-1976.pdf)
  section 3(1)(bb): a statement of fact that leads a person to reasonably believe the state of
  affairs is other than it is.
- **Use instead:** U1 (true stock or batch count), U4 (true activity numbers).

### K2. Countdowns that restart, or a sale that never ends

- **Spot it:** a timer that starts over for each visitor or on reload; "ends soon" with no date; a
  sale banner that is still up after its end date, or comes back under a new name each week.
- **Rule it breaks:** [FTC-DP](https://www.ftc.gov/system/files/ftc_gov/pdf/P214800+Dark+Patterns+Report+9.14.2022+-+FINAL.pdf)
  Appendix A, page 22: baseless countdown timer, false limited time message.
  [MCPA](https://www.legislature.mi.gov/documents/mcl/pdf/MCL-ACT-331-OF-1976.pdf) section
  3(1)(i): false or misleading statements about the reasons for, existence of, or amounts of
  price reductions.
- **Use instead:** U2 (real deadline).

### K3. Invented, bought or filtered reviews and testimonials, and invented client results

- **Spot it:** a quote or result with no traceable customer; reviews that are all five stars;
  a reward offered for a positive review; staff or family reviews with no disclosure; negative
  reviews missing from the site but present on the source platform; a "client got X percent"
  claim with no record behind it.
- **Rule it breaks:** [FTC-REV](https://www.ftc.gov/business-guidance/resources/consumer-reviews-testimonials-rule-questions-answers):
  section 465.2 (fake or false reviews and testimonials), 465.4 (incentives conditioned on a
  particular sentiment, even with a disclosure), 465.5 (insider reviews without a clear
  disclosure), 465.7 (review suppression), 465.8 (fake indicators of social media influence).
  The rule allows civil penalties for knowing violations. For results stated in our own voice,
  [MCPA](https://www.legislature.mi.gov/documents/mcl/pdf/MCL-ACT-331-OF-1976.pdf) section
  3(1)(c): representing that goods or services have benefits they do not have.
- **Use instead:** U3 (verified reviews), U4 (true activity numbers).

### K4. False "was" prices

- **Spot it:** a struck-through price with no period when it was charged; a "regular" price that
  appears only beside a sale price; a discount that has been running as long as the product.
- **Rule it breaks:** [MCPA](https://www.legislature.mi.gov/documents/mcl/pdf/MCL-ACT-331-OF-1976.pdf)
  section 3(1)(i). [FTC-DP](https://www.ftc.gov/system/files/ftc_gov/pdf/P214800+Dark+Patterns+Report+9.14.2022+-+FINAL.pdf)
  Appendix A, page 22: false discount claims.
- **Use instead:** U5 (price anchor).

### K5. Fees shown late

- **Spot it:** the first price a buyer sees is lower than the total at payment by a charge they
  could not avoid; a fee with a vague name that first appears at checkout; the subtotal
  highlighted and the total not.
- **Rule it breaks:** [FTC-DP](https://www.ftc.gov/system/files/ftc_gov/pdf/P214800+Dark+Patterns+Report+9.14.2022+-+FINAL.pdf)
  pages 8 to 9 and Appendix A, page 23: drip pricing, hidden costs, misdirection. For live-event
  tickets and short-term lodging, [FTC-FEES](https://www.ftc.gov/business-guidance/resources/rule-unfair-or-deceptive-fees-frequently-asked-questions):
  the total price, including every mandatory fee, is shown up front and more prominently than
  other pricing; only government charges, shipping and optional add-ons may be left out, and
  those are disclosed before payment is requested; fees are described by what they are for, not
  as "convenience" or "service" fees.
  [MCPA](https://www.legislature.mi.gov/documents/mcl/pdf/MCL-ACT-331-OF-1976.pdf) section
  3(1)(s): failing to reveal a material fact the consumer could not reasonably know.
- **Use instead:** U6 (price ladder, full price shown first).

### K6. Hidden or hard-to-stop renewals

- **Spot it:** a free trial or one-time purchase that becomes a recurring charge without a clear
  statement before payment details; sign-up online but cancel by phone; a cancel path with more
  steps than sign-up, or with offers that must be clicked through.
- **Rule it breaks:** [FTC-DP](https://www.ftc.gov/system/files/ftc_gov/pdf/P214800+Dark+Patterns+Report+9.14.2022+-+FINAL.pdf)
  page 11 (the federal requirements for online plans that renew), page 14 (cancellation at least
  as easy as sign-up, same medium) and Appendix A, pages 22 to 23: roadblocks to cancellation,
  hidden subscription or forced continuity.
- **Use instead:** U9 (reminder before a renewal or price change), U10 (easy pause and cancel).

### K7. Declines worded to make people feel guilty

- **Spot it:** the "no" option is written in the first person as a bad choice, or is smaller,
  paler or further away than the "yes".
- **Rule it breaks:** [FTC-DP](https://www.ftc.gov/system/files/ftc_gov/pdf/P214800+Dark+Patterns+Report+9.14.2022+-+FINAL.pdf)
  Appendix A, page 25: confirm shaming; page 23: false hierarchy.
  [CCR-7004](https://www.law.cornell.edu/regulations/california/11-CCR-7004) subsection (a)(2):
  choices must be symmetrical, and "Yes" against "Ask me later" is given as an example that is not.
- **Use instead:** U11 (well-timed ask, where a no is a no).

### K8. Pre-ticked consent or add-ons, and consent where yes is easier than no

- **Spot it:** a checkbox for marketing, data sharing, insurance, a tip or an add-on that starts
  ticked; "Accept all" in one click with decline behind "Preferences"; an item in the cart the
  buyer did not add.
- **Rule it breaks:** [CCR-7004](https://www.law.cornell.edu/regulations/california/11-CCR-7004)
  subsection (a)(2) (the more protective choice may not take longer or more steps; "Accept All"
  against "Preferences" is given as an example that fails) and subsection (b) (agreement obtained
  through dark patterns is not consent).
  [FTC-DP](https://www.ftc.gov/system/files/ftc_gov/pdf/P214800+Dark+Patterns+Report+9.14.2022+-+FINAL.pdf)
  Appendix A, page 22 (sneak-into-basket) and page 25 (preselection, subverting privacy
  preferences). For tickets and lodging, [FTC-FEES](https://www.ftc.gov/business-guidance/resources/rule-unfair-or-deceptive-fees-frequently-asked-questions)
  treats a fee added by a pre-checked box as mandatory, so it belongs in the total price.
- **Use instead:** U7 (clear default, only when it costs nothing and shares nothing).

### K9. Ads dressed up as content or system messages

- **Spot it:** a paid placement styled as an article, review, ranking or search result with no
  label a reader would notice; a promotion styled as a browser, operating system or account alert.
- **Rule it breaks:** [FTC-DP](https://www.ftc.gov/system/files/ftc_gov/pdf/P214800+Dark+Patterns+Report+9.14.2022+-+FINAL.pdf)
  pages 4 to 6 and Appendix A, page 23: disguised ads. The report says a disclaimer is unlikely
  to fix an ad that strongly resembles a news article.
  [MCPA](https://www.legislature.mi.gov/documents/mcl/pdf/MCL-ACT-331-OF-1976.pdf) section
  3(1)(a): causing a probability of confusion about source, sponsorship or approval.
- **Use instead:** U3 (verified reviews) for credibility, U11 (well-timed ask) for attention
  inside a product.

### K10. Automated players or accounts presented as people

- **Spot it:** opponents, chat participants, followers, "recent buyer" tickers or commenters that
  are generated by software and not labeled as such.
- **Rule it breaks:** [FTC-REV](https://www.ftc.gov/business-guidance/resources/consumer-reviews-testimonials-rule-questions-answers)
  section 465.8 defines fake indicators of social media influence to include those generated by
  bots or by accounts not tied to a real individual, and section 465.2 covers fake reviews.
  [FTC-DP](https://www.ftc.gov/system/files/ftc_gov/pdf/P214800+Dark+Patterns+Report+9.14.2022+-+FINAL.pdf)
  Appendix A, page 21: false activity messages.
  [MCPA](https://www.legislature.mi.gov/documents/mcl/pdf/MCL-ACT-331-OF-1976.pdf) section
  3(1)(bb). None of these sources has a rule written specifically for bots in games; labeling
  them is our house rule (Part 3).
- **Use instead:** U4 (true activity numbers), with automated participants labeled.

## Part 3: short rules by product type

Rules marked "house rule" are ours; the sources above do not state them, and they are not a
summary of any law.

**Online orders**
- The first price shown includes every charge the buyer cannot avoid (K5). Tax, shipping and
  chosen add-ons appear before the pay button.
- Stock and batch counts come from live data (U1). Sale prices show a real regular price (U5).
- Guest checkout is available (U12). Nothing is added to the cart for the buyer (K8).

**Subscriptions**
- Before payment details: what renews, how often, how much, and how to cancel (K6, FTC-DP page 11).
- A reminder goes out before each renewal or price change (U9).
- Cancel lives where sign-up lives, with no more steps than sign-up (U10, FTC-DP page 14).
- Ask a lawyer before launch. Renewal rules vary by state and are outside the sources above.

**Ticketing**
- The total price with all mandatory fees is the most prominent price wherever a price is shown;
  fees are named for what they pay for (FTC-FEES).
- Tickets are offered only if they are actually available at that price (FTC-FEES lists offering
  tickets the seller does not have as an example of a misrepresentation).
- No invented "selling fast" or queue messages (K1). A real on-sale or cut-off time is a U2.

**Games**
- Real-money price shown: anything bought with an in-game currency also shows its price in money
  at the point of purchase. FTC-DP Appendix A (page 23) lists hiding the real cost behind a
  virtual currency.
- Odds disclosed: any paid random reward shows its odds before purchase. House rule; ask a lawyer
  before shipping paid random rewards.
- Bots labeled: automated players are marked as such wherever they appear (K10). House rule.
- Charges need the account holder's express informed consent, which matters most where children
  play (FTC-DP page 14).

**Native apps**
- Review requests use the platform's own review prompt only, after something went well, and are
  not repeated after a no (U11). House rule; also check the current store guidelines.
- Notifications are opt-in, asked once in context, with an opt-out in the app's own settings
  (U11, K7).
- No account is required to look around (U12).

## Part 4: measuring

Rule of thumb for a two-version test, per version:

```
visitors per version = 16 x p x (1 - p) / difference^2
```

where `p` is the current order rate and `difference` is the absolute change to detect. The 16 is
the usual rule-of-thumb constant for about 80 percent power at a 5 percent two-sided false
positive rate; it is an approximation.

Worked example: order rate 5 percent, looking for a 3 percent relative improvement.

```
p            = 0.05
difference   = 0.05 x 0.03 = 0.0015          (5.00 percent to 5.15 percent)
16 x p x (1 - p) = 16 x 0.05 x 0.95 = 0.76
difference^2 = 0.0015 x 0.0015 = 0.00000225
visitors     = 0.76 / 0.00000225 = 337,778   (roughly 340,000 per version)
```

That is about 16,900 orders per version at a 5 percent order rate. BROWNE (appendix B) gives a
figure of the same order from a different method: about 5,700 converters per version to detect a
5 percent uplift, and roughly 120,000 to detect 1 percent. The effects BROWNE found for the
patterns above were 1 to 3 percent on large sites.

What this means for a small site:

- These patterns cannot be measured one at a time. A site with a few thousand visitors a month
  will not reach 340,000 per version in any useful period.
- Choose patterns by fit and truth: is the data real, does it help the buyer decide, is it in
  Part 1.
- Only test changes big enough to see. Run the same formula with the difference you expect; if
  the answer is more traffic than the site gets in a few months, do not run the test, and do not
  report a before and after difference as a result.
- A pattern from Part 2 is not tested at all. "It converted better" is not a reason to use it
  (see LUGURI above).

## How each reader uses this file

- **Copywriter (Role 4):** before writing a hook, script or CTA, check each number, result,
  review and deadline against "Real data it needs". If the user did not supply it, leave it out.
- **Growth analyst (Role 5):** use the "How to tell" lines and Part 4 when setting success
  thresholds; do not propose an experiment the traffic cannot resolve, and never propose a Part 2
  pattern as a variant.
- **Client websites (`summit-website` step 7 Check):** walk the built pages against K1 to K10 and
  the Part 3 rules for the product type. Each hit is fixed with the listed Part 1 pattern or
  removed.
