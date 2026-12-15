<p align="center"><img src=".claude-plugin/icon.png" width="96" alt="Outreach OS"></p>

# Outreach OS

**Finds clients, writes the emails, follows up. A free CRM that runs on your Claude subscription.**

A Claude Code plugin for freelancers, agencies and small teams who sell to other businesses. Every morning it checks
Gmail for replies, writes the follow-ups that are due, finds new leads that fit your settings, writes each one a short
personal email, and puts it in your Gmail drafts. You read, tweak and press Send. A local dashboard shows the whole
pipeline. Safe by default: nothing is sent until you switch that on yourself.

![The Outreach OS dashboard with made-up sample data: sidebar pages, stat tiles, contacts per day, today's queue, funnel and replies](assets/dashboard.png)

## The problem

Outreach works when it's personal and consistent: a real observation about each business, a follow-up four days
later, another a week after that, and a clean stop. Nobody keeps that up by hand. So you end up paying for a CRM, a
lead database and a cold-email tool, gluing them together, and still writing every email yourself. The
"AI SDR" tools that do it for you blast generic emails from rented domains and hurt your name.

## How it works

```
sync Gmail  ->  follow-ups  ->  find leads  ->  write  ->  draft (or send)  ->  dashboard
```

1. **Sync.** Claude checks your Gmail: which drafts you sent, who replied, what bounced, who asked to be left alone.
2. **Follow-ups.** At most two per person, 4 and 10 days after the first email (you choose the gaps). The first adds
   something useful, the second closes the loop politely. Anyone who replied gets no automatic email, ever.
3. **Find leads.** Claude searches the web for businesses that match your targets, reads their own sites, and keeps
   only public business contacts. It never guesses an email address. Duplicates and anyone on your do-not-contact
   list are refused.
4. **Write.** 2-4 sentences: one real thing it noticed about them, what you'd do about it, your free offer, one easy
   question. Then your opt-out line and your signature.
5. **Draft or send.** Every email goes through a check first (below). In draft mode it lands in Gmail drafts.
6. **Dashboard.** `dashboard.html` is rebuilt from your CSVs. It's a small local app with a sidebar: Dashboard
   (numbers, charts and what needs you today), Needs reply, Follow-ups due, Calls, Contacts, Sent emails, Batches
   (every run, what's queued, and a planner that writes a brief for Claude) and Email writing (your sequence, checks,
   angles and signature). "Blur names" hides names, emails and messages so you can share a screenshot.

Run it by hand with `/outreach-os:run`, or let it run every weekday morning (`/outreach-os:schedule`).

## No CRM subscription, no API key

- **Your Claude plan does the work.** The routine is a Claude Code chat, so it counts toward the plan you already
  pay for. No API key, nothing billed per lead.
- **Your own Gmail, through Claude's Gmail connector.** No SMTP passwords, no sending domains, no third-party
  inbox access.
- **Your data stays on your computer.** Leads and emails are four CSV files in a folder you choose. The tracker
  server listens on `127.0.0.1` only. The dashboard loads no fonts or scripts from the internet. The only thing that
  leaves your machine is the email you approve, through Gmail.
- **Plain files.** Open the CSVs in any spreadsheet app, back them up, put them in git. No lock-in.

## Safety guards (in code, not just in a prompt)

The rules below are enforced by Python, and a `PreToolUse` hook re-checks every real Gmail send. If Claude
ever tries to send something that breaks a rule, the hook blocks the call and tells it to save a draft.

| Guard | What it does |
|---|---|
| **Draft mode by default** | Emails land in Gmail drafts. Auto-send is one setting (`"mode": "send"`) you turn on yourself. |
| **Daily cap** | At most `cold_emails_per_day` new emails (default 10), and `new_leads_per_day` new leads. |
| **One cold email per address, ever** | Checked against every email you've ever logged. |
| **At most 2 follow-ups** | Then the thread is closed. Not configurable above 2. |
| **Never auto-replies** | Someone answered? Every email to them is a draft or nothing. You handle conversations. |
| **Bounces and opt-outs** | A bounce or "please stop" puts the address (or the whole business domain) on `do-not-contact.csv` for good. |
| **Public business contacts only** | From their own site, listing or bio. No guessed addresses, no personal contacts, no bought lists. |
| **No spam patterns** | Em dashes, "I hope this email finds you well", "quick question", hype words, ALL-CAPS subjects, bare URLs, link shorteners, tracking images, placeholders like `[First Name]`, and any word on your `never_mention` list send the email to drafts with the reason. |
| **One recipient** | No cc, no bcc, no attachments on outreach email. |
| **DMs and calls stay yours** | Instagram or LinkedIn DMs are a to-do list with the message ready to copy. Calls are a list. Neither is ever sent or made for you. |

## Cold email rules, in one paragraph

Use your real name, a real reply-to address and a subject that matches the email. Every cold email and follow-up
must give an easy way to opt out (Outreach OS adds your `opt_out_line` and refuses to send without it) and you must
honour it (it does, for good). Emailing US businesses? CAN-SPAM also wants your postal address: set
`signature.postal_address`. In the UK and EU, B2B cold email is generally allowed when it's relevant to the person's
role and they can opt out, but check the rules where you and they are. This is not legal advice.

## Install (about 5 minutes)

1. In Claude Code:

   ```
   /plugin marketplace add SayankSinghDhunna/outreach-os
   /plugin install outreach-os@outreach-os
   ```

2. Connect Gmail in Claude's connector settings (Settings → Connectors → Gmail), if you haven't.
3. Make your workspace and fill in your settings. Claude asks you a few questions:

   ```
   /outreach-os:setup ~/outreach
   ```

   Want to look around first? `/outreach-os:setup ~/outreach-demo --sample` makes a workspace full of made-up
   businesses, then `/outreach-os:tracker` opens the dashboard.
4. Run it: `/outreach-os:run`. Read the drafts in Gmail, then `/outreach-os:schedule` to run it every morning.

Needs Python 3.9+ (already on macOS and most Linux machines). No other dependencies.

## Use it

| Command | What it does |
|---|---|
| `/outreach-os:setup [folder] [--sample]` | Makes your workspace and fills in `outreach.config.json` with you |
| `/outreach-os:run` | The daily routine: sync, follow-ups, new leads, emails, dashboard |
| `/outreach-os:tracker` | Opens the dashboard with editing on: mark DMs sent, log calls, change a status, add notes (127.0.0.1 only) |
| `/outreach-os:status` | Today's numbers, the mode, and anything wrong with your settings |
| `/outreach-os:schedule` | Runs it every weekday morning ([recipe](docs/schedule.md)) |

You can also just ask: *"find me 10 dental clinics in Austin and draft them emails"*, *"who replied this week?"*,
*"mark Ledgerline as a client"*.

![Dashboard charts: contacts per day by channel, today's queue, funnel, replies over time, categories and stages](assets/pipeline.png)

## Your settings

One file, `outreach.config.json`, in your workspace. The important parts:

```json
{
  "you": { "name": "Alex Rivera", "business": "Rivera Studio", "what_you_do": "Websites and booking for local businesses" },
  "offer": { "services": ["Website with online booking"], "free_offer": "a 1-minute demo on their own site", "proof": "" },
  "targets": [
    { "segment": "Clinics in Austin with 30+ Google reviews", "where_to_look": "Google Maps, their sites",
      "angle": "No online booking -> booking page + reminders", "size_check": false }
  ],
  "signature": { "name": "Alex Rivera", "link_text": "riverastudio.example", "link_url": "https://riverastudio.example", "postal_address": "" },
  "opt_out_line": "If this isn't useful, just reply \"no thanks\" and I won't email again.",
  "mode": "draft",
  "limits": { "new_leads_per_day": 10, "cold_emails_per_day": 10, "follow_ups": 2, "follow_up_after_days": [4, 10], "calls_per_day": 15 },
  "rules": { "never_mention": [], "banned_phrases": ["..."], "min_sentences": 2, "max_sentences": 6 },
  "size_check": { "enabled": false, "min_signs": 2, "signs": ["2+ partners or a team page", "30+ Google reviews", "..."] }
}
```

The full file with every default is [`templates/outreach.config.json`](templates/outreach.config.json).
**`size_check`** is an optional example of a fit filter: for targets where volume matters (law or accounting
firms, say), Claude only adds a lead after finding at least two signs of a steady flow of work, and writes them in
the notes. Edit the signs, or leave it off.

## What's in your workspace

```
~/outreach/
  outreach.config.json   your settings
  leads.csv              every lead: type, category, channel, status, fit, pitch, notes, call priority
  emails.csv             every email: sent / draft / replied / bounced, follow-ups, thread, reply summary
  dm-todo.csv            DMs for you to send by hand, message ready
  do-not-contact.csv     addresses and domains that are never emailed again
  dashboard.html         open it, or use /outreach-os:tracker to edit from it
```

See [`examples/sample-workspace`](examples/sample-workspace) for one filled with made-up businesses (every domain
ends in `.example`, every phone number is a 555-01xx fictional number).

## What's inside

| Part | Kind | What it does |
|---|---|---|
| `skills/outreach` | skill | The daily routine and its rules, for Claude |
| `hooks/hooks.json` → `scripts/send_guard.py` | hook | Re-checks every Gmail send against the guards; blocks anything else |
| `scripts/oos.py` | library | Config, CSVs, the checks, dedupe, the do-not-contact list |
| `scripts/cli.py` | CLI | `status`, `due`, `check`, `add-lead`, `add-dm`, `log-email`, `update`, `suppress`, `dashboard`, `tracker` |
| `scripts/dashboard.py`, `scripts/tracker_server.py` | local app | The dashboard, and a 127.0.0.1-only server that saves your edits to the CSVs |
| 5 commands | commands | `setup`, `run`, `tracker`, `status`, `schedule` |

## Develop

```
python3 -m unittest discover -s tests      # standard library only
python3 examples/make_sample.py            # rebuild the sample workspace
claude --plugin-dir .                      # try your changes in Claude Code
```

## Part of a family

Outreach OS sits next to [Venture OS](https://github.com/SayankSinghDhunna/venture-os) (run many projects
through many Claude chats without losing track) and [Clip OS](https://github.com/SayankSinghDhunna/clip-os) (long videos in, captioned reels out). All three run on
your own Claude subscription.

Want this set up and tuned for your business? [Get in touch](https://sayanksinghdhunna.com).

## License

MIT. Made by [Sayank Singh Dhunna](https://github.com/SayankSinghDhunna). Less busywork. More business.
