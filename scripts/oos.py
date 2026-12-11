"""Outreach OS core: workspace, config, CSV files and the safety guards.

Standard library only. Every other script imports this module, and the send guard hook
runs the same checks on the real Gmail call, so the rules live in one place.
"""
import csv
import html
import json
import os
import re
from datetime import date, timedelta

CONFIG_NAME = "outreach.config.json"
PLUGIN_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_CONFIG = os.path.join(PLUGIN_ROOT, "templates", CONFIG_NAME)
POINTER = os.path.join(os.path.expanduser("~"), ".outreach-os", "workspace")

FILES = {
    "leads": "leads.csv",
    "emails": "emails.csv",
    "dms": "dm-todo.csv",
    "suppress": "do-not-contact.csv",
}
HEADERS = {
    "leads": ["added_on", "name", "type", "category", "contact", "link", "offer", "channel", "status",
              "last_contact", "follow_up_due", "fit_1to5", "pitch_angle", "notes",
              "call_priority", "call_phone", "call_why"],
    "emails": ["date_drafted", "name", "type", "to_email", "subject", "offer", "status", "sent_on",
               "follow_ups", "follow_up_due", "thread_id", "reply", "notes"],
    "dms": ["due", "name", "platform", "profile", "what_to_do", "message_to_send", "done"],
    "suppress": ["value", "reason", "added_on"],
}

# email statuses
DRAFT, SENT, REPLIED, BOUNCED, DNC, CLOSED = "draft", "sent", "replied", "bounced", "do not contact", "closed - no reply"
STOP_STATUSES = (REPLIED, BOUNCED, DNC)
FREE_MAIL = {"gmail.com", "googlemail.com", "yahoo.com", "outlook.com", "hotmail.com", "live.com", "icloud.com",
             "me.com", "aol.com", "proton.me", "protonmail.com", "gmx.com", "zoho.com", "yandex.com", "rediffmail.com"}
EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+'-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


# ---------- workspace + config ----------

def today():
    override = os.environ.get("OUTREACH_OS_TODAY")  # for tests and the sample
    return date.fromisoformat(override) if override else date.today()


def find_workspace(start=None):
    """Env OUTREACH_OS_HOME, then the folder (or a parent) holding outreach.config.json, then ~/.outreach-os/workspace.
    With an explicit start folder, only that folder and its parents count."""
    env = os.environ.get("OUTREACH_OS_HOME")
    if start is None and env and os.path.isfile(os.path.join(env, CONFIG_NAME)):
        return os.path.abspath(env)
    d = os.path.abspath(start or os.getcwd())
    while True:
        if os.path.isfile(os.path.join(d, CONFIG_NAME)):
            return d
        parent = os.path.dirname(d)
        if parent == d:
            break
        d = parent
    if start is None and os.path.isfile(POINTER):
        with open(POINTER, encoding="utf-8") as f:
            p = f.read().strip()
        if p and os.path.isfile(os.path.join(p, CONFIG_NAME)):
            return p
    return None


def remember_workspace(path):
    os.makedirs(os.path.dirname(POINTER), exist_ok=True)
    with open(POINTER, "w", encoding="utf-8") as f:
        f.write(os.path.abspath(path) + "\n")


def _merge(base, over):
    out = dict(base)
    for k, v in (over or {}).items():
        out[k] = _merge(base[k], v) if isinstance(v, dict) and isinstance(base.get(k), dict) else v
    return out


def defaults():
    with open(TEMPLATE_CONFIG, encoding="utf-8") as f:
        return json.load(f)


def load_config(ws):
    with open(os.path.join(ws, CONFIG_NAME), encoding="utf-8") as f:
        cfg = _merge(defaults(), json.load(f))
    cfg["mode"] = "send" if str(cfg.get("mode", "draft")).strip().lower() == "send" else "draft"
    return cfg


def config_problems(cfg):
    """Things that must be filled in before the daily run writes to anyone."""
    p = []
    if cfg["you"]["name"] in ("", "Your Name"):
        p.append("you.name is not set")
    if cfg["signature"]["name"] in ("", "Your Name"):
        p.append("signature.name is not set (a real sender name is required)")
    if "example.com" in cfg["signature"].get("link_url", ""):
        p.append("signature.link_url still points at example.com")
    if not cfg.get("opt_out_line", "").strip():
        p.append("opt_out_line is empty (every cold email needs a way to opt out)")
    if not cfg.get("targets") or cfg["targets"][0]["segment"].startswith("Who to look for"):
        p.append("targets are not set")
    lim = cfg["limits"]
    if int(lim.get("follow_ups", 2)) > 2:
        p.append("limits.follow_ups is above 2: Outreach OS sends at most 2 follow-ups")
    if len(lim.get("follow_up_after_days", [])) < int(lim.get("follow_ups", 2)):
        p.append("limits.follow_up_after_days needs one number per follow-up")
    return p


