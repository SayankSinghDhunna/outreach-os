#!/usr/bin/env python3
"""Local tracker: serves the dashboard and saves your edits from it into the CSVs.

  python3 scripts/tracker_server.py [workspace] [--open]

Listens on 127.0.0.1 only (this computer), on the port in outreach.config.json (default 8765).
Every page load rebuilds the dashboard from the CSVs, so it always shows the latest data.
"""
import json
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dashboard  # noqa: E402
import oos  # noqa: E402

LOCK = threading.Lock()


def apply(ws, req):
    """req: {kind: lead|dm, name, idx?, action, note?, outcome?, date?, status?}"""
    t = oos.today().isoformat()
    kind, name, action = req.get("kind"), (req.get("name") or "").strip(), req.get("action")
    note = req.get("note") or ""
    if not name or not action:
        raise ValueError("name and action are required")
    lh, L = oos.load(ws, "leads")
    lead = next((l for l in L if l["name"].strip() == name), None)

    if kind == "dm":
        th, T = oos.load(ws, "dms")
        idx = req.get("idx")
        if not isinstance(idx, int) or not (0 <= idx < len(T)) or T[idx]["name"].strip() != name:
            raise ValueError("To-do not found (the CSV changed?). Reload the page.")
        r = T[idx]
        if action == "sent":
            r["done"] = "yes"
            if lead:
                what = r.get("what_to_do", "").strip()
                if what.lower().startswith("first"):
                    lead["status"] = f"DM sent {t}"
                    lead["follow_up_due"] = oos.days(4)
                else:
                    oos.add_note(lead, f"DM sent: {what}")
                lead["last_contact"] = t
                oos.add_note(lead, note)
        elif action == "skip":
            r["done"] = "skipped"
            if lead:
                oos.add_note(lead, "DM skipped" + (f": {note}" if note else ""))
        elif action == "note":
            if not lead:
                raise ValueError("No lead with this name to attach the note to")
            oos.add_note(lead, note)
        else:
            raise ValueError("unknown action")
        oos.save(ws, "dms", th, T)
        if lead:
            oos.save(ws, "leads", lh, L)
        return

    eh, E = oos.load(ws, "emails")
    em = next((e for e in E if e["name"].strip() == name), None)
    row = lead or em
    if row is None:
        raise ValueError("Lead not found (renamed?). Reload the page.")

    if action == "called":
        outcome = (req.get("outcome") or "no answer").strip()
        cb = req.get("date") or ""
        if outcome == "call back" and cb:
            outcome = f"call back {cb}"
        if lead:
            lead["status"] = f"called {t} - {outcome}"
            lead["last_contact"] = t
            lead["follow_up_due"] = cb
            if outcome != "no answer":
                lead["call_priority"] = ""
        oos.add_note(row, note)
    elif action == "status":
        st = (req.get("status") or "").strip()
        if not st:
            raise ValueError("status is empty")
        if lead:
            lead["status"] = st
            if st.startswith(("DM sent", "email sent", "called", "replied")):
                lead["last_contact"] = t
            if req.get("date"):
                lead["follow_up_due"] = req["date"]
            elif st.startswith(("replied", "not interested", "closed", "client", "do not contact")):
                lead["follow_up_due"] = ""
        if em and st.startswith(("replied", "not interested", "closed", "do not contact")):
            em["status"] = "replied" if st.startswith("replied") else oos.DNC if st.startswith(("do not contact", "not interested")) else oos.CLOSED
            em["follow_up_due"] = ""
        if st.startswith("do not contact"):
            addr = (em or {}).get("to_email") or (lead or {}).get("contact", "")
            if "@" in addr:
                oos.suppress(ws, addr.split()[0], "do not contact (set from the tracker)")
        oos.add_note(row, note)
    elif action == "note":
        if not note.strip():
            raise ValueError("note is empty")
        oos.add_note(row, note)
    elif action == "unprioritize":
        if lead:
            lead["call_priority"] = ""
        oos.add_note(row, "removed from priority calls" + (f": {note}" if note else ""))
    else:
        raise ValueError("unknown action")
    if lead:
        oos.save(ws, "leads", lh, L)
    if em:
        oos.save(ws, "emails", eh, E)


def make_handler(ws, port):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def send(self, code, body, ctype="application/json"):
            b = body.encode() if isinstance(body, str) else body
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(b)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            p = self.path.split("?")[0]
            if p == "/api/ping":
                return self.send(200, '{"ok":true}')
            if p not in ("/", "/dashboard.html"):
                return self.send(404, '{"error":"not found"}')
            with LOCK:
                out = dashboard.build(ws)
                with open(out, "rb") as f:
                    html = f.read()
            self.send(200, html, "text/html; charset=utf-8")

        def do_POST(self):
            if self.path != "/api/update":
                return self.send(404, '{"error":"not found"}')
            # only the page this server serves may write (blocks other websites in your browser)
            origin = self.headers.get("Origin", "")
            if origin not in (f"http://127.0.0.1:{port}", f"http://localhost:{port}"):
                return self.send(403, '{"error":"forbidden origin"}')
            try:
                n = int(self.headers.get("Content-Length", "0"))
                req = json.loads(self.rfile.read(n) or b"{}")
                with LOCK:
                    apply(ws, req)
                self.send(200, '{"ok":true}')
            except Exception as e:  # report to the page
                self.send(400, json.dumps({"error": str(e)}))
    return H


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    ws = os.path.abspath(args[0]) if args else oos.find_workspace()
    if not ws:
        sys.exit("No Outreach OS workspace found. Run /outreach-os:setup first.")
    cfg = oos.load_config(ws)
    port = int(os.environ.get("OUTREACH_OS_PORT") or cfg.get("tracker", {}).get("port", 8765))
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(ws, port))
    url = f"http://127.0.0.1:{port}"
    print(f"Outreach OS tracker running at {url}  (Ctrl+C to stop)")
    if "--open" in sys.argv:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
