// Checks the take-action alert script without a Google account: fake Gmail, real logic.
// Run: node tests/test_alert_script.js   (run_tests.py runs it when node is installed)
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const KIT = path.dirname(__dirname);
const CONFIG = {business: 'Demo Bar', alertMatch: 'Demo Bar', ownerName: 'Alex', ownerEmail: 'owner@example.com',
  posterName: 'Ryan', timeZone: 'America/Detroit', maxStars: 3,
  redFlags: JSON.parse(fs.readFileSync(path.join(KIT, 'rules.json'))).alert.red_flags,
  alertOnRedFlags: false, freshnessHours: 24, dryRun: true};
const src = fs.readFileSync(path.join(KIT, 'apps-script/ReviewAlerts.template.gs'), 'utf8')
  .replace('/*CONFIG*/{}/*END*/', JSON.stringify(CONFIG));

// --- fake Google services ---
const sent = [], props = {}, labels = {};
function label(name) { return labels[name] || (labels[name] = {getName: () => name}); }
let inbox = [];
const sentThreads = [];
const ctx = {
  console,
  Logger: {log: () => {}},
  Session: {getEffectiveUser: () => ({getEmail: () => 'me@example.com'})},
  Utilities: {formatDate: (d, tz) => d.toLocaleDateString('en-US', {month: 'short', day: 'numeric', timeZone: tz})},
  PropertiesService: {getScriptProperties: () => ({getProperty: k => props[k] || null, setProperty: (k, v) => { props[k] = v; }})},
  ScriptApp: {getProjectTriggers: () => [], deleteTrigger: () => {}, newTrigger: () => ({timeBased: () => ({everyMinutes: () => ({create: () => {}})})})},
  GmailApp: {
    getUserLabelByName: n => labels[n] || null, createLabel: n => label(n),
    sendEmail: (to, subject, body) => {
      sent.push({to, subject, body});
      const t = {labels: [], subject, getLabels() { return this.labels; }, replyAll: b => sent.push({to: 'reply-all', subject, body: b})};
      sentThreads.push(t);
    },
    search: q => {
      if (q.startsWith('in:sent')) {
        const s = /subject:"(.*)"$/.exec(q)[1];
        return sentThreads.filter(t => t.subject.indexOf(s) >= 0).slice(0, 1);
      }
      return inbox.filter(t => !t.labels.includes('Reviews/Seen'));
    },
  },
};
vm.createContext(ctx);
vm.runInContext(src, ctx);

const alerts = JSON.parse(fs.readFileSync(path.join(KIT, 'tests/sample_alerts.json')));
const msgs = Array.isArray(alerts) ? alerts : alerts.messages;

// 1. Parsing matches the Python email reader.
const parsed = msgs.map(m => JSON.parse(JSON.stringify(ctx.parseAlert(m.plaintextBody))));
assert.deepStrictEqual(parsed.map(p => p.reviews.map(r => [r.author, r.stars, r.ratingOnly])),
  [[['Casey Sample', 5, false]], [['Morgan Sample', 5, true], ['Riley Sample', 5, false]],
   [['Pat Example', null, false], ['Lee Example', null, false]]]);
assert.ok(parsed.every(p => p.reviews.every(r => !r.replyLink || !r.replyLink.includes('trk='))));

// 2. Decisions.
assert.strictEqual(ctx.decideAlert(parsed[0], CONFIG), null, '5 stars, no red flag: no email');
assert.strictEqual(ctx.decideAlert(parsed[1], CONFIG), null, 'bundle of 5 stars: no email');
const mixed = ctx.decideAlert(parsed[2], CONFIG);
assert.ok(mixed && mixed.mixed && mixed.stars === 2 && mixed.reviews.length === 2, 'mixed bundle with a 2-star: email with both');
const sick = ctx.decideAlert({reviews: [{author: 'Kim', text: 'Lovely room but I got sick after the mussels', ratingOnly: false}], stars: 5, levels: [5]}, Object.assign({}, CONFIG, {alertOnRedFlags: true}));
assert.deepStrictEqual(sick && [...sick.flags], ['got sick'], 'red-flag switch on: 5 stars with a red-flag word gets an email');
assert.strictEqual(ctx.decideAlert({reviews: [{author: 'Kim', text: 'I got sick after the mussels'}], stars: 5, levels: [5]}, Object.assign({}, CONFIG, {alertOnRedFlags: false})), null, 'switch off (the default): no email for 4-5 stars');
assert.ok(ctx.decideAlert({reviews: [{author: 'Jo', text: 'Fine.'}], stars: 3, levels: [3]}, CONFIG), '3 stars: email');

// 3. A full run in test mode.
inbox = msgs.map(m => ({labels: [], addLabel(l) { this.labels.push(l.getName()); },
  getMessages: () => [{getPlainBody: () => m.plaintextBody, getDate: () => new Date(m.date), getId: () => m.id}]}));
ctx.setup();
props.since = '2026/01/01';
ctx.checkReviews();
assert.strictEqual(sent.length, 1, 'one take-action email for the mixed bundle');
assert.strictEqual(sent[0].to, 'me@example.com', 'test mode sends to the account running it');
assert.ok(sent[0].subject.startsWith('[TEST] Demo Bar: a 2-star Google review'));
assert.ok(sent[0].body.includes('one of them is 2 stars') && sent[0].body.includes('Pat Example') && sent[0].body.includes('Lee Example'));
assert.ok(sent[0].body.startsWith('(Test mode: this would go to owner@example.com)'));
ctx.checkReviews();
assert.strictEqual(sent.length, 1, 'a second run sends nothing new');

// 4. Reminders: none before 24 hours, one after, one a day after that, none once handled.
const state = JSON.parse(props.open);
const t0 = new Date(Object.values(state)[0].sentAt).getTime(), h = 3600e3;
ctx.remind(state, new Date(t0 + 10 * h)); assert.strictEqual(sent.length, 1);
ctx.remind(state, new Date(t0 + 25 * h)); assert.strictEqual(sent.length, 2);
assert.ok(sent[1].body.includes("doesn't have a reply yet"));
ctx.remind(state, new Date(t0 + 30 * h)); assert.strictEqual(sent.length, 2, 'not twice in a day');
ctx.remind(state, new Date(t0 + 50 * h)); assert.strictEqual(sent.length, 3);
sentThreads[0].labels.push(label('Reviews/Handled'));
ctx.remind(state, new Date(t0 + 80 * h));
assert.strictEqual(sent.length, 3); assert.deepStrictEqual(Object.keys(state), [], 'handled: closed');

// 5. Live mode sends to the owner, and the reminder goes in the same thread.
const live = Object.assign({}, CONFIG, {dryRun: false});
vm.runInContext('CONFIG = ' + JSON.stringify(live), ctx);
ctx.sendTakeAction(mixed, new Date('2026-12-01T15:00:00Z'));
assert.strictEqual(sent[3].to, 'owner@example.com');
assert.ok(!sent[3].subject.includes('[TEST]'));
console.log('Alert script checks passed');