# ---------- CSV files ----------

def path(ws, key):
    return os.path.join(ws, FILES[key])


def load(ws, key):
    p = path(ws, key)
    if not os.path.exists(p):
        return list(HEADERS[key]), []
    with open(p, newline="", encoding="utf-8-sig") as f:
        r = csv.DictReader(f)
        rows = [{(k or "").strip(): (v or "").strip() for k, v in row.items() if k is not None} for row in r]
        header = [h.strip() for h in (r.fieldnames or HEADERS[key])]
    for h in HEADERS[key]:  # older files gain new columns at the end
        if h not in header:
            header.append(h)
    return header, rows


def save(ws, key, header, rows):
    p = path(ws, key)
    tmp = p + ".tmp"
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({h: r.get(h, "") for h in header})
    os.replace(tmp, p)


def ensure_files(ws):
    for key in FILES:
        if not os.path.exists(path(ws, key)):
            save(ws, key, HEADERS[key], [])


def add_note(row, text, day=None):
    text = " ".join((text or "").split())
    if text:
        prev = row.get("notes", "").strip()
        row["notes"] = (prev + "; " if prev else "") + f"{(day or today()).isoformat()}: {text}"


def norm(s):
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def norm_name(s):
    s = norm(s)
    s = re.sub(r"\(.*?\)", "", s)
    return re.sub(r"[^a-z0-9]+", "", s)


def domain_of(s):
    s = (s or "").strip().lower()
    if "@" in s:
        return s.rsplit("@", 1)[1]
    m = re.match(r"^(?:https?://)?(?:www\.)?([^/:?#\s]+)", s)
    return m.group(1) if m and "." in m.group(1) else ""


def isdate(s):
    return bool(re.match(r"^\d{4}-\d{2}-\d{2}$", s or ""))


def days(n):
    return (today() + timedelta(days=n)).isoformat()


# ---------- suppression (do not contact) ----------

def suppressed(ws, address):
    """Return the reason if this address or its business domain is on the do-not-contact list."""
    address = (address or "").strip().lower()
    dom = domain_of(address)
    _, rows = load(ws, "suppress")
    for r in rows:
        v = r.get("value", "").strip().lower()
        if not v:
            continue
        if v == address or (dom and dom not in FREE_MAIL and v in (dom, "@" + dom)):
            return r.get("reason") or "do not contact"
    _, emails = load(ws, "emails")
    for e in emails:
        if e.get("to_email", "").strip().lower() == address and norm(e.get("status")) in (BOUNCED, DNC):
            return e["status"]
    return ""


def suppress(ws, value, reason):
    value = (value or "").strip().lower()
    if not value:
        raise ValueError("nothing to suppress")
    h, rows = load(ws, "suppress")
    if not any(r.get("value", "").lower() == value for r in rows):
        rows.append({"value": value, "reason": reason or "do not contact", "added_on": today().isoformat()})
        save(ws, "suppress", h, rows)


# ---------- the email checks ----------

def signature_html(cfg):
    s = cfg["signature"]
    lines = [html.escape(s.get("sign_off", "Thanks,")), html.escape(s["name"])]
    if s.get("link_url"):
        lines.append(f'<a href="{html.escape(s["link_url"], quote=True)}">{html.escape(s.get("link_text") or s["link_url"])}</a>')
    if s.get("postal_address"):
        lines.append(html.escape(s["postal_address"]))
    return "<p>" + "<br>".join(lines) + "</p>"


def html_to_text(h):
    h = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>", "\n", h or "")
    h = re.sub(r"<[^>]+>", "", h)
    return html.unescape(h)


def _sentences(text):
    parts = [p for p in re.split(r"(?<=[.?!])\s+|\n+", text) if re.search(r"[A-Za-z]{2,}", p)]
    return len(parts)


