#!/usr/bin/env python3
"""PreToolUse hook: the last check before any email tool sends from an Outreach OS workspace.

It reads the real tool call (recipients, subject, body) and runs the same checks as `cli.py check`.
Anything but a clean "send" verdict is denied, with the reason, so Claude saves a draft instead.

Scope: chats whose folder is an Outreach OS workspace (or inside one), plus any email to an address that is
in your workspace's leads, emails or do-not-contact list, whatever folder the chat is in. Your other email, and
tools without email recipients (e.g. a chat app's send_message), are left alone.
Inside a workspace it fails closed: if the check itself crashes, the send is denied.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def decide(reason):
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                             "permissionDecisionReason": "Outreach OS: " + reason}}))
    sys.exit(0)


def as_list(v):
    if not v:
        return []
    return [v] if isinstance(v, str) else [x for x in v if isinstance(x, str)]


def known_prospect(oos, ws, recipients):
    addrs = {r.strip().lower() for r in recipients if "@" in r}
    try:
        _, leads = oos.load(ws, "leads")
        _, emails = oos.load(ws, "emails")
    except Exception:
        return True  # unreadable tracker: be safe
    known = {l.get("contact", "").strip().lower() for l in leads} | {e.get("to_email", "").strip().lower() for e in emails}
    return bool(addrs & known) or any(oos.suppressed(ws, a) for a in addrs)


def main():
    try:
        event = json.load(sys.stdin)
    except Exception:
        return
    tool = event.get("tool_name", "")
    inp = event.get("tool_input") or {}
    if "send" not in tool.lower() or not isinstance(inp, dict):
        return
    import oos
    recipients = as_list(inp.get("to")) + as_list(inp.get("cc")) + as_list(inp.get("bcc"))
    has_email = any("@" in r for r in recipients)
    if not has_email and not inp.get("draftId"):
        return
    ws = oos.find_workspace(event.get("cwd") or os.getcwd())
    if not ws:
        home = oos.find_workspace()  # env or ~/.outreach-os/workspace
        if not home or not has_email or not known_prospect(oos, home, recipients):
            return
        ws = home
    try:
        cfg = oos.load_config(ws)
        if cfg["mode"] != "send":
            decide("draft mode is on, so nothing is sent automatically. Save this with create_draft instead "
                   "(set \"mode\": \"send\" in outreach.config.json to allow sending).")
        if inp.get("draftId"):
            decide("sending an existing draft by id can't be checked. Leave drafts for the user to send from Gmail.")
        kind = "follow_up" if (inp.get("replyThreadId") or inp.get("replyToMessageId") or inp.get("threadId")) else "cold"
        verdict = oos.check(ws, cfg, {
            "kind": kind, "to": as_list(inp.get("to")), "cc": as_list(inp.get("cc")), "bcc": as_list(inp.get("bcc")),
            "subject": inp.get("subject") or "", "html": inp.get("htmlBody") or inp.get("body") or "",
            "attachments": inp.get("attachments"),
        })
    except SystemExit:
        raise
    except Exception as e:  # fail closed inside a workspace
        decide(f"the send check failed ({e}); save a draft instead.")
    if verdict["action"] != "send":
        what = "Do not write this email at all" if verdict["action"] == "skip" else "Save it as a draft instead"
        decide(f"{what}: " + "; ".join(verdict["reasons"]))


if __name__ == "__main__":
    main()
