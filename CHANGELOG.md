# Changelog

## Unreleased

- New dashboard: an app-style page with a sidebar (Dashboard, Needs reply, Follow-ups due, Calls, Contacts, Sent
  emails, Batches, Email writing), count badges, six stat tiles, a Today queue, a batch planner that copies a brief for
  Claude, and a "Blur names" button for screenshots. Still one local file, no web fonts or scripts from the internet.
- Sample workspace: replies dated after the email, five more made-up leads ready for a first email.

## 0.1.0 · 2026-12-11

First public release.

- Daily routine (`/outreach-os:run` and the `outreach` skill): sync Gmail (sent drafts, replies, bounces, opt-outs),
  follow-ups, new leads from your targets, personal cold emails, dashboard rebuild. Runs on your Claude subscription
  with your own Gmail connector.
- One settings file, `outreach.config.json`: who you are, the offer, targets, signature, opt-out line, daily limits,
  mode, word rules, optional size check.
- Safety guards in code: draft mode by default, daily caps, one cold email per address ever, at most 2 follow-ups,
  never auto-replying to someone who answered, a permanent do-not-contact list for bounces and opt-outs, one
  recipient, and a style check (no em dashes, stock phrases, placeholders, bare URLs, link shorteners or images).
- `send_guard.py`: a PreToolUse hook that re-checks every real Gmail send and blocks anything that breaks a rule.
- Dashboard (`dashboard.html`) and a local tracker (`/outreach-os:tracker`, 127.0.0.1 only) to mark DMs sent, log
  calls, change statuses and add notes.
- `/outreach-os:setup` (with `--sample` for a made-up demo workspace), `/outreach-os:status`, `/outreach-os:schedule`.
