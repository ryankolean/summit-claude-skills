/**
 * Review take-action alerts (Summit review scorer kit).
 *
 * Runs in the Google account that receives the client's Google review alert emails.
 * Every 15 minutes it reads new alerts for this business. When a review has 3 stars
 * or less, or a red-flag word, it emails the owner the same day. Until someone puts
 * the "Reviews/Handled" Gmail label on that email's thread, it sends a reminder once
 * the review is past the reply target, then every day after, up to 3 reminders.
 *
 * No AI. Same email in, same decision out. Made by make_alert_script.py from the
 * kit's client.json and rules.json: change those and make it again, don't edit here.
 *
 * Install (only when Ryan says so):
 *   1. script.google.com > New project, paste this file, save.
 *   2. Run setup() once and allow Gmail access when Google asks.
 *   3. It starts in TEST MODE: every email goes to the account running it, marked [TEST].
 *      When the test emails look right, set dryRun to false in CONFIG and save.
 * Stop: run teardown(), or delete the project.
 */

var CONFIG = /*CONFIG*/{}/*END*/;

var SEEN_LABEL = 'Reviews/Seen';
var HANDLED_LABEL = 'Reviews/Handled';
var MAX_REMINDERS = 3;
var WORDS = {one: 1, two: 2, three: 3, four: 4, five: 5};

// ---------- Install and stop ----------

function setup() {
  GmailApp.getUserLabelByName(SEEN_LABEL) || GmailApp.createLabel(SEEN_LABEL);
  GmailApp.getUserLabelByName(HANDLED_LABEL) || GmailApp.createLabel(HANDLED_LABEL);
  var props = PropertiesService.getScriptProperties();
  if (!props.getProperty('since')) {
    // only alerts that arrive after install count, so old reviews don't set off emails
    props.setProperty('since', Utilities.formatDate(new Date(), 'UTC', 'yyyy/MM/dd'));
  }
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'checkReviews') ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('checkReviews').timeBased().everyMinutes(15).create();
  Logger.log('Set up for %s. Test mode: %s', CONFIG.business, CONFIG.dryRun);
}

function teardown() {
  ScriptApp.getProjectTriggers().forEach(function (t) { ScriptApp.deleteTrigger(t); });
  Logger.log('Stopped. Nothing more will be sent.');
}

// ---------- Main run ----------

function checkReviews() {
  var props = PropertiesService.getScriptProperties();
  var state = JSON.parse(props.getProperty('open') || '{}');
  var seen = GmailApp.getUserLabelByName(SEEN_LABEL);
  var q = 'from:businessprofile-noreply@google.com "' + CONFIG.alertMatch + '" -label:' +
      SEEN_LABEL.replace('/', '-') + ' after:' + (props.getProperty('since') || '2100/01/01');
  GmailApp.search(q, 0, 50).forEach(function (thread) {
    thread.getMessages().forEach(function (msg) {
      var alert = decideAlert(parseAlert(msg.getPlainBody()), CONFIG);
      if (alert) {
        var key = msg.getId();
        if (!state[key]) {
          var sent = sendTakeAction(alert, msg.getDate());
          state[key] = {subject: sent.subject, date: msg.getDate().toISOString(),
                        sentAt: new Date().toISOString(), reminders: 0, lastAt: new Date().toISOString(),
                        who: alert.reviews.map(function (r) { return r.author; }).join(', '),
                        stars: alert.stars};
        }
      }
    });
    thread.addLabel(seen);
  });
  remind(state, new Date());
  props.setProperty('open', JSON.stringify(state));
}

function remind(state, now) {
  var hour = 3600 * 1000;
  Object.keys(state).forEach(function (key) {
    var r = state[key];
    var threads = GmailApp.search('in:sent subject:"' + r.subject + '"', 0, 1);
    var t = threads[0];
    if (t && t.getLabels().some(function (l) { return l.getName() === HANDLED_LABEL; })) {
      delete state[key];
      return;
    }
    var age = (now - new Date(r.sentAt)) / hour;
    var since = (now - new Date(r.lastAt)) / hour;
    if (r.reminders >= MAX_REMINDERS || age < CONFIG.freshnessHours) return;
    if (r.reminders > 0 && since < 24) return;
    var body = 'Hi ' + CONFIG.ownerName + ',\n\n' + reminderLine(r) + '\n\n' + askLine() + '\n\n' + CONFIG.posterName;
    deliver(t, r.subject, body);
    r.reminders += 1;
    r.lastAt = now.toISOString();
  });
}

// ---------- Decisions (pure, tested in node by tests/test_alert_script.js) ----------

