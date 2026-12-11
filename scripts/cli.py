#!/usr/bin/env python3
"""Outreach OS command line. Claude calls these during the daily run; you can too.

  init [path] [--sample]     make a workspace (config + empty CSVs, or the made-up sample)
  where                      print the workspace folder
  status [--json]            counts, mode, caps left, config problems
  due                        JSON plan for today: drafts to sync, replies to check, follow-ups due
  check                      JSON in -> may this email be sent, drafted, or not written at all?
  add-lead                   JSON in -> add one lead (refuses duplicates and do-not-contact)
  add-dm                     JSON in -> queue a DM for you to send by hand
  log-email                  JSON in -> record a cold email or follow-up after Gmail accepted it
  update                     JSON in -> mark sent / replied / bounced / do not contact / closed
  suppress <email|domain>    add to the do-not-contact list
  signature                  print the HTML signature to end every email with
  dashboard                  rebuild dashboard.html
  tracker [--no-open]        start the local tracker (edit from the dashboard)
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oos  # noqa: E402


def out(obj):
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def stdin_json():
    raw = sys.stdin.read()
    try:
        return json.loads(raw or "{}")
    except json.JSONDecodeError as e:
        sys.exit(f"expected JSON on stdin: {e}")


def need_ws():
    ws = oos.find_workspace()
    if not ws:
        sys.exit("No Outreach OS workspace found. Run /outreach-os:setup (or: cli.py init ~/outreach).")
    return ws


def cmd_init(a):
    ws = os.path.abspath(os.path.expanduser(a.path or "~/outreach"))
    os.makedirs(ws, exist_ok=True)
    cfg_path = os.path.join(ws, oos.CONFIG_NAME)
    if a.sample:
        sys.path.insert(0, os.path.join(oos.PLUGIN_ROOT, "examples"))
        import make_sample
        make_sample.build(ws)
        msg = "sample workspace (made-up businesses)"
    else:
        if not os.path.exists(cfg_path):
            shutil.copy(oos.TEMPLATE_CONFIG, cfg_path)
        oos.ensure_files(ws)
        msg = "workspace"
    oos.remember_workspace(ws)
    import dashboard
    dashboard.build(ws)
    out({"ok": True, "workspace": ws, "config": cfg_path, "made": msg,
         "next": "Fill in outreach.config.json (or let /outreach-os:setup ask you), then run /outreach-os:run."})


def cmd_status(a):
    ws = need_ws()
    cfg = oos.load_config(ws)
    _, leads = oos.load(ws, "leads")
    _, emails = oos.load(ws, "emails")
    d = oos.due(ws, cfg)
    by = {}
    for e in emails:
        by[oos.norm(e.get("status")) or "empty"] = by.get(oos.norm(e.get("status")) or "empty", 0) + 1
    s = {"workspace": ws, "mode": cfg["mode"], "leads": len(leads), "emails": len(emails), "email_status": by,
         "follow_ups_due": len(d["follow_ups_due"]), "drafts_waiting": len(d["drafts_to_sync"]),
         "dms_due": d["dms_due"], "calls_waiting": d["calls_waiting"],
         "cold_emails_left_today": d["cold_emails_left_today"], "config_problems": d["config_problems"]}
    if a.json:
        return out(s)
    print(f"Outreach OS  ·  {ws}")
    print(f"Mode: {'AUTO-SEND' if cfg['mode'] == 'send' else 'draft (emails land in Gmail drafts)'}")
    print(f"{len(leads)} leads · {len(emails)} emails · " + ", ".join(f"{v} {k}" for k, v in sorted(by.items())))
    print(f"Today: {s['follow_ups_due']} follow-ups due · {s['drafts_waiting']} drafts waiting for you · "
          f"{s['dms_due']} DMs due · {s['calls_waiting']} calls waiting · {s['cold_emails_left_today']} cold emails left")
    for p in d["config_problems"]:
        print(f"  ! {p}")


def cmd_check(a):
    ws = need_ws()
    out(oos.check(ws, oos.load_config(ws), stdin_json()))


def cmd_add_lead(a):
    ws = need_ws()
    data = stdin_json()
    items = data if isinstance(data, list) else [data]
    cfg = oos.load_config(ws)
    res = []
    for item in items:
        try:
            res.append({"name": item.get("name"), **oos.add_lead(ws, cfg, item)})
        except ValueError as e:
            res.append({"name": item.get("name"), "ok": False, "error": str(e)})
    out(res if isinstance(data, list) else res[0])


def _simple(fn):
    def run(a):
        ws = need_ws()
        try:
            out(fn(ws, oos.load_config(ws), stdin_json()))
        except ValueError as e:
            out({"ok": False, "error": str(e)})
            sys.exit(1)
    return run


def cmd_suppress(a):
    ws = need_ws()
    oos.suppress(ws, a.value, a.reason)
    out({"ok": True, "suppressed": a.value.lower()})


def cmd_dashboard(a):
    import dashboard
    ws = need_ws()
    print(dashboard.build(ws))


def cmd_tracker(a):
    ws = need_ws()
    cmd = [sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tracker_server.py"), ws]
    if not a.no_open:
        cmd.append("--open")
    subprocess.run(cmd)


def main():
    p = argparse.ArgumentParser(prog="outreach-os", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("init"); s.add_argument("path", nargs="?"); s.add_argument("--sample", action="store_true"); s.set_defaults(f=cmd_init)
    sub.add_parser("where").set_defaults(f=lambda a: print(need_ws()))
    s = sub.add_parser("status"); s.add_argument("--json", action="store_true"); s.set_defaults(f=cmd_status)
    sub.add_parser("due").set_defaults(f=lambda a: out(oos.due(need_ws(), oos.load_config(need_ws()))))
    sub.add_parser("check").set_defaults(f=cmd_check)
    sub.add_parser("add-lead").set_defaults(f=cmd_add_lead)
    sub.add_parser("add-dm").set_defaults(f=lambda a: out(oos.add_dm(need_ws(), stdin_json())))
    sub.add_parser("log-email").set_defaults(f=_simple(oos.log_email))
    sub.add_parser("update").set_defaults(f=_simple(oos.update))
    s = sub.add_parser("suppress"); s.add_argument("value"); s.add_argument("--reason", default="do not contact"); s.set_defaults(f=cmd_suppress)
    sub.add_parser("signature").set_defaults(f=lambda a: print(oos.signature_html(oos.load_config(need_ws()))))
    sub.add_parser("dashboard").set_defaults(f=cmd_dashboard)
    s = sub.add_parser("tracker"); s.add_argument("--no-open", action="store_true"); s.set_defaults(f=cmd_tracker)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