def lint(cfg, subject, body_html, kind):
    """Style and content checks. Any problem means the email is saved as a draft, never sent."""
    probs = []
    rules = cfg["rules"]
    sig = cfg["signature"]
    text = html_to_text(body_html)
    everything = (subject or "") + "\n" + text
    low = everything.lower()

    if not (subject or "").strip() and kind == "cold":
        probs.append("subject is empty")
    if len(subject or "") > 70:
        probs.append("subject is longer than 70 characters")
    if subject and subject.upper() == subject and re.search(r"[A-Z]{4}", subject):
        probs.append("subject is in capitals")
    if everything.count("!") > 1:
        probs.append("more than one exclamation mark")
    for ch in rules.get("banned_characters", []):
        if ch and ch in everything:
            probs.append(f"contains the banned character {ch!r} (dash-style AI pattern)")
    for ph in rules.get("banned_phrases", []):
        if ph and ph.lower() in low:
            probs.append(f"contains the phrase {ph!r}")
    for w in rules.get("never_mention", []):
        if w and re.search(r"(?i)\b" + re.escape(w) + r"\b", everything):
            probs.append(f"mentions {w!r}, which is on your never_mention list")
    if re.search(r"\[[^\]]{1,40}\]|\{\{|\}\}|<(?:name|first ?name|company)>|\bTODO\b|\bTBD\b|lorem ipsum|XXX", everything, re.I):
        probs.append("has a placeholder ([...], {{...}}, TODO)")
    # links: only the signature link, written as a real <a> tag
    anchors = re.findall(r"(?is)<a\s[^>]*href=\"([^\"]+)\"", body_html or "")
    if len(anchors) > 1:
        probs.append("more than one link (keep only the signature link)")
    bare = re.sub(r"(?is)<a\s[^>]*>.*?</a>", "", body_html or "")
    if re.search(r"https?://|www\.", html_to_text(bare), re.I):
        probs.append("has a bare URL (Gmail rewrites these; link only in the signature)")
    if re.search(r"(?i)bit\.ly|tinyurl|t\.co/|goo\.gl|ow\.ly", body_html or ""):
        probs.append("uses a link shortener")
    if re.search(r"(?i)<img\b", body_html or ""):
        probs.append("has an image (tracking-pixel style); cold emails are text only")
    # signature + opt-out
    if sig.get("name") and sig["name"].lower() not in low:
        probs.append("signature name is missing")
    if sig.get("link_url") and sig["link_url"].lower().rstrip("/") not in (body_html or "").lower():
        probs.append("signature link is missing")
    if kind in ("cold", "follow_up"):
        opt = norm(cfg.get("opt_out_line", ""))
        if opt and opt not in norm(text):
            probs.append("opt-out line is missing")
    # length: count sentences in the part above the signature and opt-out line
    body_only = text
    for cut in (sig.get("sign_off") or "", cfg.get("opt_out_line") or ""):
        if cut and cut in body_only:
            body_only = body_only.split(cut)[0]
    n = _sentences(body_only)
    lo, hi = int(rules.get("min_sentences", 2)), int(rules.get("max_sentences", 6))
    if kind == "cold" and not lo <= n <= hi:
        probs.append(f"{n} sentences before the signature (aim for {lo}-{hi})")
    if kind == "follow_up" and n > hi:
        probs.append(f"{n} sentences (follow-ups should be shorter)")
    return probs