function parseAlert(body) {
  body = (body || '').replace(/\r\n/g, '\n');
  var paras = body.split(/\n\s*\n/).map(function (p) { return p.trim(); });
  var single = /you got a new (\d)-star review/i.exec(body);
  var levels = [];
  var rx = /\b(\d+) (one|two|three|four|five)-star reviews?\b/gi, m;
  while ((m = rx.exec(body))) {
    var n = WORDS[m[2].toLowerCase()];
    if (levels.indexOf(n) < 0) levels.push(n);
  }
  var reviews = [], block = [];
  paras.forEach(function (p) {
    var low = p.toLowerCase();
    if (low.indexOf('reply to review') === 0) {
      var link = /<(https:\/\/business\.google\.com\/[^>]+)>/.exec(p);
      if (block.length) {
        var author = block[0].replace(/\n/g, ' ').trim();
        var text = block.slice(1).join(' ').replace(/\n/g, ' ').trim();
        var ratingOnly = !text || text.toLowerCase().indexOf('this user only left a rating') === 0;
        reviews.push({author: author, text: ratingOnly ? '' : text, ratingOnly: ratingOnly,
                      replyLink: link ? link[1].replace(/[&?]trk=[^&>\s]*/g, '') : null});
      }
      block = [];
    } else if (p.indexOf('<http') >= 0 || !p || /^(we'll let|we’ll let|reviews can provide|replying to reviews)/.test(low)) {
      block = [];
    } else {
      block.push(p);
    }
  });
  var stars = null;
  if (single && reviews.length === 1) stars = parseInt(single[1], 10);
  else if (levels.length === 1) stars = levels[0];
  else if (single) levels = [parseInt(single[1], 10)];
  reviews.forEach(function (r) { r.stars = stars; });
  return {reviews: reviews, stars: stars, levels: levels};
}

function redFlags(text, flags) {
  var low = (text || '').toLowerCase().replace(/[’‘]/g, "'");
  return flags.filter(function (t) {
    var esc = function (s) { return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); };
    var re = t.slice(-1) === '*'
        ? new RegExp('\\b' + esc(t.slice(0, -1)))
        : new RegExp("(?<![a-z0-9'])" + t.split(/\s+/).map(esc).join('\\s+') + '(?![a-z0-9])');
    return re.test(low);
  }).map(function (t) { return t.replace(/\*$/, ''); });
}

// Returns null, or {stars, reviews, mixed, flags} for the take-action email.
function decideAlert(parsed, cfg) {
  if (!parsed.reviews.length) return null;
  var flagged = parsed.reviews.map(function (r) {
    return {r: r, flags: cfg.alertOnRedFlags ? redFlags(r.text, cfg.redFlags) : []};
  });
  if (parsed.stars !== null) {
    var hits = flagged.filter(function (f) { return parsed.stars <= cfg.maxStars || f.flags.length; });
    if (!hits.length) return null;
    return {stars: parsed.stars, mixed: false, reviews: hits.map(function (f) { return f.r; }),
            flags: [].concat.apply([], hits.map(function (f) { return f.flags; }))};
  }
  // A bundle that mixes star levels doesn't say who gave which.
  var low = parsed.levels.filter(function (n) { return n <= cfg.maxStars; });
  var red = flagged.filter(function (f) { return f.flags.length; });
  if (!low.length && !red.length) return null;
  return {stars: low.length ? Math.min.apply(null, low) : null, mixed: true,
          reviews: low.length ? parsed.reviews : red.map(function (f) { return f.r; }),
          flags: [].concat.apply([], red.map(function (f) { return f.flags; }))};
}

function composeTakeAction(alert, when, cfg) {
  var day = Utilities.formatDate(when, cfg.timeZone, 'MMM d');
  var starWord = alert.stars !== null ? alert.stars + '-star' : 'new';
  var subject = cfg.business + ': a ' + starWord + ' Google review needs a look today (' +
      alert.reviews.map(function (r) { return r.author; }).join(', ') + ', ' + day + ')';
  var L = ['Hi ' + cfg.ownerName + ',', ''];
  if (alert.mixed && alert.stars !== null) {
    L.push('Google sent ' + alert.reviews.length + ' new reviews for ' + cfg.business + ' on ' + day +
           ', and one of them is ' + alert.stars + ' stars. Google\'s email doesn\'t say which one, so here are all of them.');
  } else if (alert.stars !== null && alert.stars <= cfg.maxStars) {
    L.push('A new ' + alert.stars + '-star Google review came in for ' + cfg.business + ' on ' + day + '.');
  } else {
    L.push('A new Google review for ' + cfg.business + ' on ' + day + ' mentions something worth a look (' +
           alert.flags.join(', ') + ').');
  }
  alert.reviews.forEach(function (r) {
    L.push('');
    L.push(r.author + (r.ratingOnly ? ' left a rating with no words.' : ' wrote: "' + r.text + '"'));
    if (r.replyLink) L.push('Reply page: ' + r.replyLink);
  });
  if (alert.reviews.some(function (r) { return /(\.\.\.|…)$/.test(r.text); })) {
    L.push('');
    L.push('Google\'s email only shows the start of the review. The full review is on the reply page.');
  }
  L.push('', askLine(), '', cfg.posterName);
  return {subject: subject, body: L.join('\n')};
}

function reminderLine(r) {
  var stars = r.stars !== null ? r.stars + '-star ' : '';
  return 'The ' + stars + 'Google review from ' + r.who + ' doesn\'t have a reply yet.';
}

function askLine() {
  return 'How would you like to handle it? Once you tell me, I\'ll post the reply.';
}

// ---------- Sending ----------

function sendTakeAction(alert, when) {
  var mail = composeTakeAction(alert, when, CONFIG);
  deliver(null, mail.subject, mail.body);
  return mail;
}

function deliver(thread, subject, body) {
  if (CONFIG.dryRun) {
    var me = Session.getEffectiveUser().getEmail();
    GmailApp.sendEmail(me, '[TEST] ' + subject, '(Test mode: this would go to ' + CONFIG.ownerEmail + ')\n\n' + body);
  } else if (thread) {
    thread.replyAll(body);
  } else {
    GmailApp.sendEmail(CONFIG.ownerEmail, subject, body);
  }
}
