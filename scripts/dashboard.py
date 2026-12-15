#!/usr/bin/env python3
"""Build dashboard.html in the workspace from the CSVs.

  python3 scripts/dashboard.py [workspace]

An app-style page with a sidebar: Dashboard, Needs reply, Follow-ups due, Calls, Contacts, Sent emails,
Batches and Email writing. The data is inlined, so the file opens by double-click (read-only). Open it
through the tracker (/outreach-os:tracker) to edit from the page. "Today" is worked out in the browser,
so a page built yesterday still shows what is due today. No web fonts, no scripts from the internet.
"""
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oos  # noqa: E402


def page_config(cfg):
    """The parts of the settings the page shows (never anything secret)."""
    lim = cfg["limits"]
    return {
        "mode": cfg["mode"],
        "business": cfg["you"].get("business", ""),
        "name": cfg["you"].get("name", ""),
        "calls_per_day": int(lim.get("calls_per_day", 15)),
        "cold_per_day": int(lim.get("cold_emails_per_day", 10)),
        "follow_ups": min(2, int(lim.get("follow_ups", 2))),
        "gaps": [int(x) for x in lim.get("follow_up_after_days", [4, 10])],
        "signature": cfg["signature"],
        "opt_out": cfg.get("opt_out_line", ""),
        "targets": [{"segment": t.get("segment", ""), "angle": t.get("angle", "")} for t in cfg.get("targets", [])],
        "free_offer": cfg.get("offer", {}).get("free_offer", ""),
        "never_mention": cfg["rules"].get("never_mention", []),
    }


def build(ws):
    cfg = oos.load_config(ws)
    data = {k: oos.load(ws, k)[1] for k in ("leads", "emails", "dms")}
    data["built_at"] = os.environ.get("OUTREACH_OS_BUILT_AT") or datetime.now().strftime("%Y-%m-%d %H:%M")
    data["cfg"] = page_config(cfg)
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
<link rel="icon" href="data:,">
<style>
:root{
  --bg:#0b0e14; --side:#0e1219; --panel:#121720; --panel2:#171e29; --line:#212937; --line2:#2c3646;
  --text:#e6e9ef; --muted:#8a94a6; --dim:#5a6476;
  --blue:#3b82f6; --blue2:#2563eb; --green:#22c55e; --amber:#f5a524; --red:#ef4444; --violet:#a78bfa; --teal:#2dd4bf;
  --sans:ui-sans-serif,"Helvetica Neue",Helvetica,Arial,system-ui,sans-serif; --mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace;
}
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--text);font-family:var(--sans);font-size:13.5px;line-height:1.45;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
button,select,input,textarea{font-family:inherit}
.app{display:grid;grid-template-columns:236px minmax(0,1fr);min-height:100vh}