def check(ws, cfg, msg):
    """Decide what may happen to one email.

    msg: {to: str|list, cc?, bcc?, kind: cold|follow_up|reply, subject, html, attachments?}
    Returns {action: send|draft|skip, reasons: [...], blocks: [...], problems: [...]}.
      skip  = must not be written at all (do not contact, duplicate, cap reached, nothing due)
      draft = save to Gmail drafts only (draft mode, a reply, or a style problem)
      send  = may be sent now (send mode and every check passed)
    """
    kind = msg.get("kind") or "cold"
    to = msg.get("to")
    to = [to] if isinstance(to, str) else list(to or [])
    to = [t.strip().lower() for t in to if t and t.strip()]
    extra = [x for k in ("cc", "bcc") for x in (msg.get(k) or [])]
    blocks, problems = [], []

    if len(to) != 1:
        blocks.append("exactly one recipient is allowed")
    if extra:
        blocks.append("no cc or bcc on outreach emails")
    addr = to[0] if to else ""
    if addr and not EMAIL_RE.match(addr):
        blocks.append(f"{addr!r} is not a valid email address")

    _, emails = load(ws, "emails")
    rows = [e for e in emails if e.get("to_email", "").strip().lower() == addr] if addr else []
    why = suppressed(ws, addr) if addr else ""
    if why:
        blocks.append(f"{addr} is on the do-not-contact list ({why})")

    lim = cfg["limits"]
    if kind == "cold":
        if rows:
            blocks.append(f"{addr} was already emailed on {rows[0].get('date_drafted') or '?'} (one cold email per address, ever)")
        t = today().isoformat()
        n_today = sum(1 for e in emails if e.get("date_drafted") == t and e.get("to_email"))
        cap = int(lim.get("cold_emails_per_day", 10))
        if n_today >= cap:
            blocks.append(f"daily cap reached: {n_today}/{cap} cold emails today")
    elif kind == "follow_up":
        if not rows:
            blocks.append(f"{addr} has no cold email in emails.csv, so there is nothing to follow up")
        else:
            e = rows[0]
            st = norm(e.get("status"))
            done = int(e.get("follow_ups") or 0)
            if st == REPLIED or e.get("reply"):
                blocks.append(f"{addr} has replied: answer them yourself, never automatically")
            elif st in (CLOSED, BOUNCED, DNC):
                blocks.append(f"{addr} is {st}")
            elif st != SENT:
                blocks.append(f"the cold email to {addr} has not been sent yet (status {st or 'empty'})")
            elif done >= min(2, int(lim.get("follow_ups", 2))):
                blocks.append(f"{addr} already had {done} follow-ups (the limit)")
            elif isdate(e.get("follow_up_due")) and e["follow_up_due"] > today().isoformat():
                blocks.append(f"the next follow-up to {addr} is not due until {e['follow_up_due']}")
    elif kind == "reply":
        problems.append("replies to people who answered are always drafts: you send them yourself")
    else:
        blocks.append(f"unknown kind {kind!r}")

    if msg.get("attachments"):
        problems.append("has attachments (cold outreach is text only)")
    problems += lint(cfg, msg.get("subject", ""), msg.get("html") or msg.get("htmlBody") or msg.get("body") or "", kind)

    if blocks:
        action = "skip"
    elif problems or cfg["mode"] != "send" or kind == "reply":
        action = "draft"
    else:
        action = "send"
    reasons = blocks + problems
    if action == "draft" and not problems and cfg["mode"] != "send":
        reasons = ["draft mode is on (set \"mode\": \"send\" in outreach.config.json to auto-send)"]
    return {"action": action, "reasons": reasons, "blocks": blocks, "problems": problems, "mode": cfg["mode"]}


# ---------- leads ----------

def find_duplicate(ws, lead):
    """Name, email or website domain already in leads, emails or the do-not-contact list."""
    nm = norm_name(lead.get("name"))
    contact = (lead.get("contact") or "").strip().lower()
    doms = {d for d in (domain_of(contact), domain_of(lead.get("link"))) if d and d not in FREE_MAIL
            and not d.endswith(("instagram.com", "youtube.com", "facebook.com", "linkedin.com", "google.com", "maps.app.goo.gl", "x.com", "tiktok.com"))}
    _, leads = load(ws, "leads")
    _, emails = load(ws, "emails")
    for l in leads:
        if nm and norm_name(l.get("name")) == nm:
            return f"lead {l['name']!r} already exists"
        if contact and "@" in contact and l.get("contact", "").strip().lower() == contact:
            return f"{contact} already belongs to {l['name']!r}"
        if doms & {domain_of(l.get("contact")), domain_of(l.get("link"))}:
            return f"same website as {l['name']!r}"
    for e in emails:
        if nm and norm_name(e.get("name")) == nm:
            return f"{e['name']!r} is already in emails.csv"
        if contact and e.get("to_email", "").strip().lower() == contact:
            return f"{contact} was already emailed"
    if contact and "@" in contact and suppressed(ws, contact):
        return f"{contact} is on the do-not-contact list"
    for d in doms:
        if suppressed(ws, "x@" + d):
            return f"{d} is on the do-not-contact list"
    return ""


def add_lead(ws, cfg, lead):
    if not (lead.get("name") or "").strip():
        raise ValueError("name is required")
    dup = find_duplicate(ws, lead)
    if dup:
        return {"ok": False, "duplicate": dup}
    h, rows = load(ws, "leads")
    t = today().isoformat()
    added_today = sum(1 for r in rows if r.get("added_on") == t)
    row = {k: str(lead.get(k, "") or "").strip() for k in h}
    row["added_on"] = row["added_on"] or t
    row["status"] = row["status"] or "new"
    rows.append(row)
    save(ws, "leads", h, rows)
    cap = int(cfg["limits"].get("new_leads_per_day", 10))
    return {"ok": True, "added_today": added_today + 1, "cap": cap, "over_cap": added_today + 1 > cap}


