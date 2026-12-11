#!/usr/bin/env python3
"""Build dashboard.html in the workspace from the CSVs.

  python3 scripts/dashboard.py [workspace]

The data is inlined, so the file opens by double-click (read-only). Open it through the tracker
(/outreach-os:tracker) to edit from the page. "Today" is worked out in the browser, so a page built
yesterday still shows what is due today. No web fonts, no scripts from the internet.
"""
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oos  # noqa: E402


def build(ws):
    cfg = oos.load_config(ws)
    data = {k: oos.load(ws, k)[1] for k in ("leads", "emails", "dms")}
    data["built_at"] = os.environ.get("OUTREACH_OS_BUILT_AT") or datetime.now().strftime("%Y-%m-%d %H:%M")
    data["cfg"] = {"mode": cfg["mode"], "calls_per_day": int(cfg["limits"].get("calls_per_day", 15)),
                   "business": cfg["you"].get("business", ""), "channels": cfg.get("channels", {})}
    if os.environ.get("OUTREACH_OS_TODAY"):
        data["today"] = os.environ["OUTREACH_OS_TODAY"]
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out = os.path.join(ws, "dashboard.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(TEMPLATE.replace("/*__DATA__*/null", payload))
    return out


TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Outreach OS</title>
<style>
:root{
  --bg:#FFFFFF; --panel:#FFFFFF; --panel2:#F5F6F9; --line:#E4E7EE; --line2:#CDD2DD;
  --navy:#14213D; --gold:#E7B27A; --gold2:#C98A45; --text:#14213D; --muted:#5E6779; --dim:#98A0AF;
  --c-dm:#E7B27A; --c-email:#14213D; --c-phone:#7A8FB8; --c-other:#C9CED8;
  --good:#2F7D5B; --warn:#B7701F; --bad:#C0392B;
  --sans:ui-sans-serif,"Helvetica Neue",Helvetica,Arial,system-ui,sans-serif;
  --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
}
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--text);font-family:var(--sans);font-size:14px;line-height:1.45;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration-color:var(--line2);text-underline-offset:3px}
a:hover{text-decoration-color:var(--navy)}
.top{background:var(--navy);color:#fff}
.top .in{max-width:1240px;margin:0 auto;padding:26px 24px 24px;display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:14px}
.mark{width:44px;height:44px;border-radius:11px;background:var(--gold);display:grid;place-items:center}
.mark svg{width:26px;height:26px}
h1{font-weight:800;font-size:34px;line-height:1;margin:0;letter-spacing:-.02em}
h1 span{color:var(--gold)}
.tag{font-size:12.5px;color:#B9C1D3;margin-top:5px}
.meta{font-family:var(--mono);font-size:11.5px;color:#B9C1D3;text-align:right}
.meta b{color:#fff;font-weight:500}
.mode{display:inline-block;font-family:var(--mono);font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;padding:3px 9px;border-radius:999px;margin-bottom:6px}
.mode.draft{background:rgba(231,178,122,.18);color:var(--gold);border:1px solid rgba(231,178,122,.5)}
.mode.send{background:var(--gold);color:var(--navy)}
.wrap{max-width:1240px;margin:0 auto;padding:22px 24px 64px}
h2{font-weight:750;font-size:21px;margin:0 0 4px;letter-spacing:-.01em}
.sub{color:var(--muted);font-size:12.5px;margin:0 0 14px}
.label{font-family:var(--mono);font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
section{margin-top:34px}

.kpis{display:grid;grid-template-columns:repeat(8,minmax(0,1fr));gap:1px;background:var(--line);border:1px solid var(--line);border-radius:14px;overflow:hidden}
.kpi{background:var(--panel);padding:14px 14px 13px}
.kpi .v{font-weight:800;font-size:32px;line-height:1.05;margin-top:6px;letter-spacing:-.02em}
.kpi .v small{font-family:var(--mono);font-weight:400;font-size:12px;color:var(--muted);margin-left:2px}
.kpi .n{font-size:11.5px;color:var(--muted);margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kpi.hot{background:#FCF5EC}.kpi.hot .v{color:var(--gold2)}

.grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px 18px 16px;min-width:0}
.card h3{font-size:13.5px;font-weight:700;margin:0 0 2px}
.card .sub{margin-bottom:12px}
.s12{grid-column:span 12}.s8{grid-column:span 8}.s7{grid-column:span 7}.s6{grid-column:span 6}.s5{grid-column:span 5}.s4{grid-column:span 4}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:11.5px;color:var(--muted);margin:-4px 0 10px}
.legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:6px;vertical-align:-1px}
svg text{font-family:var(--mono);font-size:10px;fill:var(--muted)}
.empty{color:var(--dim);font-size:12.5px;padding:18px 0}

.hbars{display:flex;flex-direction:column;gap:7px}
.hb{display:grid;grid-template-columns:118px 1fr 42px;align-items:center;gap:10px;font-size:12.5px}
.hb .k::first-letter{text-transform:uppercase}
.hb .k{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hb .t{height:16px;background:var(--panel2);border-radius:4px;overflow:hidden;display:flex}
.hb .t span{height:100%}
.hb .c{font-family:var(--mono);font-size:11.5px;color:var(--muted);text-align:right}
.funnel{display:flex;flex-direction:column;gap:8px}
.fs{display:grid;grid-template-columns:96px 1fr 92px;align-items:center;gap:10px}
.fs .k{font-size:12.5px}
.fs .t{height:26px;background:var(--panel2);border-radius:5px;overflow:hidden}
.fs .t span{display:block;height:100%;background:var(--navy);border-radius:5px;min-width:2px}
.fs:last-child .t span{background:var(--gold)}
.fs .c{font-family:var(--mono);font-size:12px;text-align:right}
.fs .c em{font-style:normal;color:var(--muted);font-size:10.5px;display:block}

.today{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.todo{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 14px 12px;display:flex;flex-direction:column;gap:8px;min-width:0;box-shadow:0 1px 2px rgba(20,33,61,.04)}
.todo .tp{display:flex;justify-content:space-between;gap:10px;align-items:baseline}
.todo .who{font-weight:700;font-size:13.5px;min-width:0;overflow-wrap:anywhere}
.todo .what{font-size:12px;color:var(--muted)}
.msg{font-size:12.5px;background:var(--panel2);border-radius:8px;padding:10px 11px;white-space:pre-wrap;overflow-wrap:anywhere}
.row{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
button,.btn{font-family:var(--mono);font-size:11px;background:#fff;color:var(--navy);border:1px solid var(--line2);border-radius:999px;padding:6px 12px;cursor:pointer;text-decoration:none;white-space:nowrap}
button:hover,.btn:hover{border-color:var(--navy)}
button.ok{border-color:var(--good);color:var(--good)}
.prio .todo{border-left:3px solid var(--gold)}.prio .num{font-family:var(--mono);font-size:11px;color:var(--gold2);margin-right:6px}
.due{font-family:var(--mono);font-size:11px;color:var(--muted);white-space:nowrap}
.due.over{color:var(--bad)}.due.now{color:var(--warn)}
details.more{margin-top:14px}
details.more summary{cursor:pointer;font-family:var(--mono);font-size:11.5px;color:var(--muted);list-style:none}
details.more summary::before{content:'+ '}
details.more[open] summary::before{content:'– '}
details.more .today{margin-top:12px}

.edit{color:var(--muted)}
.edit.pri{background:var(--navy);border-color:var(--navy);color:#fff}
.livebar{font-family:var(--mono);font-size:11px;color:var(--muted);border:1px dashed var(--line2);border-radius:10px;padding:8px 12px;margin:0 0 16px}
.livebar b{color:var(--navy);font-weight:600}
.livebar.on{border-style:solid;border-color:#BFDCCD;background:#F2F9F5;color:var(--good)}
.mbg{position:fixed;inset:0;background:rgba(20,33,61,.45);display:none;align-items:flex-start;justify-content:center;padding:10vh 16px 16px;z-index:50}
.mbg.open{display:flex}
.modal select,.modal input,.modal textarea{width:100%}
.modal{background:#fff;border:1px solid var(--line2);border-radius:14px;padding:18px;width:min(440px,100%);display:flex;flex-direction:column;gap:12px}
.modal h3{margin:0;font-size:15px}
.modal .who2{font-size:12px;color:var(--muted);margin-top:-6px}
.modal label{font-family:var(--mono);font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);display:flex;flex-direction:column;gap:6px}
.modal select,.modal input[type=date],.modal textarea{font-family:var(--sans);font-size:13.5px;background:var(--panel2);color:var(--text);border:1px solid var(--line2);border-radius:8px;padding:9px 10px;outline:none;text-transform:none;letter-spacing:0}
.modal textarea{min-height:76px;resize:vertical}
.modal .err{color:var(--bad);font-size:12px}
.modal .row{justify-content:flex-end}
.tdact{margin-top:6px}
.tdact button{padding:3px 10px;font-size:10.5px}

.controls{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}
input[type=search],select{font-family:var(--sans);font-size:13px;background:#fff;color:var(--text);border:1px solid var(--line2);border-radius:8px;padding:8px 10px;outline:none}
input[type=search]{flex:1 1 220px;min-width:0}
input[type=search]:focus,select:focus{border-color:var(--navy)}
.tbl{border:1px solid var(--line);border-radius:12px;overflow:auto;max-height:720px}
table{border-collapse:collapse;width:100%;font-size:12.5px}
th{position:sticky;top:0;background:var(--panel2);text-align:left;font-family:var(--mono);font-weight:500;font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);padding:9px 12px;border-bottom:1px solid var(--line);white-space:nowrap;cursor:pointer;user-select:none}
th.sorted{color:var(--navy)}
td{padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top}
tr:last-child td{border-bottom:0}
td.nm{min-width:220px;max-width:380px}
td.nm b{font-weight:700}
td.nm .mob{display:none;gap:8px;flex-wrap:wrap;align-items:center;margin-top:7px;font-size:11.5px}
td.nm .pa{color:var(--muted);font-size:11.5px;margin-top:2px}
td.mono{font-family:var(--mono);font-size:11.5px;white-space:nowrap;color:var(--muted)}
.pill{display:inline-block;font-family:var(--mono);font-size:10.5px;padding:2px 8px;border-radius:999px;border:1px solid var(--line2);white-space:nowrap}
.st-new{color:var(--muted)}
.st-drafted{color:var(--gold2);border-color:#F0D3B0;background:#FDF7F0}
.st-contacted{color:var(--navy);border-color:#B7BFD0}
.st-replied,.st-call{color:var(--good);border-color:#BFDCCD;background:#F2F9F5}
.st-client{color:var(--navy);background:var(--gold);border-color:var(--gold)}
.st-closed{color:var(--dim)}
.ch{display:inline-flex;align-items:center;gap:6px;white-space:nowrap}
.ch i{width:7px;height:7px;border-radius:50%;display:inline-block}
.count{font-family:var(--mono);font-size:11.5px;color:var(--muted);margin:8px 2px 0}
footer{margin-top:40px;padding-top:16px;border-top:1px solid var(--line);font-family:var(--mono);font-size:11px;color:var(--dim);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
footer b{color:var(--gold2);font-weight:500}

@media (max-width:1100px){.kpis{grid-template-columns:repeat(4,minmax(0,1fr))}.s8,.s7,.s6,.s5,.s4{grid-column:span 12}.today{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:720px){
  .wrap{padding:18px 16px 48px}
  h1{font-size:28px}.meta{text-align:left}
  .kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
  .today{grid-template-columns:1fr}
  .hb{grid-template-columns:96px 1fr 34px}
  .fs{grid-template-columns:72px 1fr 64px}
  #leadsT th:not(:first-child),#leadsT td:not(.nm){display:none}
  #leadsT td.nm{min-width:0;max-width:none}
  .mob{display:flex!important}
}
</style>
</head>
<body>
<div class="top"><div class="in">
  <div class="brand">
    <div class="mark"><svg viewBox="0 0 24 24" fill="none" stroke="#14213D" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6.5h18v11H3z"/><path d="M3.5 7l8.5 6.5L20.5 7"/></svg></div>
    <div><h1>Outreach <span>OS</span></h1><div class="tag" id="tagline"></div></div>
  </div>
  <div class="meta"><span class="mode" id="mode"></span><br>Today <b id="today"></b> · Data built <b id="built"></b></div>
</div></div>
<div class="wrap">
  <div class="livebar" id="livebar"></div>
  <div class="kpis" id="kpis"></div>

  <section>
    <h2>Today</h2>
    <p class="sub">Follow-ups and DMs due today or overdue. DMs are never sent for you: copy the message, send it yourself, then press Mark sent.</p>
    <div class="today" id="todayList"></div>
    <details class="more" id="soonWrap"><summary id="soonSum"></summary><div class="today" id="soonList"></div></details>
  </section>

  <section class="prio" id="prioSec">
    <h2>Priority calls</h2>
    <p class="sub" id="prioSub"></p>
    <div class="today" id="prioList"></div>
  </section>

  <section id="callSec">
    <h2>Calls</h2>
    <p class="sub" id="callSub"></p>
    <div class="today" id="callList"></div>
    <details class="more" id="callWrap"><summary id="callSum"></summary><div class="today" id="callMore"></div></details>
  </section>

  <section>
    <h2>Pipeline</h2>
    <p class="sub">How far leads have got, and where they came from.</p>
    <div class="grid">
      <div class="card s7">
        <h3>Contacts per day</h3><p class="sub">Leads contacted, by date, stacked by channel.</p>
        <div class="legend" id="chLegend"></div>
        <div id="perDay"></div>
      </div>
      <div class="card s5">
        <h3>Funnel</h3><p class="sub">Each step counts leads that reached it or went further.</p>
        <div class="funnel" id="funnel"></div>
      </div>
      <div class="card s4"><h3>Leads by type</h3><p class="sub">Contacted out of total.</p><div class="hbars" id="byType"></div></div>
      <div class="card s4"><h3>Leads by category</h3><p class="sub">Contacted out of total.</p><div class="hbars" id="byCat"></div></div>
      <div class="card s4"><h3>Status</h3><p class="sub">Where every lead sits right now.</p><div class="hbars" id="byStatus"></div></div>
      <div class="card s12"><h3>Replies over time</h3><p class="sub">Replies per day, with the running total.</p><div id="replies"></div></div>
    </div>
  </section>

  <section>
    <h2>All leads</h2>
    <p class="sub">Search by name, category, notes or pitch. Click a column to sort.</p>
    <div class="controls">
      <input type="search" id="q" placeholder="Search leads…">
      <select id="fType"></select><select id="fChannel"></select><select id="fStage"></select><select id="fCat"></select>
    </div>
    <div class="tbl"><table id="leadsT"><thead></thead><tbody></tbody></table></div>
    <div class="count" id="leadCount"></div>
  </section>

  <section>
    <h2>Email log</h2>
    <p class="sub">Every cold email: drafted, sent, followed up, replied, bounced.</p>
    <div class="tbl"><table id="emailsT"><thead></thead><tbody></tbody></table></div>
  </section>

  <footer><span>Rebuilt by /outreach-os:run. Edit the CSVs or use the tracker, never this file. Nothing here leaves your computer.</span><b>Less busywork. More business.</b></footer>
</div>

<div class="mbg" id="mbg"><form class="modal" id="mform">
  <h3 id="mtitle"></h3><div class="who2" id="mwho"></div>
  <label id="fOutcome">Outcome<select id="mOutcome"><option value="interested">Picked up - interested</option><option value="not interested">Picked up - not interested</option><option value="call back">Call back later</option><option value="no answer">No answer</option><option value="wrong number">Wrong number</option></select></label>
  <label id="fStatus">Status<select id="mStatus"></select></label>
  <label id="fDate">Follow-up / call-back date<input type="date" id="mDate"></label>
  <label id="fNote">Note<textarea id="mNote" placeholder="What happened, what they said, next step"></textarea></label>
  <div class="err" id="merr"></div>
  <div class="row"><button type="button" id="mcancel">Cancel</button><button type="submit" class="edit pri" id="msave">Save</button></div>
</form></div>
<script>
const DATA = /*__DATA__*/null;
const CFG = DATA.cfg || {};
const $ = s => document.querySelector(s);
const el = (tag, attrs = {}, ...kids) => {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === 'class') n.className = v; else if (k === 'style') n.style.cssText = v;
    else if (k.startsWith('on')) n.addEventListener(k.slice(2), v); else n.setAttribute(k, v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) n.append(k.nodeType ? k : String(k));
  return n;
};
const pad = n => String(n).padStart(2, '0');
const d0 = new Date();
const TODAY = DATA.today || `${d0.getFullYear()}-${pad(d0.getMonth() + 1)}-${pad(d0.getDate())}`;
const addDays = (iso, n) => { const d = new Date(iso + 'T00:00:00'); d.setDate(d.getDate() + n); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`; };
const fmtDay = iso => new Date(iso + 'T00:00:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });
const isDate = s => /^\d{4}-\d{2}-\d{2}$/.test(s || '');
const norm = s => (s || '').toLowerCase().trim();
const safeUrl = u => /^https?:\/\//i.test(u || '') ? u : '';

/* ---------- stages ---------- */
const STAGES = ['new', 'drafted', 'contacted', 'replied', 'call', 'client', 'closed'];
const STAGE_LABEL = { new: 'Not contacted', drafted: 'Email drafted', contacted: 'Contacted', replied: 'Replied', call: 'Call', client: 'Client', closed: 'Closed' };
const RANK = { new: 0, drafted: 1, contacted: 2, closed: 2, replied: 3, call: 4, client: 5 };
function stageOf(status) {
  const s = norm(status);
  if (!s || s === 'new' || s.startsWith('not contacted')) return 'new';
  if (/client|won|paid|signed|retainer/.test(s)) return 'client';
  if (/^(called|phoned)/.test(s) && !/booked|scheduled|meeting/.test(s)) {
    if (/not interested|declined|do not contact|wrong number/.test(s)) return 'closed';
    if (/interested|demo|send details/.test(s)) return 'replied';
    return 'contacted';
  }
  if (/call|meeting|demo booked|proposal/.test(s)) return 'call';
  if (/closed|lost|not interested|no reply|declined|bounced|do not contact/.test(s)) return 'closed';
  if (/repl|sample|interested|responded/.test(s)) return 'replied';
  if (/draft/.test(s)) return 'drafted';
  return 'contacted';
}
const CH = { DM: 'var(--c-dm)', email: 'var(--c-email)', 'phone / walk-in': 'var(--c-phone)' };
const chKey = c => { const s = norm(c); if (/insta|dm|linkedin|twitter|x dm/.test(s)) return 'DM'; if (s.includes('mail')) return 'email'; if (s.includes('phone') || s.includes('walk')) return 'phone / walk-in'; return c || 'other'; };
const chColor = c => CH[chKey(c)] || 'var(--c-other)';

/* ---------- merge emails into leads ---------- */
const emailByName = {};
for (const e of DATA.emails) emailByName[norm(e.name)] = e;
const emailStage = e => {
  const s = norm(e.status);
  if (s === 'replied' || norm(e.reply)) return 'replied';
  if (/closed|bounced|do not contact/.test(s)) return 'closed';
  if (s === 'sent' || isDate(e.sent_on)) return 'contacted';
  return 'drafted';
};
const leads = DATA.leads.map(l => {
  const e = emailByName[norm(l.name)];
  let stage = stageOf(l.status), channel = chKey(l.channel);
  let contactDate = isDate(l.last_contact) ? l.last_contact : '';
  if (e) {
    const es = emailStage(e);
    if (RANK[es] > RANK[stage] || (stage === 'new' && es === 'drafted')) stage = es;
    if (isDate(e.sent_on) && !contactDate) contactDate = e.sent_on;
  }
  if (RANK[stage] >= 2 && !contactDate) contactDate = (l.status.match(/\d{4}-\d{2}-\d{2}/) || [''])[0];
  let replyDate = '';
  if (RANK[stage] >= 3) replyDate = (l.status.match(/\d{4}-\d{2}-\d{2}/) || [])[0] || contactDate;
  return { ...l, stage, channel, contactDate, replyDate, email: e };
});
const leadNames = new Set(DATA.leads.map(l => norm(l.name)));
for (const e of DATA.emails) if (!leadNames.has(norm(e.name))) {
  const stage = emailStage(e);
  leads.push({ added_on: e.date_drafted, name: e.name, type: e.type, category: '', contact: e.to_email, link: '', offer: e.offer, channel: 'email', status: e.status, last_contact: e.sent_on, follow_up_due: e.follow_up_due, fit_1to5: '', pitch_angle: e.subject, notes: e.notes, stage, contactDate: isDate(e.sent_on) ? e.sent_on : '', replyDate: RANK[stage] >= 3 ? e.sent_on : '', email: e });
}
const reached = (l, st) => RANK[l.stage] >= RANK[st] && !(st !== 'contacted' && l.stage === 'closed');

/* ---------- header + KPIs ---------- */
const SEND = CFG.mode === 'send';
$('#mode').className = 'mode ' + (SEND ? 'send' : 'draft');
$('#mode').textContent = SEND ? 'Auto-send on' : 'Draft mode';
$('#tagline').textContent = (CFG.business ? CFG.business + ' · ' : '') + 'client outreach';
const contacted = leads.filter(l => RANK[l.stage] >= 2);
const replied = leads.filter(l => RANK[l.stage] >= 3);
const emailsSent = DATA.emails.filter(e => emailStage(e) !== 'drafted');
const draftsWaiting = DATA.emails.filter(e => norm(e.status) === 'draft');
const followDue = [];
for (const l of leads) if (isDate(l.follow_up_due) && l.follow_up_due <= TODAY && RANK[l.stage] >= 2 && !['closed', 'client', 'replied', 'call'].includes(l.stage)) followDue.push(l);
const dmOpen = DATA.dms.filter(r => !['yes', 'skipped'].includes(norm(r.done)) && isDate(r.due));
const dmDue = dmOpen.filter(r => r.due <= TODAY);
const types = Object.entries(leads.reduce((m, l) => (m[l.type || 'other'] = (m[l.type || 'other'] || 0) + 1, m), {})).sort((a, b) => b[1] - a[1]);
const kpis = [
  ['Leads', leads.length, types.slice(0, 2).map(([k, v]) => `${v} ${k.split(' ')[0]}`).join(' · ')],
  ['Contacted', contacted.length, `${leads.length ? Math.round(contacted.length / leads.length * 100) : 0}% of leads`],
  ['Emails', `${emailsSent.length}<small>/ ${DATA.emails.length}</small>`, 'sent / written'],
  ['Replies', replied.length, replied.map(l => l.name.split(' (')[0]).slice(0, 2).join(', ') || 'none yet'],
  ['Reply rate', contacted.length ? `${(replied.length / contacted.length * 100).toFixed(0)}<small>%</small>` : '–', 'replies ÷ contacted'],
  ['Follow-ups due', followDue.length, 'today or overdue', followDue.length > 0],
  ['Drafts waiting', draftsWaiting.length, 'in your Gmail drafts', draftsWaiting.length > 0],
  ['DMs due', dmDue.length, 'today or overdue', dmDue.length > 0],
];
$('#kpis').append(...kpis.map(([k, v, n, hot]) => { const d = el('div', { class: 'kpi' + (hot ? ' hot' : '') }, el('div', { class: 'label' }, k), el('div', { class: 'v' }), el('div', { class: 'n' }, n)); d.querySelector('.v').innerHTML = String(v); return d; }));
$('#today').textContent = fmtDay(TODAY) + ' ' + TODAY.slice(0, 4);
$('#built').textContent = DATA.built_at;

/* ---------- editing (when opened through the tracker) ---------- */
const LIVE = location.protocol.startsWith('http');
$('#livebar').className = 'livebar' + (LIVE ? ' on' : '');
$('#livebar').innerHTML = LIVE ? 'Editing on: buttons save straight to your CSVs.' : 'Read-only copy. To mark DMs sent, log calls or add notes, run <b>/outreach-os:tracker</b> and edit from there.';
async function post(req) {
  const r = await fetch('/api/update', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(req) });
  const j = await r.json().catch(() => ({ error: 'Server error' }));
  if (!r.ok || !j.ok) throw new Error(j.error || 'Save failed');
}
const keepScroll = () => { try { sessionStorage.setItem('y', String(scrollY)); } catch {} };
try { const y = sessionStorage.getItem('y'); if (y) { sessionStorage.removeItem('y'); addEventListener('load', () => scrollTo(0, +y)); } } catch {}
async function quick(req, btn) {
  btn.disabled = true; btn.textContent = 'Saving…';
  try { await post(req); keepScroll(); location.reload(); }
  catch (e) { btn.disabled = false; btn.textContent = 'Error'; alert(e.message); }
}
const STATUS_OPTS = () => [['', 'Keep status (note only)'], [`DM sent ${TODAY}`, 'DM sent'], [`email sent ${TODAY}`, 'Email sent'], [`replied ${TODAY}`, 'Replied'], [`call booked ${TODAY}`, 'Call / meeting booked'], [`not interested ${TODAY}`, 'Not interested'], [`client ${TODAY}`, 'Client (won)'], ['do not contact', 'Do not contact']];
let mReq = null;
function openModal(mode, base, title) {
  mReq = { mode, base };
  $('#mtitle').textContent = title; $('#mwho').textContent = base.name;
  $('#fOutcome').style.display = mode === 'call' ? '' : 'none';
  $('#fStatus').style.display = mode === 'lead' ? '' : 'none';
  $('#fDate').style.display = mode === 'note' ? 'none' : '';
  const ss = $('#mStatus'); ss.innerHTML = ''; ss.append(...STATUS_OPTS().map(([v, t]) => el('option', { value: v }, t)));
  $('#mOutcome').value = 'interested'; $('#mDate').value = ''; $('#mNote').value = ''; $('#merr').textContent = '';
  $('#mbg').classList.add('open'); setTimeout(() => (mode === 'note' ? $('#mNote') : mode === 'call' ? $('#mOutcome') : $('#mStatus')).focus(), 30);
}
const closeModal = () => $('#mbg').classList.remove('open');
$('#mcancel').onclick = closeModal;
$('#mbg').addEventListener('click', e => { if (e.target === $('#mbg')) closeModal(); });
addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });
$('#mform').addEventListener('submit', async e => {
  e.preventDefault();
  const { mode, base } = mReq, note = $('#mNote').value.trim(), dt = $('#mDate').value;
  let req;
  if (mode === 'call') req = { ...base, action: 'called', outcome: $('#mOutcome').value, date: dt, note };
  else if (mode === 'lead') req = $('#mStatus').value ? { ...base, action: 'status', status: $('#mStatus').value, date: dt, note } : { ...base, action: 'note', note };
  else req = { ...base, action: 'note', note };
  if (req.action === 'note' && !note) { $('#merr').textContent = 'Write a note or pick a status.'; return; }
  $('#msave').disabled = true; $('#msave').textContent = 'Saving…';
  try { await post(req); keepScroll(); location.reload(); }
  catch (err) { $('#merr').textContent = err.message; $('#msave').disabled = false; $('#msave').textContent = 'Save'; }
});
const leadBtns = l => LIVE ? [el('button', { class: 'edit', onclick: () => openModal('lead', { kind: 'lead', name: l.name }, 'Update lead') }, 'Update'), el('button', { class: 'edit', onclick: () => openModal('note', { kind: 'lead', name: l.name }, 'Add note') }, 'Note')] : [];

/* ---------- Today ---------- */
async function copy(text, btn) {
  try { await navigator.clipboard.writeText(text); }
  catch { const t = el('textarea', { style: 'position:fixed;opacity:0' }); t.value = text; document.body.append(t); t.select(); document.execCommand('copy'); t.remove(); }
  btn.textContent = 'Copied'; btn.classList.add('ok'); setTimeout(() => { btn.textContent = 'Copy message'; btn.classList.remove('ok'); }, 1600);
}
const dueTag = d => el('span', { class: 'due ' + (d < TODAY ? 'over' : d === TODAY ? 'now' : '') }, d < TODAY ? `overdue · ${fmtDay(d)}` : d === TODAY ? 'due today' : fmtDay(d));
const dmCard = r => {
  const url = safeUrl(r.profile);
  return el('div', { class: 'todo' },
    el('div', { class: 'tp' }, el('div', { class: 'who' }, r.name), dueTag(r.due)),
    el('div', { class: 'what' }, el('span', { class: 'ch' }, el('i', { style: 'background:var(--c-dm)' }), r.platform || 'DM'), ' · ', r.what_to_do),
    r.message_to_send ? el('div', { class: 'msg' }, r.message_to_send) : null,
    el('div', { class: 'row' }, r.message_to_send ? el('button', { onclick: e => copy(r.message_to_send, e.currentTarget) }, 'Copy message') : null, url ? el('a', { class: 'btn', href: url, target: '_blank', rel: 'noopener' }, 'Open profile ↗') : el('span', { class: 'due' }, r.profile)),
    LIVE ? el('div', { class: 'row' },
      el('button', { class: 'edit pri', onclick: e => quick({ kind: 'dm', idx: DATA.dms.indexOf(r), name: r.name, action: 'sent' }, e.currentTarget) }, '✓ Mark sent'),
      el('button', { class: 'edit', onclick: () => openModal('note', { kind: 'dm', idx: DATA.dms.indexOf(r), name: r.name }, 'Add note') }, 'Note'),
      el('button', { class: 'edit', onclick: e => { if (confirm('Skip this DM? It leaves the to-do list.')) quick({ kind: 'dm', idx: DATA.dms.indexOf(r), name: r.name, action: 'skip' }, e.currentTarget); } }, 'Skip')) : null);
};
const fuCard = l => {
  const e = l.email;
  const where = e ? `Email · ${e.to_email}` : `${l.channel}${l.contact ? ' · ' + l.contact : ''}`;
  const n = e ? (+e.follow_ups || 0) + 1 : 0;
  return el('div', { class: 'todo' },
    el('div', { class: 'tp' }, el('div', { class: 'who' }, l.name), dueTag(l.follow_up_due)),
    el('div', { class: 'what' }, el('span', { class: 'ch' }, el('i', { style: 'background:' + chColor(l.channel) }), n ? `Follow-up ${n}` : 'Follow-up'), ' · ', where),
    el('div', { class: 'msg' }, `${l.status}${e && e.subject ? '\n“' + e.subject + '”' : ''}${l.notes ? '\n' + l.notes : ''}`),
    el('div', { class: 'row' }, e ? el('span', { class: 'due' }, SEND ? 'Sent by the next run' : 'Drafted in Gmail by the next run') : null, safeUrl(l.link) ? el('a', { class: 'btn', href: l.link, target: '_blank', rel: 'noopener' }, 'Open link ↗') : null, ...leadBtns(l)));
};
const draftCard = e => el('div', { class: 'todo' },
  el('div', { class: 'tp' }, el('div', { class: 'who' }, e.name), el('span', { class: 'due now' }, 'draft · ' + (isDate(e.date_drafted) ? fmtDay(e.date_drafted) : ''))),
  el('div', { class: 'what' }, el('span', { class: 'ch' }, el('i', { style: 'background:var(--c-email)' }), 'Waiting in Gmail drafts'), ' · ', e.to_email),
  el('div', { class: 'msg' }, `“${e.subject}”\nRead it, edit if you like, and press Send in Gmail. The next run notices it went out.`));
const dmNames = new Set(dmOpen.map(r => norm(r.name)));
const prio = leads.filter(l => /^\d+$/.test((l.call_priority || '').trim())).sort((a, b) => Number(a.call_priority) - Number(b.call_priority));
const prioNames = new Set(prio.map(l => norm(l.name)));
const todayCards = [...draftsWaiting.map(draftCard), ...dmDue.sort((a, b) => a.due.localeCompare(b.due)).map(dmCard), ...followDue.filter(l => !dmNames.has(norm(l.name)) && !prioNames.has(norm(l.name))).sort((a, b) => a.follow_up_due.localeCompare(b.follow_up_due)).map(fuCard)];
$('#todayList').append(...(todayCards.length ? todayCards : [el('div', { class: 'empty' }, 'Nothing due today.')]));
const soonEnd = addDays(TODAY, 7);
const soonDm = dmOpen.filter(r => r.due > TODAY && r.due <= soonEnd).sort((a, b) => a.due.localeCompare(b.due));
const soonFu = leads.filter(l => isDate(l.follow_up_due) && l.follow_up_due > TODAY && l.follow_up_due <= soonEnd && RANK[l.stage] >= 2 && !['closed', 'client', 'replied', 'call'].includes(l.stage) && !dmNames.has(norm(l.name)));
const soonN = soonDm.length + soonFu.length;
$('#soonSum').textContent = `Coming up in the next 7 days (${soonN})`;
$('#soonList').append(...soonDm.map(dmCard), ...soonFu.map(fuCard));
if (!todayCards.length && soonN) $('#soonWrap').open = true;
if (!soonN) $('#soonWrap').style.display = 'none';

/* ---------- Priority calls + calls ---------- */
const telOf = s => (s || '').replace(/[^\d+]/g, '');
const prioCard = l => {
  const ph = (l.call_phone || l.contact || '').trim(), tel = telOf(ph);
  return el('div', { class: 'todo' },
    el('div', { class: 'tp' }, el('div', { class: 'who' }, el('span', { class: 'num' }, '#' + l.call_priority), l.name), el('span', { class: 'due' }, l.category || '')),
    el('div', { class: 'what' }, el('span', { class: 'ch' }, el('i', { style: 'background:var(--c-phone)' }), 'Call'), ' · ', ph || 'no number yet', ' · ', l.status || 'new'),
    l.call_why ? el('div', { class: 'msg' }, l.call_why) : null,
    el('div', { class: 'row' }, tel.length >= 7 ? el('a', { class: 'btn', href: 'tel:' + tel }, 'Call ↗') : null, safeUrl(l.link) ? el('a', { class: 'btn', href: l.link, target: '_blank', rel: 'noopener' }, 'Open link ↗') : null),
    LIVE ? el('div', { class: 'row' },
      el('button', { class: 'edit pri', onclick: () => openModal('call', { kind: 'lead', name: l.name }, 'Log call') }, '✓ Called'),
      el('button', { class: 'edit', onclick: e => quick({ kind: 'lead', name: l.name, action: 'called', outcome: 'no answer' }, e.currentTarget) }, 'No answer'),
      el('button', { class: 'edit', onclick: e => { if (confirm('Take this off the priority list?')) quick({ kind: 'lead', name: l.name, action: 'unprioritize' }, e.currentTarget); } }, 'Remove')) : null);
};
$('#prioSub').textContent = `${prio.length} calls in order. Logging an outcome takes a call off this list (No answer keeps it here).`;
$('#prioList').append(...prio.map(prioCard));
if (!prio.length) $('#prioSec').style.display = 'none';
const PER_DAY = CFG.calls_per_day || 15;
const toCall = leads.filter(l => chKey(l.channel) === 'phone / walk-in' && l.stage === 'new' && l.contact && !prioNames.has(norm(l.name)))
  .sort((a, b) => (Number(b.fit_1to5) || 0) - (Number(a.fit_1to5) || 0) || (a.added_on || '').localeCompare(b.added_on || ''));
const called = leads.filter(l => /^(called|phoned)/.test(norm(l.status)));
const callCard = l => {
  const tel = telOf(l.contact);
  return el('div', { class: 'todo' },
    el('div', { class: 'tp' }, el('div', { class: 'who' }, l.name), el('span', { class: 'due' }, l.category || '')),
    el('div', { class: 'what' }, el('span', { class: 'ch' }, el('i', { style: 'background:var(--c-phone)' }), 'Call'), ' · ', l.contact),
    l.pitch_angle ? el('div', { class: 'msg' }, l.pitch_angle) : null,
    el('div', { class: 'row' }, el('a', { class: 'btn', href: 'tel:' + tel }, 'Call ↗'), safeUrl(l.link) ? el('a', { class: 'btn', href: l.link, target: '_blank', rel: 'noopener' }, 'Open link ↗') : null),
    LIVE ? el('div', { class: 'row' },
      el('button', { class: 'edit pri', onclick: () => openModal('call', { kind: 'lead', name: l.name }, 'Log call') }, '✓ Called'),
      el('button', { class: 'edit', onclick: e => quick({ kind: 'lead', name: l.name, action: 'called', outcome: 'no answer' }, e.currentTarget) }, 'No answer'),
      el('button', { class: 'edit', onclick: () => openModal('note', { kind: 'lead', name: l.name }, 'Add note') }, 'Note')) : null);
};
$('#callSub').textContent = `${toCall.length} businesses not called yet · ${called.length} called so far. Today's ${Math.min(PER_DAY, toCall.length)}, best fit first.` + (LIVE ? ' After each call press Called (or No answer).' : '');
$('#callList').append(...(toCall.length ? toCall.slice(0, PER_DAY).map(callCard) : [el('div', { class: 'empty' }, 'No businesses left to call.')]));
const rest = toCall.slice(PER_DAY);
$('#callSum').textContent = `Everyone else to call (${rest.length})`;
$('#callMore').append(...rest.map(callCard));
if (!rest.length) $('#callWrap').style.display = 'none';
if (!toCall.length && !called.length) $('#callSec').style.display = 'none';

/* ---------- charts ---------- */
const NS = 'http://www.w3.org/2000/svg';
const sv = (tag, attrs = {}) => { const n = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v); return n; };
function dayRange(dates) {
  const ds = dates.filter(isDate).sort(); if (!ds.length) return [];
  let start = ds[0], end = ds[ds.length - 1] > TODAY ? ds[ds.length - 1] : TODAY;
  if (start > addDays(end, -13)) start = addDays(end, -13);
  const out = []; for (let d = start; d <= end; d = addDays(d, 1)) out.push(d); return out;
}
function barChart(host, days, series, opts = {}) {
  host.innerHTML = '';
  if (!days.length) { host.append(el('div', { class: 'empty' }, opts.empty || 'No data yet.')); return; }
  const W = Math.max(host.clientWidth, 280), H = opts.h || 200, L = 26, R = opts.line ? 30 : 8, T = 12, B = 24;
  const tot = d => series.reduce((s, x) => s + (x.values[d] || 0), 0);
  const max = Math.max(1, ...days.map(tot));
  const yMax = max <= 5 ? max : Math.ceil(max / 4) * 4;
  const svg = sv('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}` });
  const iw = W - L - R, ih = H - T - B, bw = iw / days.length;
  const ticks = yMax <= 5 ? Array.from({ length: yMax + 1 }, (_, i) => i) : [0, yMax / 2, yMax];
  for (const t of ticks) {
    const y = T + ih - t / yMax * ih;
    svg.append(sv('line', { x1: L, x2: W - R, y1: y, y2: y, stroke: '#E4E7EE', 'stroke-width': 1 }));
    const tx = sv('text', { x: L - 6, y: y + 3, 'text-anchor': 'end' }); tx.textContent = t; svg.append(tx);
  }
  const every = Math.ceil(days.length / Math.max(2, Math.floor(iw / 52)));
  days.forEach((d, i) => {
    let y = T + ih; const x = L + i * bw + bw * 0.18, w = Math.max(2, bw * 0.64);
    const parts = [];
    for (const s of series) {
      const v = s.values[d] || 0; if (!v) continue;
      const h = v / yMax * ih; y -= h;
      svg.append(sv('rect', { x, y, width: w, height: Math.max(h - 1, 1), fill: s.color, rx: 2 })); parts.push(`${s.key}: ${v}`);
    }
    const hit = sv('rect', { x: L + i * bw, y: T, width: bw, height: ih, fill: 'transparent' });
    const title = sv('title'); title.textContent = `${fmtDay(d)}: ${tot(d)}${parts.length ? ' (' + parts.join(', ') + ')' : ''}`; hit.append(title); svg.append(hit);
    if (tot(d) && bw > 16) { const t = sv('text', { x: x + w / 2, y: y - 4, 'text-anchor': 'middle' }); t.textContent = tot(d); t.style.fill = '#14213D'; svg.append(t); }
    if (i % every === 0 || (i === days.length - 1 && i % every >= every * 0.6)) { const t = sv('text', { x: L + i * bw + bw / 2, y: H - 7, 'text-anchor': 'middle' }); t.textContent = fmtDay(d); svg.append(t); }
  });
  if (opts.line) {
    const lv = opts.line.values, lmax = Math.max(1, ...days.map(d => lv[d] || 0));
    const pts = days.map((d, i) => `${L + i * bw + bw / 2},${T + ih - (lv[d] || 0) / lmax * ih}`).join(' ');
    svg.append(sv('polyline', { points: pts, fill: 'none', stroke: '#C98A45', 'stroke-width': 2 }));
    const t = sv('text', { x: W - R + 4, y: T + 8 }); t.textContent = lmax; t.style.fill = '#C98A45'; svg.append(t);
  }
  host.append(svg);
}
function hbars(host, rows) {
  host.innerHTML = '';
  if (!rows.length) { host.append(el('div', { class: 'empty' }, 'No data yet.')); return; }
  const max = Math.max(1, ...rows.map(r => r.total));
  host.append(...rows.map(r => el('div', { class: 'hb' },
    el('div', { class: 'k', title: r.key }, r.key),
    el('div', { class: 't' }, ...r.parts.map(p => el('span', { style: `width:${p.v / max * 100}%;background:${p.color}`, title: `${p.label}: ${p.v}` }))),
    el('div', { class: 'c' }, r.label ?? r.total))));
}
const CH_ORDER = ['email', 'DM', 'phone / walk-in'];
const chans = [...new Set([...CH_ORDER, ...leads.map(l => l.channel)])].filter(c => leads.some(l => l.channel === c));
$('#chLegend').append(...chans.map(c => el('span', {}, el('i', { style: 'background:' + chColor(c) }), c)));
function drawCharts() {
  const withDate = contacted.filter(l => isDate(l.contactDate));
  const days = dayRange(withDate.map(l => l.contactDate));
  barChart($('#perDay'), days, chans.map(c => ({ key: c, color: chColor(c), values: withDate.filter(l => l.channel === c).reduce((m, l) => (m[l.contactDate] = (m[l.contactDate] || 0) + 1, m), {}) })), { empty: 'No one contacted yet.' });
  const rep = replied.filter(l => isDate(l.replyDate));
  const rdays = dayRange([...rep.map(l => l.replyDate), ...withDate.map(l => l.contactDate)]);
  const perDayR = rep.reduce((m, l) => (m[l.replyDate] = (m[l.replyDate] || 0) + 1, m), {});
  let run = 0; const cum = {}; for (const d of rdays) { run += perDayR[d] || 0; cum[d] = run; }
  barChart($('#replies'), rdays, [{ key: 'replies', color: '#2F7D5B', values: perDayR }], { h: 160, line: { values: cum }, empty: 'No replies yet.' });
}
const steps = [['Leads', leads.length], ['Contacted', contacted.length], ['Replied', replied.length], ['Call', leads.filter(l => reached(l, 'call')).length], ['Client', leads.filter(l => reached(l, 'client')).length]];
$('#funnel').append(...steps.map(([k, v], i) => el('div', { class: 'fs' },
  el('div', { class: 'k' }, k),
  el('div', { class: 't' }, el('span', { style: `width:${leads.length ? v / leads.length * 100 : 0}%;${i ? '' : 'opacity:.25'}` })),
  el('div', { class: 'c' }, v, i ? el('em', {}, steps[i - 1][1] ? `${Math.round(v / steps[i - 1][1] * 100)}% of prev` : '–') : el('em', {}, 'total')))));
const split = key => {
  const m = {};
  for (const l of leads) { const k = l[key] || '—'; (m[k] ||= { key: k, c: 0, n: 0 }); RANK[l.stage] >= 2 ? m[k].c++ : m[k].n++; }
  return Object.values(m).map(r => ({ key: r.key, total: r.c + r.n, label: r.c ? `${r.c}/${r.c + r.n}` : r.c + r.n, parts: [{ v: r.c, color: 'var(--navy)', label: 'contacted' }, { v: r.n, color: '#DDE1EA', label: 'not contacted' }] })).sort((a, b) => b.total - a.total);
};
hbars($('#byType'), split('type'));
const cats = split('category');
hbars($('#byCat'), cats.length > 8 ? [...cats.slice(0, 7), cats.slice(7).reduce((o, r) => (o.total += r.total, o.parts[0].v += r.parts[0].v, o.parts[1].v += r.parts[1].v, o.label = o.parts[0].v ? `${o.parts[0].v}/${o.total}` : o.total, o), { key: `Other (${cats.length - 7})`, total: 0, parts: [{ v: 0, color: 'var(--navy)', label: 'contacted' }, { v: 0, color: '#DDE1EA', label: 'not contacted' }] })] : cats);
const STAGE_COLOR = { new: '#DDE1EA', drafted: 'var(--gold)', contacted: 'var(--navy)', replied: 'var(--good)', call: 'var(--good)', client: 'var(--gold2)', closed: '#B7BECB' };
hbars($('#byStatus'), STAGES.map(s => ({ key: STAGE_LABEL[s], total: leads.filter(l => l.stage === s).length, parts: [{ v: leads.filter(l => l.stage === s).length, color: STAGE_COLOR[s], label: STAGE_LABEL[s] }] })).filter(r => r.total));
drawCharts();
let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(drawCharts, 120); });

/* ---------- tables ---------- */
function table(tbl, cols, rows, state) {
  const thead = tbl.tHead, tbody = tbl.tBodies[0];
  thead.innerHTML = ''; tbody.innerHTML = '';
  thead.append(el('tr', {}, ...cols.map(c => el('th', { class: state.sort === c.k ? 'sorted' : '', onclick: () => { state.dir = state.sort === c.k ? -state.dir : 1; state.sort = c.k; state.render(); } }, c.h + (state.sort === c.k ? (state.dir > 0 ? ' ↑' : ' ↓') : '')))));
  const col = cols.find(c => c.k === state.sort);
  if (col) rows = [...rows].sort((a, b) => { const x = col.v ? col.v(a) : a[col.k], y = col.v ? col.v(b) : b[col.k]; return (typeof x === 'number' && typeof y === 'number' ? x - y : String(x || '').localeCompare(String(y || ''), undefined, { numeric: true })) * state.dir; });
  tbody.append(...rows.map(r => el('tr', {}, ...cols.map(c => c.td(r)))));
  return rows.length;
}
const pill = st => el('span', { class: 'pill st-' + st }, STAGE_LABEL[st]);
const chCell = c => el('span', { class: 'ch' }, el('i', { style: 'background:' + chColor(c) }), c);
const fill = (sel, label, vals) => { const s = $(sel); s.append(el('option', { value: '' }, label), ...vals.map(v => el('option', { value: v }, v))); };
fill('#fType', 'All types', [...new Set(leads.map(l => l.type).filter(Boolean))].sort());
fill('#fChannel', 'All channels', chans);
$('#fStage').append(el('option', { value: '' }, 'All statuses'), ...STAGES.filter(s => leads.some(l => l.stage === s)).map(s => el('option', { value: s }, STAGE_LABEL[s])));
fill('#fCat', 'All categories', [...new Set(leads.map(l => l.category).filter(Boolean))].sort((a, b) => a.localeCompare(b)));
const leadCols = [
  { h: 'Name', k: 'name', td: l => el('td', { class: 'nm' }, el('b', {}, safeUrl(l.link) ? el('a', { href: l.link, target: '_blank', rel: 'noopener' }, l.name) : l.name), l.pitch_angle ? el('div', { class: 'pa' }, l.pitch_angle) : null, l.notes ? el('div', { class: 'pa' }, '· ' + l.notes) : null, el('div', { class: 'mob' }, pill(l.stage), chCell(l.channel), l.category ? el('span', { class: 'due' }, l.category) : null, isDate(l.follow_up_due) ? dueTag(l.follow_up_due) : null), LIVE ? el('div', { class: 'row tdact' }, ...leadBtns(l)) : null) },
  { h: 'Type', k: 'type', td: l => el('td', {}, l.type) },
  { h: 'Category', k: 'category', td: l => el('td', {}, l.category) },
  { h: 'Channel', k: 'channel', td: l => el('td', {}, chCell(l.channel)) },
  { h: 'Status', k: 'stage', v: l => RANK[l.stage] * 10 + STAGES.indexOf(l.stage), td: l => el('td', { title: l.status }, pill(l.stage)) },
  { h: 'Last contact', k: 'contactDate', td: l => el('td', { class: 'mono' }, l.contactDate ? fmtDay(l.contactDate) : '–') },
  { h: 'Follow-up', k: 'follow_up_due', td: l => el('td', { class: 'mono' }, isDate(l.follow_up_due) ? dueTag(l.follow_up_due) : '–') },
  { h: 'Fit', k: 'fit_1to5', v: l => +l.fit_1to5 || 0, td: l => el('td', { class: 'mono' }, l.fit_1to5 || '–') },
  { h: 'Contact', k: 'contact', td: l => el('td', { style: 'min-width:160px;font-size:11.5px;color:var(--muted);overflow-wrap:anywhere' }, l.contact) },
];
const ls = { sort: 'stage', dir: -1, render: renderLeads };
function renderLeads() {
  const q = norm($('#q').value), ty = $('#fType').value, ch = $('#fChannel').value, st = $('#fStage').value, ca = $('#fCat').value;
  const rows = leads.filter(l => (!ty || l.type === ty) && (!ch || l.channel === ch) && (!st || l.stage === st) && (!ca || l.category === ca) &&
    (!q || [l.name, l.category, l.type, l.contact, l.pitch_angle, l.notes, l.status, l.offer].join(' ').toLowerCase().includes(q)));
  const n = table($('#leadsT'), leadCols, rows, ls);
  $('#leadCount').textContent = `${n} of ${leads.length} leads`;
}
['#q', '#fType', '#fChannel', '#fStage', '#fCat'].forEach(s => $(s).addEventListener('input', renderLeads));
renderLeads();
const emailCols = [
  { h: 'Written', k: 'date_drafted', td: e => el('td', { class: 'mono' }, isDate(e.date_drafted) ? fmtDay(e.date_drafted) : e.date_drafted) },
  { h: 'Name', k: 'name', td: e => el('td', { class: 'nm' }, el('b', {}, e.name), el('div', { class: 'pa' }, e.to_email)) },
  { h: 'Subject', k: 'subject', td: e => el('td', { style: 'min-width:180px' }, e.subject) },
  { h: 'Status', k: 'status', td: e => el('td', { title: e.status }, pill(emailStage(e)), el('div', { class: 'pa', style: 'color:var(--muted);font-size:11px;margin-top:3px' }, e.status)) },
  { h: 'Sent', k: 'sent_on', td: e => el('td', { class: 'mono' }, isDate(e.sent_on) ? fmtDay(e.sent_on) : '–') },
  { h: 'Follow-ups', k: 'follow_ups', td: e => el('td', { class: 'mono' }, `${+e.follow_ups || 0}/2`) },
  { h: 'Next', k: 'follow_up_due', td: e => el('td', { class: 'mono' }, isDate(e.follow_up_due) ? dueTag(e.follow_up_due) : '–') },
  { h: 'Reply / notes', k: 'reply', td: e => el('td', { style: 'min-width:200px;font-size:12px' }, e.reply ? el('div', { style: 'color:var(--good)' }, e.reply) : null, e.notes ? el('div', { style: 'color:var(--muted)' }, e.notes) : null, !e.reply && !e.notes ? '–' : null) },
];
const es = { sort: 'date_drafted', dir: -1, render: () => table($('#emailsT'), emailCols, DATA.emails, es) };
es.render();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    ws = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else oos.find_workspace()
    if not ws:
        sys.exit("No Outreach OS workspace found.")
    print("wrote", build(ws))