/* sidebar */
.side{background:var(--side);border-right:1px solid var(--line);display:flex;flex-direction:column;position:sticky;top:0;height:100vh;overflow-y:auto}
.acct{display:flex;gap:10px;align-items:center;padding:16px 14px 14px;border-bottom:1px solid var(--line)}
.logo{width:32px;height:32px;border-radius:8px;background:linear-gradient(135deg,#3b82f6,#6366f1);display:grid;place-items:center;font-weight:700;font-size:14px;color:#fff;flex:none}
.acct b{display:block;font-size:13.5px;font-weight:600}
.acct small{display:block;font-size:11px;color:var(--muted);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;max-width:160px}
.navh{font-size:10.5px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:var(--dim);padding:16px 16px 6px}
.nav a{display:flex;align-items:center;gap:10px;margin:1px 8px;padding:7px 10px;border-radius:7px;color:#c3c9d4;font-size:13px}
.nav a:hover{background:var(--panel)}
.nav a.on{background:rgba(59,130,246,.14);color:#fff}
.nav a.on .ic{color:var(--blue)}
.ic{width:16px;text-align:center;color:var(--muted);font-size:13px;flex:none}
.badge{margin-left:auto;font-size:10.5px;font-weight:600;min-width:20px;height:18px;padding:0 6px;border-radius:9px;display:grid;place-items:center;background:var(--panel2);color:var(--muted)}
.badge.hot{background:var(--red);color:#fff}
.badge.warm{background:rgba(245,165,36,.18);color:var(--amber)}
.sidefoot{margin-top:auto;padding:14px 16px;border-top:1px solid var(--line);font-size:11.5px;color:var(--muted);display:flex;flex-direction:column;gap:4px}
.dot{display:inline-block;width:7px;height:7px;border-radius:50%;background:var(--green);margin-right:6px;vertical-align:1px}
.dot.off{background:var(--dim)}
.modechip{display:inline-block;font-size:10.5px;font-weight:600;padding:2px 8px;border-radius:6px;background:rgba(167,139,250,.14);color:var(--violet)}
.modechip.send{background:rgba(239,68,68,.15);color:#ff8a8a}

/* main */
.main{min-width:0;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:16px 24px;border-bottom:1px solid var(--line);position:sticky;top:0;background:rgba(11,14,20,.92);backdrop-filter:blur(8px);z-index:5}
.top h1{margin:0;font-size:20px;font-weight:700;letter-spacing:-.01em}
.top .sub{font-size:12px;color:var(--muted);margin-top:2px}
.tbtns{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.btn{font-size:12.5px;font-weight:500;background:var(--panel);color:var(--text);border:1px solid var(--line2);border-radius:8px;padding:7px 12px;cursor:pointer;white-space:nowrap;display:inline-flex;align-items:center;gap:6px}
.btn:hover{border-color:#44506a}
.btn.pri{background:var(--blue);border-color:var(--blue);color:#fff}
.btn.pri:hover{background:var(--blue2)}
.btn.sm{font-size:11.5px;padding:4px 10px;border-radius:7px}
.btn.ok{border-color:var(--green);color:var(--green)}
.btn.on{border-color:var(--blue);color:#9cc0ff}
.btn:disabled{opacity:.6;cursor:default}
.content{padding:20px 24px 48px}

/* cards & grid */
.grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:14px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:16px;min-width:0}
.card h3{margin:0;font-size:13.5px;font-weight:600}
.card .cs{font-size:12px;color:var(--muted);margin:2px 0 12px}
.s12{grid-column:span 12}.s8{grid-column:span 8}.s7{grid-column:span 7}.s6{grid-column:span 6}.s5{grid-column:span 5}.s4{grid-column:span 4}
.kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:14px;margin-bottom:14px}
.kpi{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px 16px}
.kpi .k{font-size:12px;color:var(--muted)}
.kpi .v{font-size:28px;font-weight:700;letter-spacing:-.02em;margin-top:4px;line-height:1.1}
.kpi .n{font-size:11.5px;color:var(--dim);margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kpi.hot .v{color:var(--amber)}
.kpi.good .v{color:var(--green)}
.empty{color:var(--dim);font-size:12.5px;padding:14px 0}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:11.5px;color:var(--muted);margin:-4px 0 10px}
.legend i{display:inline-block;width:9px;height:9px;border-radius:2px;margin-right:6px;vertical-align:-1px}
svg text{font-family:var(--mono);font-size:10px;fill:var(--muted)}

.hbars{display:flex;flex-direction:column;gap:7px}
.hb{display:grid;grid-template-columns:128px 1fr 48px;align-items:center;gap:10px;font-size:12.5px}
.hb .k{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hb .k::first-letter{text-transform:uppercase}
.hb .t{height:14px;background:var(--panel2);border-radius:4px;overflow:hidden;display:flex}
.hb .t span{height:100%}
.hb .c{font-family:var(--mono);font-size:11.5px;color:var(--muted);text-align:right}
.funnel{display:flex;flex-direction:column;gap:9px}
.fs{display:grid;grid-template-columns:84px 1fr 78px;align-items:center;gap:10px;font-size:12.5px}
.fs .t{height:24px;background:var(--panel2);border-radius:6px;overflow:hidden}
.fs .t span{display:block;height:100%;background:linear-gradient(90deg,#2563eb,#3b82f6);border-radius:6px;min-width:3px}
.fs .c{font-family:var(--mono);font-size:12px;text-align:right}
.fs .c em{font-style:normal;color:var(--muted);font-size:10.5px;display:block}
.queue{display:flex;flex-direction:column;gap:2px}
.qrow{display:flex;justify-content:space-between;align-items:center;padding:9px 10px;border-radius:8px;cursor:pointer}
.qrow:hover{background:var(--panel2)}
.qrow b{font-size:18px;font-weight:700}
.qrow span{color:#c3c9d4}

/* batches */
.split{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:14px;align-items:start}
.form{display:flex;flex-direction:column;gap:12px}
.form .row2{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.fl{display:flex;flex-direction:column;gap:5px;font-size:12px;color:var(--muted);font-weight:500}
.fl select,.fl input,.fl textarea{font-size:13px;background:var(--bg);color:var(--text);border:1px solid var(--line2);border-radius:8px;padding:8px 10px;outline:none;color-scheme:dark;width:100%}
.fl select:focus,.fl input:focus,.fl textarea:focus{border-color:var(--blue)}
.hint{font-size:12px;color:var(--muted)}
.hint b{color:var(--text);font-weight:600}
.est{background:var(--panel2);border:1px solid var(--line);border-radius:8px;padding:10px 12px;font-size:12px;color:var(--muted)}
.est b{color:var(--text)}
.modepick{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.mp{border:1px solid var(--line2);border-radius:9px;padding:10px 12px;cursor:pointer;background:var(--bg)}
.mp b{display:block;font-size:13px}
.mp span{font-size:11.5px;color:var(--muted)}
.mp.on{border-color:var(--blue);background:rgba(59,130,246,.08)}
.mp.live.on{border-color:#b9473f;background:rgba(239,68,68,.09)}
.mp.off{opacity:.45;cursor:not-allowed}
.seg{display:inline-flex;gap:2px;background:var(--bg);border:1px solid var(--line2);border-radius:8px;padding:3px}
.seg a{padding:5px 10px;border-radius:6px;font-size:12px;color:var(--muted);cursor:pointer}
.seg a.on{background:var(--blue);color:#fff}
.blist{display:flex;flex-direction:column;gap:10px}
.batch{border:1px solid var(--line);background:var(--panel2);border-radius:10px;padding:12px 14px}
.bh{display:flex;justify-content:space-between;align-items:center;gap:10px}
.bh b{font-size:13px;font-weight:600}
.bsub{font-size:11.5px;color:var(--muted);margin:3px 0 8px}
.bar{height:8px;border-radius:4px;background:#1f2937;overflow:hidden;display:flex}
.bar span{height:100%}
.bfoot{font-size:11.5px;color:var(--muted);margin-top:6px}
.tag{font-size:10.5px;font-weight:600;padding:3px 8px;border-radius:6px;white-space:nowrap}
.t-done{background:rgba(34,197,94,.14);color:var(--green)}
.t-reply{background:rgba(59,130,246,.16);color:#8fb8ff}
.t-held{background:rgba(245,165,36,.16);color:var(--amber)}
.t-queued{background:rgba(138,148,166,.15);color:var(--muted)}

/* to-do cards */
.cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.todo{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:14px;display:flex;flex-direction:column;gap:8px;min-width:0}
.todo.urgent{border-left:3px solid var(--amber)}
.todo.reply{border-left:3px solid var(--blue)}
.todo .tt{display:flex;justify-content:space-between;gap:10px;align-items:baseline}
.who{font-weight:600;font-size:13.5px;min-width:0;overflow-wrap:anywhere}
.what{font-size:12px;color:var(--muted)}
.msg{font-size:12.5px;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:9px 11px;white-space:pre-wrap;overflow-wrap:anywhere;color:#d3d8e1}
.msg.rep{border-color:rgba(59,130,246,.35);background:rgba(59,130,246,.06)}
.rowb{display:flex;gap:6px;align-items:center;flex-wrap:wrap}
.due{font-family:var(--mono);font-size:11px;color:var(--muted);white-space:nowrap}
.due.over{color:var(--red)}.due.now{color:var(--amber)}
.num{font-family:var(--mono);font-size:11px;color:var(--amber);margin-right:6px}
.ch{display:inline-flex;align-items:center;gap:6px}
.ch i{width:7px;height:7px;border-radius:50%;display:inline-block}
.sech{display:flex;align-items:baseline;justify-content:space-between;gap:16px;margin:22px 0 10px}
.sech:first-child{margin-top:0}
.sech h2{font-size:15px;margin:0;font-weight:600;white-space:nowrap}
.sech span{font-size:12px;color:var(--muted);text-align:right}
details.more{margin-top:12px}
details.more summary{cursor:pointer;font-size:12.5px;color:var(--muted);list-style:none;padding:6px 0}
details.more summary::before{content:'▸ '}
details.more[open] summary::before{content:'▾ '}
details.more .cards{margin-top:10px}

/* tables */
.controls{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px}
.controls input,.controls select{font-size:13px;background:var(--panel);color:var(--text);border:1px solid var(--line2);border-radius:8px;padding:8px 10px;outline:none;color-scheme:dark}
.controls input{flex:1 1 240px;min-width:0}
.controls input:focus,.controls select:focus{border-color:var(--blue)}
.tbl{border:1px solid var(--line);border-radius:12px;overflow:auto;max-height:calc(100vh - 210px);background:var(--panel)}
table{border-collapse:collapse;width:100%;font-size:12.5px}
th{position:sticky;top:0;background:var(--panel2);text-align:left;font-weight:500;font-size:11.5px;color:var(--muted);padding:9px 12px;border-bottom:1px solid var(--line);cursor:pointer;white-space:nowrap;z-index:1}
th.sorted{color:var(--text)}
td{padding:9px 12px;border-bottom:1px solid var(--line);vertical-align:top}
tr:hover td{background:rgba(255,255,255,.015)}
td.nm{min-width:230px;max-width:380px}
td.nm b{font-weight:600}
.pa{font-size:11.5px;color:var(--muted);margin-top:3px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.mono{font-family:var(--mono);font-size:11.5px;white-space:nowrap}
.pill{font-size:10.5px;font-weight:600;padding:3px 8px;border-radius:6px;white-space:nowrap;display:inline-block}
.st-new{background:rgba(138,148,166,.13);color:var(--muted)}
.st-drafted{background:rgba(167,139,250,.14);color:var(--violet)}
.st-contacted{background:rgba(59,130,246,.14);color:#8fb8ff}
.st-replied{background:rgba(34,197,94,.14);color:var(--green)}
.st-call{background:rgba(45,212,191,.14);color:var(--teal)}
.st-client{background:rgba(34,197,94,.25);color:#6ee7a0}
.st-closed{background:rgba(90,100,118,.18);color:var(--dim)}
.count{font-size:12px;color:var(--muted);margin:8px 2px 0}
.tdact{margin-top:6px}

/* writing */
.steps{display:flex;flex-direction:column}
.step{display:grid;grid-template-columns:62px 1fr;gap:12px;padding:10px 0;border-bottom:1px solid var(--line)}
.step:last-child{border:0}
.step .d{font-family:var(--mono);font-size:11.5px;color:var(--blue)}
.step b{display:block;font-size:13px;margin-bottom:2px}
.step span{font-size:12px;color:var(--muted)}
.rules{margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:7px;font-size:12.5px}
.rules li{display:flex;gap:8px}
.rules li::before{content:'✓';color:var(--green);font-weight:700}
.angles{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.angle{border:1px solid var(--line);border-radius:10px;padding:12px;background:var(--panel2)}
.angle b{font-size:12.5px}
.angle p{margin:4px 0 0;font-size:12px;color:var(--muted)}
.sig{background:#fff;color:#222;border-radius:8px;padding:14px 16px;font-size:13px;line-height:1.5;font-family:Arial,sans-serif}
.sig a{color:#1a5cd6;text-decoration:underline}
.sig .opt{color:#666;margin-bottom:10px}

/* modal */
.mbg{position:fixed;inset:0;background:rgba(0,0,0,.6);display:none;align-items:flex-start;justify-content:center;padding:10vh 16px 16px;z-index:50}
.mbg.open{display:flex}
.modal{background:var(--panel);border:1px solid var(--line2);border-radius:14px;padding:18px;width:min(440px,100%);display:flex;flex-direction:column;gap:12px}
.modal h3{margin:0;font-size:15px;font-weight:600}
.modal .who2{font-size:12px;color:var(--muted);margin-top:-6px}
.modal .err{color:var(--red);font-size:12px}
.modal .rowb{justify-content:flex-end}

/* privacy blur for screenshots */
body.blur .pii{filter:blur(5px);user-select:none}
.toast{position:fixed;bottom:20px;left:50%;transform:translateX(-50%);background:var(--panel2);border:1px solid var(--line2);border-radius:10px;padding:10px 16px;font-size:12.5px;z-index:60;display:none}

@media (max-width:1180px){.kpis{grid-template-columns:repeat(3,minmax(0,1fr))}.s8,.s7,.s6,.s5,.s4{grid-column:span 12}.split{grid-template-columns:1fr}}
@media (max-width:820px){
  .app{grid-template-columns:1fr}
  .side{position:static;height:auto}
  .sidefoot{display:none}
  .cards,.angles{grid-template-columns:1fr}
  .kpis{grid-template-columns:repeat(2,minmax(0,1fr))}
  .content{padding:16px}
  .top{position:static;flex-direction:column;align-items:flex-start}
  .sech{flex-direction:column;gap:2px}.sech span{text-align:left}
}
</style>
</head>
<body>
<div class="app">
  <aside class="side">
    <div class="acct"><div class="logo" id="logo">O</div><div><b>Outreach OS</b><small id="acct"></small></div></div>
    <div id="nav"></div>
    <div class="sidefoot" id="sidefoot"></div>
  </aside>
  <main class="main">
    <div class="top">
      <div><h1 id="title"></h1><div class="sub" id="subtitle"></div></div>
      <div class="tbtns">
        <button class="btn" id="blurBtn" title="Blur names, emails and messages for screenshots">◐ Blur names</button>
        <a class="btn" href="https://mail.google.com/mail/" target="_blank" rel="noopener">Open Gmail ↗</a>
        <button class="btn pri" id="reloadBtn">↻ Refresh</button>
      </div>
    </div>
    <div class="content" id="view"></div>
  </main>
</div>

<div class="mbg" id="mbg"><form class="modal" id="mform">
  <h3 id="mtitle"></h3><div class="who2 pii" id="mwho"></div>
  <label class="fl" id="fOutcome">Outcome<select id="mOutcome"><option value="interested">Picked up - interested</option><option value="not interested">Picked up - not interested</option><option value="call back">Call back later</option><option value="no answer">No answer</option><option value="wrong number">Wrong number</option></select></label>
  <label class="fl" id="fStatus">Status<select id="mStatus"></select></label>
  <label class="fl" id="fDate">Follow-up / call-back date<input type="date" id="mDate"></label>
  <label class="fl" id="fNote">Note<textarea id="mNote" rows="3" placeholder="What happened, what they said, next step"></textarea></label>
  <div class="err" id="merr"></div>
  <div class="rowb"><button type="button" class="btn" id="mcancel">Cancel</button><button type="submit" class="btn pri" id="msave">Save</button></div>
</form></div>
<div class="toast" id="toast"></div>

<script>
{
const DATA = /*__DATA__*/null;
const CFG = DATA.cfg || {};
const $ = s => document.querySelector(s);
const el = (tag, attrs = {}, ...kids) => {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === 'class') n.className = v; else if (k === 'style') n.style.cssText = v;
    else if (k.startsWith('on')) n.addEventListener(k.slice(2), v); else n.setAttribute(k, v);
  }
  for (const k of kids.flat()) if (k != null && k !== false) n.append(k.nodeType ? k : String(k));
  return n;
};
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const pad = n => String(n).padStart(2, '0');
const d0 = new Date();
const TODAY = DATA.today || `${d0.getFullYear()}-${pad(d0.getMonth() + 1)}-${pad(d0.getDate())}`;
const addDays = (iso, n) => { const d = new Date(iso + 'T00:00:00'); d.setDate(d.getDate() + n); return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`; };
const fmtDay = iso => new Date(iso + 'T00:00:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });
const fmtDow = iso => new Date(iso + 'T00:00:00').toLocaleDateString('en-GB', { weekday: 'short', day: 'numeric', month: 'short' });
const isDate = s => /^\d{4}-\d{2}-\d{2}$/.test(s || '');
const norm = s => (s || '').toLowerCase().trim();
const firstDate = s => ((s || '').match(/\d{4}-\d{2}-\d{2}/) || [''])[0];
const safeUrl = u => /^https?:\/\//i.test(u || '') ? u : '';
const toast = t => { const n = $('#toast'); n.textContent = t; n.style.display = 'block'; clearTimeout(toast.t); toast.t = setTimeout(() => n.style.display = 'none', 2200); };
const SEND = CFG.mode === 'send';
const GAPS = CFG.gaps && CFG.gaps.length ? CFG.gaps : [4, 10];
const MAXFU = CFG.follow_ups || 2;
const SIG = CFG.signature || {};

/* ================= stages ================= */
const STAGES = ['new', 'drafted', 'contacted', 'replied', 'call', 'client', 'closed'];
const STAGE_LABEL = { new: 'Not contacted', drafted: 'Email drafted', contacted: 'Contacted', replied: 'Replied', call: 'Call / meeting', client: 'Client', closed: 'Closed' };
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
  if (/draft/.test(s) && !/follow-up/.test(s)) return 'drafted';
  return 'contacted';
}
const CH = { DM: '#e879f9', email: '#3b82f6', 'phone / walk-in': '#f5a524' };
const chKey = c => { const s = norm(c); if (/insta|dm|linkedin|twitter/.test(s)) return 'DM'; if (s.includes('mail')) return 'email'; if (s.includes('phone') || s.includes('walk')) return 'phone / walk-in'; return c || 'other'; };
const chColor = c => CH[chKey(c)] || '#5a6476';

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
  if (RANK[stage] >= 2 && !contactDate) contactDate = firstDate(l.status);
  let replyDate = '';
  if (RANK[stage] >= 3 || (e && e.reply)) replyDate = firstDate(l.status) || firstDate(e && e.reply) || contactDate;
  return { ...l, stage, channel, contactDate, replyDate, email: e };
});
const leadNames = new Set(DATA.leads.map(l => norm(l.name)));
for (const e of DATA.emails) if (!leadNames.has(norm(e.name))) {
  const stage = emailStage(e);
  leads.push({ added_on: e.date_drafted, name: e.name, type: e.type, category: e.type, contact: e.to_email, link: '', offer: e.offer, channel: 'email', status: e.status, last_contact: e.sent_on, follow_up_due: e.follow_up_due, fit_1to5: '', pitch_angle: e.subject, notes: e.notes, stage, contactDate: isDate(e.sent_on) ? e.sent_on : '', replyDate: RANK[stage] >= 3 ? e.sent_on : '', email: e });
}
const reached = (l, st) => RANK[l.stage] >= RANK[st] && !(st !== 'contacted' && l.stage === 'closed');
const contacted = leads.filter(l => RANK[l.stage] >= 2);
const repliedAll = leads.filter(l => RANK[l.stage] >= 3 || (l.email && l.email.reply));
const emailsSent = DATA.emails.filter(e => isDate(e.sent_on));
const draftsWaiting = DATA.emails.filter(e => norm(e.status) === 'draft');
const fuCount = e => +e.follow_ups || 0;
const followDue = leads.filter(l => isDate(l.follow_up_due) && l.follow_up_due <= TODAY && RANK[l.stage] >= 2 && !['closed', 'client', 'replied', 'call'].includes(l.stage));
const dmOpen = DATA.dms.filter(r => !['yes', 'skip', 'skipped'].includes(norm(r.done)) && isDate(r.due));
const dmDue = dmOpen.filter(r => r.due <= TODAY);
const dmNames = new Set(dmOpen.map(r => norm(r.name)));
const needsReply = leads.filter(l => ['replied', 'call'].includes(l.stage)).sort((a, b) => (b.replyDate || '').localeCompare(a.replyDate || ''));
const prio = leads.filter(l => /^\d+$/.test((l.call_priority || '').trim())).sort((a, b) => Number(a.call_priority) - Number(b.call_priority));
const prioNames = new Set(prio.map(l => norm(l.name)));
const toCall = leads.filter(l => chKey(l.channel) === 'phone / walk-in' && l.stage === 'new' && l.contact && !prioNames.has(norm(l.name)))
  .sort((a, b) => (Number(b.fit_1to5) || 0) - (Number(a.fit_1to5) || 0) || (a.added_on || '').localeCompare(b.added_on || ''));
const called = leads.filter(l => /^(called|phoned)/.test(norm(l.status)));
const CALLS_PER_DAY = CFG.calls_per_day || 15;
const fuToday = followDue.filter(l => !dmNames.has(norm(l.name)) && !prioNames.has(norm(l.name)));
const dueTodayN = dmDue.length + fuToday.length;
const threadOf = e => { const t = (e && e.thread_id) || ''; return /^[0-9a-f]{12,}$/i.test(t) ? t : ''; };
const gmailLink = id => `https://mail.google.com/mail/#all/${encodeURIComponent(id)}`;

/* ================= batches: every run that wrote first emails or follow-ups ================= */
const batches = [];
{
  const firsts = {};
  for (const e of DATA.emails) { const d = isDate(e.sent_on) ? e.sent_on : e.date_drafted; if (!isDate(d)) continue; (firsts[d] ||= []).push(e); }
  for (const [d, rows] of Object.entries(firsts)) {
    const sent = rows.filter(e => isDate(e.sent_on)).length, held = rows.length - sent;
    const bounced = rows.filter(e => /bounced/.test(norm(e.status))).length;
    const rep = rows.filter(e => e.reply || norm(e.status) === 'replied').length;
    const segs = {}; for (const e of rows) { const t = e.type || 'other'; segs[t] = (segs[t] || 0) + 1; }
    batches.push({ date: d, kind: 'first', label: 'first emails', total: rows.length, sent, held, bounced, rep, segs });
  }
  const fus = {};
  for (const e of DATA.emails) for (const m of (e.notes || '').matchAll(/(\d{4}-\d{2}-\d{2}): follow-up (\d) (sent|drafted)/g)) { const k = m[1] + '|' + m[2] + '|' + m[3]; (fus[k] ||= []).push(e); }
  for (const [k, rows] of Object.entries(fus)) {
    const [d, n, how] = k.split('|');
    const rep = rows.filter(e => e.reply).length;
    const segs = {}; for (const e of rows) { const t = e.type || 'other'; segs[t] = (segs[t] || 0) + 1; }
    const sent = how === 'sent' ? rows.length : 0;
    batches.push({ date: d, kind: 'fu' + n, label: n === '1' ? 'follow-ups (1st)' : 'close-the-loop (2nd)', total: rows.length, sent, held: rows.length - sent, bounced: 0, rep, segs });
  }
  batches.sort((a, b) => a.date.localeCompare(b.date) || a.kind.localeCompare(b.kind));
  batches.forEach((b, i) => b.no = i + 1);
}
const queued = [];
{
  const q = {};
  for (const e of DATA.emails) {
    if (!isDate(e.follow_up_due) || e.reply || norm(e.status) !== 'sent') continue;
    const n = fuCount(e); if (n >= MAXFU) continue;
    const d = e.follow_up_due < TODAY ? TODAY : e.follow_up_due;
    (q[d + '|' + (n + 1)] ||= []).push(e);
  }
  for (const [k, rows] of Object.entries(q)) { const [d, n] = k.split('|'); queued.push({ date: d, n, rows }); }
  queued.sort((a, b) => a.date.localeCompare(b.date) || a.n.localeCompare(b.n));
}
const queuedN = queued.reduce((s, x) => s + x.rows.length, 0);

/* ================= editing (works when opened through the tracker) ================= */
const LIVE = location.protocol.startsWith('http');
async function post(req) {
  const r = await fetch('/api/update', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(req) });
  const j = await r.json().catch(() => ({ error: 'Server error' }));
  if (!r.ok || !j.ok) throw new Error(j.error || 'Save failed');
}
const keepScroll = () => { try { sessionStorage.setItem('y', String(scrollY)); } catch {} };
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
const leadBtns = l => LIVE ? [el('button', { class: 'btn sm', onclick: () => openModal('lead', { kind: 'lead', name: l.name }, 'Update lead') }, 'Update'), el('button', { class: 'btn sm', onclick: () => openModal('note', { kind: 'lead', name: l.name }, 'Add note') }, 'Note')] : [];

async function copy(text, btn, label = 'Copy message') {
  try { await navigator.clipboard.writeText(text); }
  catch { const t = el('textarea', { style: 'position:fixed;opacity:0' }); t.value = text; document.body.append(t); t.select(); document.execCommand('copy'); t.remove(); }
  btn.textContent = 'Copied ✓'; btn.classList.add('ok'); setTimeout(() => { btn.textContent = label; btn.classList.remove('ok'); }, 1600);
}
const dueTag = d => el('span', { class: 'due ' + (d < TODAY ? 'over' : d === TODAY ? 'now' : '') }, d < TODAY ? `overdue · ${fmtDay(d)}` : d === TODAY ? 'due today' : fmtDay(d));
const pill = st => el('span', { class: 'pill st-' + st }, STAGE_LABEL[st]);
const chCell = c => el('span', { class: 'ch' }, el('i', { style: 'background:' + chColor(c) }), c);

/* ---------- to-do cards ---------- */
const dmCard = r => {
  const url = safeUrl(r.profile);
  return el('div', { class: 'todo' + (r.due < TODAY ? ' urgent' : '') },
    el('div', { class: 'tt' }, el('div', { class: 'who pii' }, r.name), dueTag(r.due)),
    el('div', { class: 'what' }, el('span', { class: 'ch' }, el('i', { style: 'background:' + CH.DM }), r.platform || 'DM'), ' · ', r.what_to_do),
    r.message_to_send ? el('div', { class: 'msg pii' }, r.message_to_send) : null,
    el('div', { class: 'rowb' }, r.message_to_send ? el('button', { class: 'btn sm', onclick: e => copy(r.message_to_send, e.currentTarget) }, 'Copy message') : null,
      url ? el('a', { class: 'btn sm', href: url, target: '_blank', rel: 'noopener' }, 'Open profile ↗') : el('span', { class: 'due pii' }, r.profile),
      LIVE ? el('button', { class: 'btn sm pri', onclick: e => quick({ kind: 'dm', idx: DATA.dms.indexOf(r), name: r.name, action: 'sent' }, e.currentTarget) }, '✓ Mark sent') : null,
      LIVE ? el('button', { class: 'btn sm', onclick: () => openModal('note', { kind: 'dm', idx: DATA.dms.indexOf(r), name: r.name }, 'Add note') }, 'Note') : null,
      LIVE ? el('button', { class: 'btn sm', onclick: e => { if (confirm('Skip this DM? It leaves the to-do list.')) quick({ kind: 'dm', idx: DATA.dms.indexOf(r), name: r.name, action: 'skip' }, e.currentTarget); } }, 'Skip') : null));
};
const fuCard = l => {
  const e = l.email, th = threadOf(e);
  const where = e ? `Email · ${e.to_email}` : `${l.channel}${l.contact ? ' · ' + l.contact : ''}`;
  const auto = e && isDate(e.sent_on) && fuCount(e) < MAXFU;
  const how = auto ? `Follow-up ${fuCount(e) + 1} · ${SEND ? 'sent by the next run' : 'drafted by the next run'}` : 'Follow-up · by hand';
  return el('div', { class: 'todo' + (l.follow_up_due < TODAY ? ' urgent' : '') },
    el('div', { class: 'tt' }, el('div', { class: 'who pii' }, l.name), dueTag(l.follow_up_due)),
    el('div', { class: 'what' }, el('span', { class: 'ch' }, el('i', { style: 'background:' + chColor(l.channel) }), how), ' · ', el('span', { class: 'pii' }, where)),
    el('div', { class: 'msg pii' }, `Status: ${l.status}${e && e.subject ? '\n“' + e.subject + '”' : ''}${l.notes ? '\n' + l.notes : ''}`),
    el('div', { class: 'rowb' }, th ? el('a', { class: 'btn sm', href: gmailLink(th), target: '_blank', rel: 'noopener' }, 'Gmail thread ↗') : null, safeUrl(l.link) ? el('a', { class: 'btn sm', href: l.link, target: '_blank', rel: 'noopener' }, 'Open link ↗') : null, ...leadBtns(l)));
};
const draftCard = e => el('div', { class: 'todo urgent' },
  el('div', { class: 'tt' }, el('div', { class: 'who pii' }, e.name), el('span', { class: 'due now' }, 'draft · ' + (isDate(e.date_drafted) ? fmtDay(e.date_drafted) : ''))),
  el('div', { class: 'what' }, el('span', { class: 'ch' }, el('i', { style: 'background:' + CH.email }), 'Waiting in your Gmail drafts'), ' · ', el('span', { class: 'pii' }, e.to_email)),
  el('div', { class: 'msg pii' }, `“${e.subject}”\nRead it, edit if you like, and press Send in Gmail. The next run notices it went out.`));
const telOf = s => (s || '').replace(/[^\d+]/g, '');
const prioCard = l => {
  const ph = (l.call_phone || l.contact || '').trim(), tel = telOf(ph);
  return el('div', { class: 'todo urgent' },
    el('div', { class: 'tt' }, el('div', { class: 'who' }, el('span', { class: 'num' }, '#' + l.call_priority), el('span', { class: 'pii' }, l.name)), el('span', { class: 'due' }, l.category || '')),
    el('div', { class: 'what' }, el('span', { class: 'ch' }, el('i', { style: 'background:' + CH['phone / walk-in'] }), 'Call'), ' · ', el('span', { class: 'pii' }, ph || 'no number yet'), ' · ', l.status || 'new'),
    l.call_why ? el('div', { class: 'msg' }, l.call_why) : null,
    el('div', { class: 'rowb' }, tel.length >= 7 ? el('a', { class: 'btn sm', href: 'tel:' + tel }, 'Call ↗') : null, safeUrl(l.link) ? el('a', { class: 'btn sm', href: l.link, target: '_blank', rel: 'noopener' }, 'Open link ↗') : null),
    LIVE ? el('div', { class: 'rowb' },
      el('button', { class: 'btn sm pri', onclick: () => openModal('call', { kind: 'lead', name: l.name }, 'Log call') }, '✓ Called'),
      el('button', { class: 'btn sm', onclick: e => quick({ kind: 'lead', name: l.name, action: 'called', outcome: 'no answer' }, e.currentTarget) }, 'No answer'),
      el('button', { class: 'btn sm', onclick: () => openModal('note', { kind: 'lead', name: l.name }, 'Add note') }, 'Note'),
      el('button', { class: 'btn sm', onclick: e => { if (confirm('Take this off the priority list?')) quick({ kind: 'lead', name: l.name, action: 'unprioritize' }, e.currentTarget); } }, 'Remove')) : null);
};
const callCard = l => {
  const tel = telOf(l.contact);
  return el('div', { class: 'todo' },
    el('div', { class: 'tt' }, el('div', { class: 'who pii' }, l.name), el('span', { class: 'due' }, l.category || '')),
    el('div', { class: 'what' }, el('span', { class: 'ch' }, el('i', { style: 'background:' + CH['phone / walk-in'] }), 'Call'), ' · ', el('span', { class: 'pii' }, l.contact)),
    l.pitch_angle ? el('div', { class: 'msg' }, l.pitch_angle) : null,
    el('div', { class: 'rowb' }, el('a', { class: 'btn sm', href: 'tel:' + tel }, 'Call ↗'), safeUrl(l.link) ? el('a', { class: 'btn sm', href: l.link, target: '_blank', rel: 'noopener' }, 'Open link ↗') : null,
      LIVE ? el('button', { class: 'btn sm pri', onclick: () => openModal('call', { kind: 'lead', name: l.name }, 'Log call') }, '✓ Called') : null,
      LIVE ? el('button', { class: 'btn sm', onclick: e => quick({ kind: 'lead', name: l.name, action: 'called', outcome: 'no answer' }, e.currentTarget) }, 'No answer') : null,
      LIVE ? el('button', { class: 'btn sm', onclick: () => openModal('note', { kind: 'lead', name: l.name }, 'Add note') }, 'Note') : null));
};
const replyCard = l => {
  const e = l.email, th = threadOf(e);
  return el('div', { class: 'todo reply' },
    el('div', { class: 'tt' }, el('div', { class: 'who pii' }, l.name), pill(l.stage)),
    el('div', { class: 'what' }, l.category || l.type || '', l.replyDate ? ` · replied ${fmtDay(l.replyDate)}` : '', e ? ' · ' : '', e ? el('span', { class: 'pii' }, e.to_email) : null),
    e && e.reply ? el('div', { class: 'msg rep pii' }, e.reply) : null,
    el('div', { class: 'msg pii' }, `Where it stands: ${l.status || (e && e.status)}${l.notes ? '\n' + l.notes.split('; ').slice(-2).join('\n') : ''}`),
    el('div', { class: 'rowb' }, th ? el('a', { class: 'btn sm pri', href: gmailLink(th), target: '_blank', rel: 'noopener' }, 'Reply in Gmail ↗') : el('a', { class: 'btn sm pri', href: 'https://mail.google.com/mail/', target: '_blank', rel: 'noopener' }, 'Reply in Gmail ↗'), ...leadBtns(l)));
};

/* ---------- charts ---------- */
const NS = 'http://www.w3.org/2000/svg';
const sv = (tag, attrs = {}) => { const n = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, v); return n; };
function dayRange(dates, min = 14) {
  const ds = dates.filter(isDate).sort(); if (!ds.length) return [];
  let start = ds[0]; const end = ds[ds.length - 1] > TODAY ? ds[ds.length - 1] : TODAY;
  if (start > addDays(end, -(min - 1))) start = addDays(end, -(min - 1));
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
    svg.append(sv('line', { x1: L, x2: W - R, y1: y, y2: y, stroke: '#212937', 'stroke-width': 1 }));
    const tx = sv('text', { x: L - 6, y: y + 3, 'text-anchor': 'end' }); tx.textContent = t; svg.append(tx);
  }
  const every = Math.ceil(days.length / Math.max(2, Math.floor(iw / 52)));
  days.forEach((d, i) => {
    let y = T + ih; const x = L + i * bw + bw * 0.16, w = Math.max(2, bw * 0.68);
    const parts = [];
    for (const s of series) {
      const v = s.values[d] || 0; if (!v) continue;
      const h = v / yMax * ih; y -= h;
      svg.append(sv('rect', { x, y, width: w, height: Math.max(h - 1, 1), fill: s.color, rx: 2 })); parts.push(`${s.key}: ${v}`);
    }
    const hit = sv('rect', { x: L + i * bw, y: T, width: bw, height: ih, fill: 'transparent' });
    const title = sv('title'); title.textContent = `${fmtDay(d)}: ${tot(d)}${parts.length ? ' (' + parts.join(', ') + ')' : ''}`; hit.append(title); svg.append(hit);
    if (tot(d) && bw > 16) { const t = sv('text', { x: x + w / 2, y: y - 4, 'text-anchor': 'middle' }); t.textContent = tot(d); t.style.fill = '#c3c9d4'; svg.append(t); }
    if (i % every === 0) { const t = sv('text', { x: L + i * bw + bw / 2, y: H - 7, 'text-anchor': 'middle' }); t.textContent = fmtDay(d); svg.append(t); }
  });
  if (opts.line) {
    const lv = opts.line.values, lmax = Math.max(1, ...days.map(d => lv[d] || 0));
    const pts = days.map((d, i) => `${L + i * bw + bw / 2},${T + ih - (lv[d] || 0) / lmax * ih}`).join(' ');
    svg.append(sv('polyline', { points: pts, fill: 'none', stroke: '#3b82f6', 'stroke-width': 2 }));
    const t = sv('text', { x: W - R + 4, y: T + 8 }); t.textContent = lmax; t.style.fill = '#3b82f6'; svg.append(t);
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
function funnel(host, steps, base) {
  host.append(...steps.map(([k, v], i) => el('div', { class: 'fs' },
    el('div', {}, k),
    el('div', { class: 't' }, el('span', { style: `width:${base ? v / base * 100 : 0}%;${i ? '' : 'opacity:.45'}` })),
    el('div', { class: 'c' }, v, i ? el('em', {}, steps[i - 1][1] ? `${Math.round(v / steps[i - 1][1] * 100)}% of prev` : '–') : el('em', {}, 'total')))));
}
const kpiRow = items => el('div', { class: 'kpis' }, ...items.map(([k, v, n, cls]) => el('div', { class: 'kpi ' + (cls || '') }, el('div', { class: 'k' }, k), el('div', { class: 'v' }, v), el('div', { class: 'n pii' }, n))));
const card = (span, title, sub, ...body) => el('div', { class: 'card ' + span }, el('h3', {}, title), sub ? el('div', { class: 'cs' }, sub) : null, ...body);
const sech = (t, s) => el('div', { class: 'sech' }, el('h2', {}, t), s ? el('span', {}, s) : null);
const cardsOr = (list, fn, empty) => el('div', { class: 'cards' }, ...(list.length ? list.map(fn) : [el('div', { class: 'empty' }, empty)]));
const onDraw = [];

/* ---------- batch rendering ---------- */
const segText = segs => Object.entries(segs).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k, v]) => `${v} ${k}`).join(', ');
function batchEl(b) {
  const pct = x => b.total ? x / b.total * 100 : 0;
  let tag;
  if (b.held && !b.sent) tag = ['t-held', 'Drafts'];
  else if (b.rep) tag = ['t-reply', `${b.rep} repl${b.rep > 1 ? 'ies' : 'y'}`];
  else if (b.held) tag = ['t-held', `${b.held} drafts`];
  else tag = ['t-done', 'Done'];
  return el('div', { class: 'batch' },
    el('div', { class: 'bh' }, el('b', {}, `#${b.no} · ${b.total} ${b.label}`), el('span', { class: 'tag ' + tag[0] }, tag[1])),
    el('div', { class: 'bsub' }, `${fmtDow(b.date)} · ${segText(b.segs)}`),
    el('div', { class: 'bar' },
      el('span', { style: `width:${pct(Math.max(0, b.sent - b.bounced - b.rep))}%;background:var(--green)` }),
      el('span', { style: `width:${pct(b.rep)}%;background:var(--blue)` }),
      el('span', { style: `width:${pct(b.bounced)}%;background:var(--red)` }),
      el('span', { style: `width:${pct(b.held)}%;background:var(--amber)` })),
    el('div', { class: 'bfoot' }, `${b.total} written · ${b.sent} sent` + (b.rep ? ` · ${b.rep} replied` : '') + (b.bounced ? ` · ${b.bounced} bounced` : '') + (b.held ? ` · ${b.held} in drafts` : '')));
}
function queuedEl(q) {
  return el('div', { class: 'batch' },
    el('div', { class: 'bh' }, el('b', {}, `Next · ${q.rows.length} ${q.n === '1' ? 'follow-ups (1st)' : 'close-the-loop (2nd)'}`), el('span', { class: 'tag t-queued' }, q.date === TODAY ? 'Today' : 'Scheduled')),
    el('div', { class: 'bsub' }, `${SEND ? 'Sent' : 'Drafted'} by /outreach-os:run on ${fmtDow(q.date)}`),
    el('div', { class: 'bar' }, el('span', { style: 'width:0%' })),
    el('div', { class: 'bfoot' }, `0/${q.rows.length} done · stops by itself if they reply`));
}

/* ================= VIEWS ================= */
const V = {};
V.dashboard = () => {
  const rr = contacted.length ? Math.round(repliedAll.length / contacted.length * 100) : 0;
  const fuSent = DATA.emails.reduce((s, e) => s + fuCount(e), 0);
  const n = el('div', {}, kpiRow([
    ['Leads', leads.length, `${leads.filter(l => l.stage === 'new').length} not contacted yet`],
    ['Contacted', contacted.length, `${leads.length ? Math.round(contacted.length / leads.length * 100) : 0}% of leads`],
    ['Emails sent', emailsSent.length, `${fuSent} follow-ups on top`],
    ['Replies', repliedAll.length, `${rr}% of contacted`, 'good'],
    ['Needs reply', needsReply.length, 'people waiting on you', needsReply.length ? 'hot' : ''],
    ['Meetings', leads.filter(l => reached(l, 'call')).length, (n => `${n} client${n === 1 ? '' : 's'} won`)(leads.filter(l => l.stage === 'client').length)],
  ]));
  const per = el('div'), rep = el('div'), fun = el('div', { class: 'funnel' }), cat = el('div', { class: 'hbars' }), st = el('div', { class: 'hbars' });
  const chans = ['email', 'DM', 'phone / walk-in'].filter(c => leads.some(l => l.channel === c));
  const q = el('div', { class: 'queue' },
    ...[['Replies waiting on you', needsReply.length, 'reply'], ['Drafts waiting in Gmail', draftsWaiting.length, 'followups'], ['Follow-ups + DMs due', dueTodayN, 'followups'], ['Priority calls', prio.length, 'calls'], [`Follow-ups queued`, queuedN, 'batches']]
      .map(([t, v, go]) => el('a', { class: 'qrow', href: '#' + go }, el('span', {}, t), el('b', {}, v))));
  n.append(el('div', { class: 'grid' },
    card('s8', 'Contacts per day', 'Everyone reached, by channel', el('div', { class: 'legend' }, ...chans.map(c => el('span', {}, el('i', { style: 'background:' + chColor(c) }), c))), per),
    card('s4', 'Today', 'What needs you now', q),
    card('s5', 'Funnel', 'Leads that reached each step', fun),
    card('s7', 'Replies over time', 'Replies per day, with the running total', rep),
    card('s6', 'By category', 'Contacted out of total', cat),
    card('s6', 'Where leads are', 'Current stage of every lead', st)));
  funnel(fun, [['Leads', leads.length], ['Contacted', contacted.length], ['Replied', repliedAll.length], ['Meeting', leads.filter(l => reached(l, 'call')).length], ['Client', leads.filter(l => reached(l, 'client')).length]], leads.length);
  const split = key => { const m = {}; for (const l of leads) { const k = l[key] || '—'; (m[k] ||= { key: k, c: 0, n: 0 }); RANK[l.stage] >= 2 ? m[k].c++ : m[k].n++; } return Object.values(m).map(r => ({ key: r.key, total: r.c + r.n, label: `${r.c}/${r.c + r.n}`, parts: [{ v: r.c, color: '#3b82f6', label: 'contacted' }, { v: r.n, color: '#273042', label: 'not contacted' }] })).sort((a, b) => b.total - a.total); };
  hbars(cat, split('category').slice(0, 10));
  const SC = { new: '#273042', drafted: '#a78bfa', contacted: '#3b82f6', replied: '#22c55e', call: '#2dd4bf', client: '#6ee7a0', closed: '#3a4354' };
  hbars(st, STAGES.map(s => ({ key: STAGE_LABEL[s], total: leads.filter(l => l.stage === s).length, parts: [{ v: leads.filter(l => l.stage === s).length, color: SC[s], label: STAGE_LABEL[s] }] })).filter(r => r.total));
  onDraw.push(() => {
    const withDate = contacted.filter(l => isDate(l.contactDate));
    const days = dayRange(withDate.map(l => l.contactDate)).slice(-35);
    barChart(per, days, chans.map(c => ({ key: c, color: chColor(c), values: withDate.filter(l => l.channel === c).reduce((m, l) => (m[l.contactDate] = (m[l.contactDate] || 0) + 1, m), {}) })), { empty: 'No one contacted yet.' });
    const r = repliedAll.filter(l => isDate(l.replyDate));
    const rd = dayRange([...r.map(l => l.replyDate), ...days]).slice(-35);
    const pd = r.reduce((m, l) => (m[l.replyDate] = (m[l.replyDate] || 0) + 1, m), {});
    let run = rd.length ? r.filter(l => l.replyDate < rd[0]).length : 0; const cum = {}; for (const d of rd) { run += pd[d] || 0; cum[d] = run; }
    barChart(rep, rd, [{ key: 'replies', color: '#22c55e', values: pd }], { h: 170, line: { values: cum }, empty: 'No replies yet.' });
  });
  return n;
};
V.reply = () => el('div', {},
  sech('People who answered', `${needsReply.length} · newest first · you reply yourself (Outreach OS never auto-replies)`),
  cardsOr(needsReply, replyCard, 'Nobody waiting on a reply.'));
V.followups = () => {
  const today = [...draftsWaiting.map(draftCard), ...dmDue.sort((a, b) => a.due.localeCompare(b.due)).map(dmCard), ...fuToday.sort((a, b) => a.follow_up_due.localeCompare(b.follow_up_due)).map(fuCard)];
  const end = addDays(TODAY, 7);
  const soonDm = dmOpen.filter(r => r.due > TODAY && r.due <= end).sort((a, b) => a.due.localeCompare(b.due));
  const soonFu = leads.filter(l => isDate(l.follow_up_due) && l.follow_up_due > TODAY && l.follow_up_due <= end && RANK[l.stage] >= 2 && !['closed', 'client', 'replied', 'call'].includes(l.stage) && !dmNames.has(norm(l.name)));
  const det = el('details', { class: 'more' }, el('summary', {}, `Coming up in the next 7 days (${soonDm.length + soonFu.length})`), el('div', { class: 'cards' }, ...soonDm.map(dmCard), ...soonFu.map(fuCard)));
  if (!today.length) det.open = true;
  return el('div', {}, sech('Due today or overdue', `Email follow-ups are ${SEND ? 'sent' : 'drafted'} by the next run. DMs are yours: copy, send, then Mark sent.`),
    el('div', { class: 'cards' }, ...(today.length ? today : [el('div', { class: 'empty' }, 'Nothing due today.')])), det);
};
V.calls = () => {
  const rest = toCall.slice(CALLS_PER_DAY);
  return el('div', {},
    sech('Priority calls', prio.length ? `${prio.length} in order · logging an outcome takes a call off (No answer keeps it)` : 'None set'),
    cardsOr(prio, prioCard, 'Nothing prioritised. Ask Claude to add some, or set call_priority in leads.csv.'),
    sech("Today's calls", `${toCall.length} not called yet · ${called.length} called so far · best fit first`),
    cardsOr(toCall.slice(0, CALLS_PER_DAY), callCard, 'No businesses left to call.'),
    rest.length ? el('details', { class: 'more' }, el('summary', {}, `Everyone else to call (${rest.length})`), el('div', { class: 'cards' }, ...rest.map(callCard))) : null);
};

function table(tbl, cols, rows, state) {
  const thead = tbl.tHead, tbody = tbl.tBodies[0];
  thead.innerHTML = ''; tbody.innerHTML = '';
  thead.append(el('tr', {}, ...cols.map(c => el('th', { class: state.sort === c.k ? 'sorted' : '', onclick: () => { state.dir = state.sort === c.k ? -state.dir : 1; state.sort = c.k; state.render(); } }, c.h + (state.sort === c.k ? (state.dir > 0 ? ' ↑' : ' ↓') : '')))));
  const col = cols.find(c => c.k === state.sort);
  if (col) rows = [...rows].sort((a, b) => { const x = col.v ? col.v(a) : a[col.k], y = col.v ? col.v(b) : b[col.k]; return (typeof x === 'number' && typeof y === 'number' ? x - y : String(x || '').localeCompare(String(y || ''), undefined, { numeric: true })) * state.dir; });
  tbody.append(...rows.map(r => el('tr', {}, ...cols.map(c => c.td(r)))));
  return rows.length;
}
const tblEl = () => el('div', { class: 'tbl' }, el('table', {}, el('thead'), el('tbody')));
const opts = (label, vals, fmt = v => v) => [el('option', { value: '' }, label), ...vals.map(v => el('option', { value: v }, fmt(v)))];
V.contacts = () => {
  const q = el('input', { type: 'search', placeholder: 'Search name, category, notes, email…' });
  const fT = el('select', {}, ...opts('All types', [...new Set(leads.map(l => l.type).filter(Boolean))].sort()));
  const fC = el('select', {}, ...opts('All channels', [...new Set(leads.map(l => l.channel))]));
  const fS = el('select', {}, ...opts('All stages', STAGES.filter(s => leads.some(l => l.stage === s)), s => STAGE_LABEL[s]));
  const fK = el('select', {}, ...opts('All categories', [...new Set(leads.map(l => l.category).filter(Boolean))].sort((a, b) => a.localeCompare(b))));
  const t = tblEl(), cnt = el('div', { class: 'count' });
  const cols = [
    { h: 'Name', k: 'name', td: l => el('td', { class: 'nm' }, el('b', { class: 'pii' }, safeUrl(l.link) ? el('a', { href: l.link, target: '_blank', rel: 'noopener' }, l.name) : l.name), l.pitch_angle ? el('div', { class: 'pa' }, l.pitch_angle) : null, l.notes ? el('div', { class: 'pa pii' }, '· ' + l.notes) : null, LIVE ? el('div', { class: 'rowb tdact' }, ...leadBtns(l)) : null) },
    { h: 'Category', k: 'category', td: l => el('td', {}, l.category) },
    { h: 'Channel', k: 'channel', td: l => el('td', {}, chCell(l.channel)) },
    { h: 'Stage', k: 'stage', v: l => RANK[l.stage] * 10 + STAGES.indexOf(l.stage), td: l => el('td', { title: l.status }, pill(l.stage)) },
    { h: 'Last contact', k: 'contactDate', td: l => el('td', { class: 'mono' }, l.contactDate ? fmtDay(l.contactDate) : '–') },
    { h: 'Follow-up', k: 'follow_up_due', td: l => el('td', { class: 'mono' }, isDate(l.follow_up_due) && !['closed', 'client'].includes(l.stage) ? dueTag(l.follow_up_due) : '–') },
    { h: 'Fit', k: 'fit_1to5', v: l => +l.fit_1to5 || 0, td: l => el('td', { class: 'mono' }, l.fit_1to5 || '–') },
    { h: 'Contact', k: 'contact', td: l => el('td', { class: 'pii', style: 'min-width:170px;font-size:11.5px;color:var(--muted);overflow-wrap:anywhere' }, l.contact) },
  ];
  const st = { sort: 'stage', dir: -1, render };
  function render() {
    const s = norm(q.value);
    const rows = leads.filter(l => (!fT.value || l.type === fT.value) && (!fC.value || l.channel === fC.value) && (!fS.value || l.stage === fS.value) && (!fK.value || l.category === fK.value) && (!s || [l.name, l.category, l.type, l.contact, l.pitch_angle, l.notes, l.status, l.offer].join(' ').toLowerCase().includes(s)));
    cnt.textContent = `${table(t.firstChild, cols, rows, st)} of ${leads.length} contacts`;
  }
  [q, fT, fC, fS, fK].forEach(x => x.addEventListener('input', render));
  render();
  return el('div', {}, el('div', { class: 'controls' }, q, fT, fC, fS, fK), t, cnt);
};
V.emails = () => {
  const t = tblEl(), q = el('input', { type: 'search', placeholder: 'Search emails…' }), cnt = el('div', { class: 'count' });
  const cols = [
    { h: 'Sent', k: 'sent_on', td: e => el('td', { class: 'mono' }, isDate(e.sent_on) ? fmtDay(e.sent_on) : 'draft') },
    { h: 'To', k: 'name', td: e => el('td', { class: 'nm' }, el('b', { class: 'pii' }, e.name), el('div', { class: 'pa pii' }, e.to_email)) },
    { h: 'Subject', k: 'subject', td: e => el('td', { style: 'min-width:200px' }, e.subject) },
    { h: 'Follow-ups', k: 'fu', v: e => fuCount(e), td: e => el('td', { class: 'mono' }, `${fuCount(e)}/${MAXFU}`) },
    { h: 'Status', k: 'status', v: e => RANK[emailStage(e)], td: e => el('td', { title: e.status }, pill(emailStage(e)), el('div', { class: 'pa' }, e.status)) },
    { h: 'Next', k: 'follow_up_due', td: e => el('td', { class: 'mono' }, isDate(e.follow_up_due) && !e.reply ? dueTag(e.follow_up_due) : '–') },
    { h: 'Reply', k: 'reply', td: e => el('td', { class: 'pii', style: 'min-width:200px;font-size:12px;color:' + (e.reply ? 'var(--green)' : 'var(--dim)') }, e.reply || '–') },
    { h: '', k: 'x', td: e => { const th = threadOf(e); return el('td', {}, th ? el('a', { class: 'btn sm', href: gmailLink(th), target: '_blank', rel: 'noopener' }, 'Thread ↗') : null); } },
  ];
  const st = { sort: 'sent_on', dir: -1, render };
  function render() { const s = norm(q.value); const rows = DATA.emails.filter(e => !s || [e.name, e.to_email, e.subject, e.status, e.reply, e.notes].join(' ').toLowerCase().includes(s)); cnt.textContent = `${table(t.firstChild, cols, rows, st)} of ${DATA.emails.length} emails`; }
  q.addEventListener('input', render); render();
  return el('div', {}, el('div', { class: 'controls' }, q), t, cnt);
};
V.batches = () => {
  const emailed = new Set(DATA.emails.map(e => norm(e.to_email)));
  const emailOf = l => ((l.contact || '').match(/[\w.+-]+@[\w.-]+\.\w+/) || [''])[0];
  const pool = leads.filter(l => l.stage === 'new' && emailOf(l) && !emailed.has(norm(emailOf(l))));
  const cats = [...new Set(pool.map(l => l.category || l.type).filter(Boolean))].sort();
  const cap = CFG.cold_per_day || 10;
  const state = { mode: 'draft', when: 'next' };
  const fSeg = el('select', {}, el('option', { value: '' }, `All segments (${pool.length} ready)`), ...cats.map(c => el('option', { value: c }, `${c} (${pool.filter(l => (l.category || l.type) === c).length})`)));
  const fType = el('select', {}, el('option', { value: 'first' }, 'First email'), el('option', { value: 'fu1' }, 'Follow-up 1 (something new)'), el('option', { value: 'fu2' }, 'Follow-up 2 (close the loop)'));
  const fN = el('input', { type: 'number', min: 1, max: cap, value: cap });
  const fStart = el('input', { type: 'number', min: 1, placeholder: '1 (top of the list)' });
  const fStyle = el('select', {}, el('option', {}, 'House style: one real fact about them + one question'), ...(CFG.targets || []).filter(t => t.segment).map(t => el('option', {}, `${t.segment}: ${t.angle}`)));
  const fSubj = el('input', { type: 'text', placeholder: 'Let Claude write one per lead (recommended)' });
  const hint = el('div', { class: 'hint' }), est = el('div', { class: 'est' });
  const mp = (k, t, s, cls = '') => el('div', { class: 'mp ' + cls + (state.mode === k ? ' on' : ''), 'data-k': k, onclick: e => { if (cls.includes('off')) { toast('Auto-send is off. Set "mode": "send" in outreach.config.json to allow it.'); return; } state.mode = k; e.currentTarget.parentNode.querySelectorAll('.mp').forEach(x => x.classList.toggle('on', x.dataset.k === k)); upd(); } }, el('b', {}, t), el('span', {}, s));
  const modes = el('div', { class: 'modepick' }, mp('draft', 'Drafts only', 'Saved in Gmail, nothing sent'), mp('test', 'Test', 'All to your own inbox'), mp('live', 'Live', SEND ? 'Sent after every check' : 'Off: draft mode is on', 'live' + (SEND ? '' : ' off')));
  const seg = el('div', { class: 'seg' }, ...[['next', 'Next run'], ['morning', "Recipient's morning"], ['drafts', 'Only write drafts']].map(([k, t]) => el('a', { class: state.when === k ? 'on' : '', onclick: e => { state.when = k; seg.querySelectorAll('a').forEach(a => a.classList.toggle('on', a === e.currentTarget)); upd(); } }, t)));
  const copyBtn = el('button', { class: 'btn pri', type: 'button' }, 'Copy brief for Claude');
  function picked() { const list = pool.filter(l => !fSeg.value || (l.category || l.type) === fSeg.value); const s = Math.max(1, +fStart.value || 1) - 1; return { list, take: list.slice(s, s + Math.min(cap, +fN.value || cap)), s }; }
  function upd() {
    const { list, take, s } = picked();
    const n = fType.value === 'first' ? take.length : queued.filter(x => x.n === (fType.value === 'fu1' ? '1' : '2')).reduce((a, x) => a + x.rows.length, 0);
    hint.innerHTML = fType.value === 'first'
      ? `This batch takes <b>${take.length}</b> leads: <b>rows ${s + 1}–${s + take.length}</b> of ${esc(fSeg.value || 'all segments')}. ${list.length} with a public email, never emailed. Anyone already emailed or on the do-not-contact list is left out.`
      : `<b>${n}</b> people are due this follow-up. It goes in the same Gmail thread and stops if they reply.`;
    est.innerHTML = `Cost: <b>nothing extra</b> (runs on your Claude plan with your Gmail connector)<br>Limits: max <b>${cap}</b> new cold emails a day · one cold email per address, ever · max ${MAXFU} follow-ups · every email checked or kept as a draft.`;
  }
  [fSeg, fType, fN, fStart].forEach(x => x.addEventListener('input', upd)); upd();
  copyBtn.onclick = e => {
    const { take } = picked();
    const mode = { draft: 'Save every email as a Gmail DRAFT. Do not send anything.', test: 'Send every email ONLY to my own address as a test. Nobody else.', live: 'Send them the normal way (all checks first; anything that fails a check stays a draft).' }[state.mode];
    const when = { next: 'now', morning: "in each recipient's morning on a weekday", drafts: 'as drafts only' }[state.when];
    const txt = fType.value === 'first'
      ? `/outreach-os:run, but only this batch:\nWrite ${take.length} first emails, style: ${fStyle.value}.\nLeads: ${take.map(l => l.name).join('; ')}\n${fSubj.value ? `Subject: ${fSubj.value}\n` : ''}${mode}\nTiming: ${when}.\nLog every email with the CLI, then rebuild the dashboard.`
      : `/outreach-os:run, but only the ${fType.value === 'fu1' ? 'first follow-ups' : 'close-the-loop follow-ups'} that are due, style: ${fStyle.value}. ${mode} Timing: ${when}. Log them with the CLI, then rebuild the dashboard.`;
    copy(txt, e.currentTarget, 'Copy brief for Claude');
  };
  const right = el('div', { class: 'blist' }, ...queued.slice(0, 3).map(queuedEl), ...[...batches].reverse().map(batchEl));
  if (!batches.length && !queued.length) right.append(el('div', { class: 'empty' }, 'No batches yet. Run /outreach-os:run.'));
  return el('div', { class: 'split' },
    el('div', { class: 'card form' },
      el('h3', {}, 'New batch'),
      el('div', { class: 'hint' }, "Pick who and how. The tracker doesn't send anything itself: it copies a brief, you paste it to Claude, and the run writes the emails within your limits."),
      el('div', { class: 'row2' }, el('label', { class: 'fl' }, 'Sheet', el('select', {}, el('option', {}, 'leads.csv'))), el('label', { class: 'fl' }, 'Email', fType)),
      el('label', { class: 'fl' }, 'Segment', fSeg),
      el('div', { class: 'row2' }, el('label', { class: 'fl' }, `How many (max ${cap} a day)`, fN), el('label', { class: 'fl' }, 'Start from row', fStart)),
      hint,
      el('label', { class: 'fl' }, 'Writing style', fStyle),
      el('div', { class: 'row2' }, el('label', { class: 'fl' }, 'AI that writes the emails', el('select', {}, el('option', {}, 'Claude (your plan)'))), el('label', { class: 'fl' }, 'Researches each lead', el('select', {}, el('option', {}, 'Their own website + listing')))),
      est,
      el('label', { class: 'fl' }, 'Subject line', fSubj),
      el('div', { class: 'fl' }, 'Mode', modes),
      el('div', { class: 'fl' }, 'When', seg),
      el('div', { class: 'rowb' }, copyBtn)),
    el('div', { class: 'card' }, el('h3', {}, 'Batches'), el('div', { class: 'cs' }, batches.length ? `${batches.length} runs since ${fmtDay(batches[0].date)} · ${emailsSent.length} first emails sent` : 'Nothing yet'), right));
};
V.writing = () => {
  const bySubj = DATA.emails.filter(e => e.reply).map(e => [e.subject, e.type]);
  const typeRate = {}; for (const e of DATA.emails) { if (!isDate(e.sent_on)) continue; const t = e.type || 'other'; (typeRate[t] ||= { s: 0, r: 0 }); typeRate[t].s++; if (e.reply) typeRate[t].r++; }
  const rows = Object.entries(typeRate).filter(([, v]) => v.s >= 3).sort((a, b) => b[1].r / b[1].s - a[1].r / a[1].s);
  const rb = el('div', { class: 'hbars' });
  hbars(rb, rows.map(([k, v]) => ({ key: k, total: v.s, label: `${v.r}/${v.s}`, parts: [{ v: v.r, color: '#22c55e', label: 'replied' }, { v: v.s - v.r, color: '#273042', label: 'no reply' }] })));
  const g1 = GAPS[0] || 4, g2 = GAPS[1] || 10;
  const rules = [
    `Signed with your real name${SIG.name ? ' (' + SIG.name + ')' : ''} and one link, never a bare URL`,
    'Your opt-out line in every email; anyone who opts out is never emailed again',
    'No placeholders or [brackets], no em dashes, no stock phrases',
    'One real, specific fact about them',
    'Only public business emails (own website, listing, bio); never guessed',
    `One cold email per address, ever; max ${MAXFU} follow-ups; max ${CFG.cold_per_day || 10} new a day`,
  ];
  if ((CFG.never_mention || []).length) rules.push(`Never mentions: ${CFG.never_mention.join(', ')}`);
  const tg = (CFG.targets || []).filter(t => t.segment);
  return el('div', { class: 'grid' },
    card('s6', 'The sequence', 'Every cold email follows the same steps',
      el('div', { class: 'steps' },
        el('div', { class: 'step' }, el('div', { class: 'd' }, 'Day 0'), el('div', {}, el('b', {}, 'First email'), el('span', {}, `2–4 short sentences: one real fact about them, what you'd do, ${CFG.free_offer ? 'your free offer (' + CFG.free_offer + ')' : 'one small free offer'}, one question.`))),
        el('div', { class: 'step' }, el('div', { class: 'd' }, 'Day ' + g1), el('div', {}, el('b', {}, 'Follow-up 1 · same thread'), el('span', {}, 'Adds something new and useful.'))),
        MAXFU > 1 ? el('div', { class: 'step' }, el('div', { class: 'd' }, 'Day ' + g2), el('div', {}, el('b', {}, 'Follow-up 2 · close the loop'), el('span', {}, "Polite close, says you won't email again. Then the lead is closed."))) : null,
        el('div', { class: 'step' }, el('div', { class: 'd' }, 'Reply'), el('div', {}, el('b', {}, 'You take over'), el('span', {}, 'Claude only drafts a reply; you send it.'))))),
    card('s6', 'Checks before anything is sent', 'If any check fails, the email is kept as a draft', el('ul', { class: 'rules' }, ...rules.map(t => el('li', {}, t)))),
    card('s6', 'Angles by segment', 'From the targets in your settings',
      tg.length ? el('div', { class: 'angles' }, ...tg.map(t => el('div', { class: 'angle' }, el('b', {}, t.segment), el('p', {}, t.angle)))) : el('div', { class: 'empty' }, 'Add targets in outreach.config.json.')),
    card('s6', 'Reply rate by segment', 'Replies out of first emails sent (3+ sent)', rb),
    card('s6', 'Signature', 'How every email ends (a real link, never a bare URL)',
      el('div', { class: 'sig' }, CFG.opt_out ? el('div', { class: 'opt' }, CFG.opt_out) : null, SIG.sign_off || 'Thanks,', el('br'), SIG.name || '', SIG.link_url ? [el('br'), el('a', { href: safeUrl(SIG.link_url) || '#', target: '_blank', rel: 'noopener' }, SIG.link_text || SIG.link_url)] : null, SIG.postal_address ? [el('br'), SIG.postal_address] : null)),
    card('s6', 'Subjects that got a reply', `${bySubj.length} so far`, bySubj.length ? el('ul', { class: 'rules' }, ...bySubj.slice(-8).reverse().map(([s, t]) => el('li', {}, el('span', {}, s, el('span', { style: 'color:var(--dim)' }, ` · ${t}`))))) : el('div', { class: 'empty' }, 'No replies yet.')));
};

/* ================= nav + router ================= */
const NAV = [['OUTREACH', [['dashboard', '▦', 'Dashboard'], ['reply', '✉', 'Needs reply', needsReply.length, 'hot'], ['followups', '↻', 'Follow-ups due', dueTodayN + draftsWaiting.length, 'warm'], ['calls', '☏', 'Calls', prio.length, 'warm'], ['contacts', '☰', 'Contacts', leads.length], ['emails', '➤', 'Sent emails', emailsSent.length], ['batches', '◷', 'Batches', queuedN, 'warm'], ['writing', '✎', 'Email writing']]]];
const lastBatch = batches.length ? batches[batches.length - 1].date : '';
const TITLES = {
  dashboard: ['Dashboard', () => `${leads.length} leads · ${emailsSent.length} emails sent · ${repliedAll.length} replies`],
  reply: ['Needs reply', () => 'People who answered. Replies always go from you.'],
  followups: ['Follow-ups due', () => `${dueTodayN} due today or overdue · ${draftsWaiting.length} drafts waiting in Gmail`],
  calls: ['Calls', () => `${prio.length} priority · ${toCall.length} still to call`],
  contacts: ['Contacts', () => 'Every lead across email, DMs and phone'],
  emails: ['Sent emails', () => 'Every cold email and where it stands'],
  batches: ['Batches', () => lastBatch ? `Last run ${fmtDow(lastBatch)} · mail since ${fmtDay(batches[0].date)}` : 'No runs yet'],
  writing: ['Email writing', () => 'How every email is written and checked'],
};
function route() {
  let h = location.hash.slice(1); if (!V[h]) h = 'dashboard';
  const nav = $('#nav'); nav.innerHTML = '';
  for (const [head, items] of NAV) nav.append(el('div', { class: 'navh' }, head), el('div', { class: 'nav' }, ...items.map(([k, ic, t, b, hot]) => el('a', { href: `#${k}`, class: k === h ? 'on' : '' }, el('span', { class: 'ic' }, ic), t, b ? el('span', { class: 'badge ' + (hot || '') }, b) : null))));
  $('#title').textContent = TITLES[h][0]; $('#subtitle').textContent = TITLES[h][1]();
  document.title = `${TITLES[h][0]} · Outreach OS`;
  onDraw.length = 0;
  const v = $('#view'); v.innerHTML = ''; v.append(V[h]());
  requestAnimationFrame(() => onDraw.forEach(f => f()));
}
$('#acct').textContent = CFG.business || CFG.name || 'Client outreach';
$('#logo').textContent = ((CFG.business || CFG.name || 'O').trim()[0] || 'O').toUpperCase();
$('#sidefoot').append(
  el('div', {}, el('span', { class: 'dot' + (LIVE ? '' : ' off') }), LIVE ? 'Live · edits save to the CSVs' : 'Read-only copy'),
  el('div', {}, 'Mode: ', el('span', { class: 'modechip' + (SEND ? ' send' : '') }, SEND ? `Auto-send · max ${CFG.cold_per_day || 10}/day` : 'Draft mode')),
  el('div', {}, `Data built ${DATA.built_at}`));
$('#reloadBtn').onclick = () => location.reload();
const setBlur = on => { document.body.classList.toggle('blur', on); $('#blurBtn').classList.toggle('on', on); try { localStorage.setItem('oos-blur', on ? '1' : ''); } catch {} };
$('#blurBtn').onclick = () => setBlur(!document.body.classList.contains('blur'));
try { setBlur(localStorage.getItem('oos-blur') === '1' || /blur/.test(location.search)); } catch {}
addEventListener('hashchange', () => { route(); scrollTo(0, 0); });
let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => onDraw.forEach(f => f()), 150); });
route();
try { const y = sessionStorage.getItem('y'); if (y) { sessionStorage.removeItem('y'); requestAnimationFrame(() => scrollTo(0, +y)); } } catch {}
}
</script>
</body>
</html>
"""

if __name__ == "__main__":
    ws = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else oos.find_workspace()
    if not ws:
        sys.exit("No Outreach OS workspace found.")
    print("wrote", build(ws))