def add_dm(ws, rec):
    """Queue a DM for the user to send by hand. Never sent automatically."""
    name = (rec.get("name") or "").strip()
    msg = (rec.get("message_to_send") or "").strip()
    if not name or not msg:
        raise ValueError("name and message_to_send are required")
    h, rows = load(ws, "dms")
    for r in rows:
        if norm_name(r.get("name")) == norm_name(name) and norm(r.get("what_to_do")) == norm(rec.get("what_to_do") or "first dm"):
            return {"ok": False, "duplicate": f"{name} already has this DM ({r.get('done') or 'open'})"}
    rows.append({"due": rec.get("due") if isdate(rec.get("due")) else today().isoformat(), "name": name,
                 "platform": rec.get("platform") or "Instagram", "profile": rec.get("profile", ""),
                 "what_to_do": rec.get("what_to_do") or "First DM", "message_to_send": msg, "done": ""})
    save(ws, "dms", h, rows)
    return {"ok": True}


def _lead_for(leads, name, addr):
    nm = norm_name(name)
    for l in leads:
        if (nm and norm_name(l.get("name")) == nm) or (addr and l.get("contact", "").strip().lower() == addr):
            return l
    return None


def log_email(ws, cfg, rec):
    """Record what happened to one email after Gmail accepted it.

    rec: {kind: cold|follow_up, status: sent|draft, to, name?, type?, subject?, offer?, thread_id?, note?}
    """
    kind, status = rec.get("kind", "cold"), rec.get("status", DRAFT)
    if status not in (SENT, DRAFT):
        raise ValueError("status must be 'sent' or 'draft'")
    addr = (rec.get("to") or "").strip().lower()
    if not EMAIL_RE.match(addr):
        raise ValueError("to must be one email address")
    t = today().isoformat()
    eh, emails = load(ws, "emails")
    lh, leads = load(ws, "leads")
    gaps = cfg["limits"].get("follow_up_after_days", [4, 10])
    row = next((e for e in emails if e.get("to_email", "").strip().lower() == addr), None)

    if kind == "cold":
        if row:
            raise ValueError(f"{addr} is already in emails.csv")
        row = {h: "" for h in eh}
        row.update(date_drafted=t, name=rec.get("name", ""), type=rec.get("type", ""), to_email=addr,
                   subject=rec.get("subject", ""), offer=rec.get("offer", ""), status=status,
                   thread_id=rec.get("thread_id", ""), follow_ups="0")
        if status == SENT:
            row["sent_on"] = t
            row["follow_up_due"] = days(int(gaps[0]))
        add_note(row, rec.get("note"))
        emails.append(row)
        lead = _lead_for(leads, rec.get("name"), addr)
        if lead:
            lead["status"] = f"email sent {t}" if status == SENT else f"email drafted {t}"
            if status == SENT:
                lead["last_contact"] = t
                lead["follow_up_due"] = row["follow_up_due"]
    elif kind == "follow_up":
        if not row:
            raise ValueError(f"{addr} is not in emails.csv")
        n = int(row.get("follow_ups") or 0) + 1
        row["follow_ups"] = str(n)
        add_note(row, f"follow-up {n} {'sent' if status == SENT else 'drafted'}" + (f": {rec['note']}" if rec.get("note") else ""))
        limit = min(2, int(cfg["limits"].get("follow_ups", 2)))
        if n >= limit:
            row["status"] = CLOSED
            row["follow_up_due"] = ""
        else:
            base = date.fromisoformat(row["sent_on"]) if isdate(row.get("sent_on")) else today()
            row["follow_up_due"] = (base + timedelta(days=int(gaps[min(n, len(gaps) - 1)]))).isoformat()
        lead = _lead_for(leads, row.get("name"), addr)
        if lead:
            lead["last_contact"] = t
            lead["follow_up_due"] = row["follow_up_due"]
    else:
        raise ValueError("kind must be cold or follow_up")
    save(ws, "emails", eh, emails)
    save(ws, "leads", lh, leads)
    return {"ok": True, "row": row}


def update(ws, cfg, rec):
    """Status changes found while syncing Gmail: sent (a draft went out), replied, bounced, do not contact."""
    addr = (rec.get("to") or "").strip().lower()
    st = norm(rec.get("status"))
    eh, emails = load(ws, "emails")
    lh, leads = load(ws, "leads")
    row = next((e for e in emails if addr and e.get("to_email", "").strip().lower() == addr), None)
    if row is None and rec.get("name"):
        row = next((e for e in emails if norm_name(e.get("name")) == norm_name(rec["name"])), None)
    lead = _lead_for(leads, rec.get("name") or (row or {}).get("name"), addr)
    if row is None and lead is None:
        raise ValueError("no email or lead matches")
    t = today().isoformat()
    when = rec.get("date") if isdate(rec.get("date")) else t
    gaps = cfg["limits"].get("follow_up_after_days", [4, 10])
    if st == SENT and row:
        row["status"] = SENT
        row["sent_on"] = when
        row["follow_up_due"] = (date.fromisoformat(when) + timedelta(days=int(gaps[0]))).isoformat()
        if lead:
            lead["status"], lead["last_contact"], lead["follow_up_due"] = f"email sent {when}", when, row["follow_up_due"]
    elif st == REPLIED:
        if row:
            row["status"], row["follow_up_due"] = REPLIED, ""
            row["reply"] = rec.get("reply", row.get("reply", ""))
        if lead:
            lead["status"], lead["last_contact"], lead["follow_up_due"] = f"replied {when}", when, ""
    elif st in (BOUNCED, DNC):
        if row:
            row["status"], row["follow_up_due"] = st, ""
        if lead:
            lead["status"], lead["follow_up_due"] = st, ""
        target = addr or (row or {}).get("to_email") or (lead or {}).get("contact", "")
        if "@" in target:
            suppress(ws, target, st)
    elif st in (CLOSED, "closed"):
        if row:
            row["status"], row["follow_up_due"] = CLOSED, ""
    else:
        raise ValueError("status must be sent, replied, bounced, do not contact or closed")
    if rec.get("thread_id") and row:
        row["thread_id"] = rec["thread_id"]
    for r in (row, lead):
        if r is not None:
            add_note(r, rec.get("note"))
    save(ws, "emails", eh, emails)
    save(ws, "leads", lh, leads)
    return {"ok": True}


def due(ws, cfg):
    """Today's plan: drafts to sync, threads to check for replies, follow-ups due, caps left."""
    t = today().isoformat()
    _, emails = load(ws, "emails")
    _, leads = load(ws, "leads")
    _, dms = load(ws, "dms")
    lim = cfg["limits"]
    limit = min(2, int(lim.get("follow_ups", 2)))
    out = {"today": t, "mode": cfg["mode"], "drafts_to_sync": [], "check_replies": [], "follow_ups_due": []}
    recent = (today() - timedelta(days=45)).isoformat()
    for e in emails:
        st = norm(e.get("status"))
        base = {"name": e.get("name"), "to": e.get("to_email"), "thread_id": e.get("thread_id"), "subject": e.get("subject")}
        if st == DRAFT:
            out["drafts_to_sync"].append({**base, "date_drafted": e.get("date_drafted")})
        if st in (SENT, CLOSED) and (e.get("sent_on") or "") >= recent:
            out["check_replies"].append({**base, "sent_on": e.get("sent_on")})
        n = int(e.get("follow_ups") or 0)
        if st == SENT and not e.get("reply") and n < limit and isdate(e.get("follow_up_due")) and e["follow_up_due"] <= t \
                and not suppressed(ws, e.get("to_email")):
            out["follow_ups_due"].append({**base, "follow_up": n + 1, "sent_on": e.get("sent_on"),
                                          "last": n + 1 == limit})
    sent_today = sum(1 for e in emails if e.get("date_drafted") == t)
    added_today = sum(1 for l in leads if l.get("added_on") == t)
    out["cold_emails_left_today"] = max(0, int(lim.get("cold_emails_per_day", 10)) - sent_today)
    out["new_leads_left_today"] = max(0, int(lim.get("new_leads_per_day", 10)) - added_today)
    out["dms_due"] = sum(1 for r in dms if norm(r.get("done")) not in ("yes", "skipped") and isdate(r.get("due")) and r["due"] <= t)
    out["calls_waiting"] = sum(1 for l in leads if "phone" in norm(l.get("channel")) and norm(l.get("status")) in ("", "new"))
    out["config_problems"] = config_problems(cfg)
    return out

