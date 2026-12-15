import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
sys.path.insert(0, os.path.join(ROOT, "examples"))
os.environ["OUTREACH_OS_TODAY"] = "2026-12-11"

import dashboard  # noqa: E402
import make_sample  # noqa: E402
import oos  # noqa: E402
import tracker_server  # noqa: E402

CFG = {
    "you": {"name": "Test Sender", "business": "Test Co", "website": "https://testco.example", "what_you_do": "x"},
    "targets": [{"segment": "Bakeries in Testville", "where_to_look": "maps", "angle": "no ordering", "size_check": False}],
    "signature": {"sign_off": "Thanks,", "name": "Test Sender", "link_text": "testco.example", "link_url": "https://testco.example"},
    "rules": {"never_mention": ["OldBrand"]},
    "limits": {"cold_emails_per_day": 3},
}


def good_html(cfg, body="I saw your menu is only a photo, so phone orders pile up at lunch. I could set up a simple order page. "
                         "Happy to build a free 1-minute demo on your own site. Would that be useful?"):
    return f"<p>{body}</p><p>{cfg['opt_out_line']}</p>{oos.signature_html(cfg)}"


class Base(unittest.TestCase):
    def setUp(self):
        self.ws = tempfile.mkdtemp()
        with open(os.path.join(self.ws, oos.CONFIG_NAME), "w") as f:
            json.dump(CFG, f)
        oos.ensure_files(self.ws)
        self.cfg = oos.load_config(self.ws)

    def tearDown(self):
        shutil.rmtree(self.ws)

    def set_mode(self, mode):
        c = dict(CFG, mode=mode)
        with open(os.path.join(self.ws, oos.CONFIG_NAME), "w") as f:
            json.dump(c, f)
        self.cfg = oos.load_config(self.ws)

    def cold(self, to="hello@bakery.example", **kw):
        msg = {"kind": "cold", "to": to, "subject": "Online orders at Crumb", "html": good_html(self.cfg)}
        msg.update(kw)
        return oos.check(self.ws, self.cfg, msg)

    def log_sent(self, to="hello@bakery.example", name="Crumb Bakery"):
        oos.log_email(self.ws, self.cfg, {"kind": "cold", "status": "sent", "to": to, "name": name, "subject": "s"})


class TestConfig(Base):
    def test_defaults_are_safe(self):
        d = oos.defaults()
        self.assertEqual(d["mode"], "draft")
        self.assertEqual(d["limits"]["follow_ups"], 2)
        self.assertIn("—", d["rules"]["banned_characters"])
        self.assertTrue(d["rules"]["never_guess_emails"])

    def test_template_config_has_problems_until_filled(self):
        shutil.copy(oos.TEMPLATE_CONFIG, os.path.join(self.ws, oos.CONFIG_NAME))
        probs = oos.config_problems(oos.load_config(self.ws))
        self.assertTrue(any("signature.name" in p for p in probs))
        self.assertEqual(oos.config_problems(self.cfg), [])

    def test_unknown_mode_falls_back_to_draft(self):
        self.set_mode("yolo")
        self.assertEqual(self.cfg["mode"], "draft")


class TestCheck(Base):
    def test_draft_mode_never_sends(self):
        v = self.cold()
        self.assertEqual(v["action"], "draft")
        self.assertIn("draft mode", v["reasons"][0])

    def test_clean_email_sends_in_send_mode(self):
        self.set_mode("send")
        v = self.cold()
        self.assertEqual(v["action"], "send", v)

    def test_one_cold_email_per_address(self):
        self.set_mode("send")
        self.log_sent()
        v = self.cold()
        self.assertEqual(v["action"], "skip")
        self.assertIn("already emailed", " ".join(v["blocks"]))

    def test_daily_cap(self):
        self.set_mode("send")
        for i in range(3):
            self.log_sent(f"a{i}@shop{i}.example", f"Shop {i}")
        self.assertEqual(self.cold()["action"], "skip")

    def test_do_not_contact_and_domain(self):
        oos.suppress(self.ws, "bakery.example", "asked to stop")
        v = self.cold(to="owner@bakery.example")
        self.assertEqual(v["action"], "skip")
        self.assertIn("do-not-contact", v["blocks"][0])

    def test_free_mail_domain_not_blocked_by_one_address(self):
        oos.suppress(self.ws, "someone@gmail.com", "bounced")
        self.set_mode("send")
        self.assertEqual(self.cold(to="other@gmail.com")["action"], "send")

    def test_one_recipient_no_cc(self):
        self.assertEqual(self.cold(to=["a@x.example", "b@x.example"])["action"], "skip")
        self.assertEqual(self.cold(cc=["c@x.example"])["action"], "skip")

    def test_style_problems_force_draft(self):
        self.set_mode("send")
        cases = {
            "em dash": good_html(self.cfg, "Your menu is a photo — orders pile up. I can fix it. Want a demo?"),
            "placeholder": good_html(self.cfg, "Hi [First Name], your menu is a photo. I can fix it. Want a demo?"),
            "bare url": good_html(self.cfg, "See https://foo.example for ideas. I can fix it. Want a demo?"),
            "phrase": good_html(self.cfg, "I hope this email finds you well. I can fix your menu. Want a demo?"),
            "never_mention": good_html(self.cfg, "I run OldBrand. I can fix your menu. Want a demo?"),
        }
        for label, h in cases.items():
            with self.subTest(label):
                v = self.cold(to=f"{label.replace(' ', '')}@x.example", html=h)
                self.assertEqual(v["action"], "draft", v)

    def test_missing_opt_out_and_signature(self):
        self.set_mode("send")
        v = self.cold(html="<p>Your menu is a photo. I can fix it. Want a demo?</p>")
        self.assertEqual(v["action"], "draft")
        joined = " ".join(v["problems"])
        self.assertIn("opt-out", joined)
        self.assertIn("signature", joined)

    def test_follow_up_rules(self):
        self.set_mode("send")
        fu = {"kind": "follow_up", "to": "hello@bakery.example", "subject": "", "html": good_html(self.cfg, "One more idea: a free demo. Want it?")}
        self.assertEqual(oos.check(self.ws, self.cfg, fu)["action"], "skip")  # nothing sent yet
        self.log_sent()
        self.assertIn("not due", " ".join(oos.check(self.ws, self.cfg, fu)["blocks"]))
        os.environ["OUTREACH_OS_TODAY"] = "2026-12-15"
        try:
            self.assertEqual(oos.check(self.ws, self.cfg, fu)["action"], "send")
            oos.log_email(self.ws, self.cfg, {"kind": "follow_up", "status": "sent", "to": "hello@bakery.example"})
            os.environ["OUTREACH_OS_TODAY"] = "2026-12-21"
            self.assertEqual(oos.check(self.ws, self.cfg, fu)["action"], "send")
            oos.log_email(self.ws, self.cfg, {"kind": "follow_up", "status": "sent", "to": "hello@bakery.example"})
            v = oos.check(self.ws, self.cfg, fu)
            self.assertEqual(v["action"], "skip")  # 2 follow-ups max, then closed
            _, rows = oos.load(self.ws, "emails")
            self.assertEqual(rows[0]["status"], oos.CLOSED)
        finally:
            os.environ["OUTREACH_OS_TODAY"] = "2026-12-11"

    def test_never_auto_reply_to_someone_who_replied(self):
        self.set_mode("send")
        self.log_sent()
        oos.update(self.ws, self.cfg, {"to": "hello@bakery.example", "status": "replied", "reply": "Tell me more"})
        fu = {"kind": "follow_up", "to": "hello@bakery.example", "html": good_html(self.cfg)}
        self.assertEqual(oos.check(self.ws, self.cfg, fu)["action"], "skip")
        reply = {"kind": "reply", "to": "hello@bakery.example", "html": good_html(self.cfg)}
        self.assertEqual(oos.check(self.ws, self.cfg, reply)["action"], "draft")

    def test_bounce_suppresses_forever(self):
        self.log_sent()
        oos.update(self.ws, self.cfg, {"to": "hello@bakery.example", "status": "bounced"})
        self.assertTrue(oos.suppressed(self.ws, "hello@bakery.example"))
        self.assertEqual(oos.due(self.ws, self.cfg)["follow_ups_due"], [])


class TestLeads(Base):
    def test_duplicates(self):
        self.assertTrue(oos.add_lead(self.ws, self.cfg, {"name": "Crumb Bakery", "contact": "hello@crumb.example", "link": "https://crumb.example"})["ok"])
        self.assertFalse(oos.add_lead(self.ws, self.cfg, {"name": "crumb bakery"})["ok"])
        self.assertFalse(oos.add_lead(self.ws, self.cfg, {"name": "Crumb Two", "link": "https://www.crumb.example/menu"})["ok"])
        self.assertTrue(oos.add_lead(self.ws, self.cfg, {"name": "Other", "link": "https://instagram.com/other"})["ok"])
        self.assertTrue(oos.add_lead(self.ws, self.cfg, {"name": "Another", "link": "https://instagram.com/another"})["ok"])

    def test_suppressed_lead_refused(self):
        oos.suppress(self.ws, "nope.example", "do not contact")
        self.assertFalse(oos.add_lead(self.ws, self.cfg, {"name": "Nope Co", "contact": "hi@nope.example"})["ok"])

    def test_log_email_updates_lead(self):
        oos.add_lead(self.ws, self.cfg, {"name": "Crumb Bakery", "contact": "hello@bakery.example", "channel": "email"})
        self.log_sent()
        _, leads = oos.load(self.ws, "leads")
        self.assertTrue(leads[0]["status"].startswith("email sent"))
        self.assertEqual(leads[0]["follow_up_due"], "2026-12-15")

    def test_draft_then_sync_sent(self):
        oos.log_email(self.ws, self.cfg, {"kind": "cold", "status": "draft", "to": "x@y.example", "name": "Y"})
        self.assertEqual(len(oos.due(self.ws, self.cfg)["drafts_to_sync"]), 1)
        oos.update(self.ws, self.cfg, {"to": "x@y.example", "status": "sent", "date": "2026-12-11"})
        d = oos.due(self.ws, self.cfg)
        self.assertEqual(d["drafts_to_sync"], [])
        self.assertEqual(len(d["check_replies"]), 1)

    def test_add_dm(self):
        self.assertTrue(oos.add_dm(self.ws, {"name": "Gym", "message_to_send": "Hi\n- T"})["ok"])
        self.assertFalse(oos.add_dm(self.ws, {"name": "Gym", "message_to_send": "Hi again"})["ok"])


class TestSendGuard(Base):
    def run_hook(self, tool_input, cwd=None, tool="mcp__gmail__send_message", home=None):
        ev = {"tool_name": tool, "tool_input": tool_input, "cwd": cwd or self.ws}
        env = dict(os.environ, HOME=tempfile.gettempdir())
        env.pop("OUTREACH_OS_HOME", None)
        if home:
            env["OUTREACH_OS_HOME"] = home
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "send_guard.py")], input=json.dumps(ev),
                           capture_output=True, text=True, env=env)
        return json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"] if r.stdout.strip() else "allow"

    def msg(self, **kw):
        m = {"to": ["hello@bakery.example"], "subject": "Online orders at Crumb", "htmlBody": good_html(self.cfg)}
        m.update(kw)
        return m

    def test_denies_in_draft_mode(self):
        self.assertEqual(self.run_hook(self.msg()), "deny")

    def test_allows_clean_send_in_send_mode(self):
        self.set_mode("send")
        self.assertEqual(self.run_hook(self.msg()), "allow")

    def test_denies_dirty_or_duplicate_in_send_mode(self):
        self.set_mode("send")
        self.assertEqual(self.run_hook(self.msg(htmlBody="<p>Hi — there</p>")), "deny")
        self.log_sent()
        self.assertEqual(self.run_hook(self.msg()), "deny")
        self.assertEqual(self.run_hook({"draftId": "r123"}), "deny")

    def test_reply_in_thread_after_reply_denied(self):
        self.set_mode("send")
        self.log_sent()
        oos.update(self.ws, self.cfg, {"to": "hello@bakery.example", "status": "replied"})
        self.assertEqual(self.run_hook(self.msg(replyThreadId="t1")), "deny")

    def test_ignores_other_folders_and_non_email_tools(self):
        outside = tempfile.mkdtemp()
        try:
            self.assertEqual(self.run_hook(self.msg(), cwd=outside), "allow")
        finally:
            shutil.rmtree(outside)
        self.assertEqual(self.run_hook({"channel": "C1", "text": "hi"}, tool="mcp__slack__send_message"), "allow")

    def test_guards_known_prospects_from_any_folder(self):
        oos.add_lead(self.ws, self.cfg, {"name": "Crumb", "contact": "hello@bakery.example"})
        outside = tempfile.mkdtemp()
        try:
            self.assertEqual(self.run_hook(self.msg(), cwd=outside, home=self.ws), "deny")  # draft mode
            self.assertEqual(self.run_hook(self.msg(to=["mum@family.example"]), cwd=outside, home=self.ws), "allow")
        finally:
            shutil.rmtree(outside)


class TestTrackerAndDashboard(Base):
    def test_sample_builds_and_has_no_real_domains(self):
        ws = make_sample.build(os.path.join(self.ws, "sample"))
        _, leads = oos.load(ws, "leads")
        _, emails = oos.load(ws, "emails")
        self.assertGreater(len(leads), 30)
        for e in emails:
            self.assertTrue(e["to_email"].endswith(".example"), e["to_email"])
        for l in leads:
            if l["channel"] == "phone / walk-in":
                self.assertIn("555-01", l["contact"])
        with open(dashboard.build(ws), encoding="utf-8") as f:
            html = f.read()
        self.assertIn("Outreach", html)
        self.assertNotIn("fonts.googleapis", html)
        self.assertNotIn("</script><", html.split("const DATA")[1][:200])

    def test_dashboard_builds_from_sample(self):
        ws = make_sample.build(os.path.join(self.ws, "sample"))
        with open(dashboard.build(ws), encoding="utf-8") as f:
            html = f.read()
        data = json.loads(html.split("const DATA = ", 1)[1].split(";\nconst CFG", 1)[0])
        self.assertEqual(len(data["leads"]), len(oos.load(ws, "leads")[1]))
        self.assertEqual(data["cfg"]["business"], "Rivera Studio")
        self.assertEqual(data["cfg"]["mode"], "draft")
        for page in ("dashboard", "reply", "followups", "calls", "contacts", "emails", "batches", "writing"):
            self.assertIn(f"V.{page} =", html)
        for needle in ("Blur names", "Open Gmail", "Refresh", "Read-only copy"):
            self.assertIn(needle, html)
        self.assertNotRegex(html, r"https?://(?!mail\.google\.com|www\.w3\.org)[a-z0-9.-]+\.(com|net|org|io)/[^\"']*\.(js|css|woff2?)")

    def test_tracker_dm_sent_and_do_not_contact(self):
        ws = make_sample.build(os.path.join(self.ws, "sample"))
        _, dms = oos.load(ws, "dms")
        idx = next(i for i, r in enumerate(dms) if r["name"] == "Ironbark Gym")
        tracker_server.apply(ws, {"kind": "dm", "idx": idx, "name": "Ironbark Gym", "action": "sent"})
        _, leads = oos.load(ws, "leads")
        self.assertTrue(next(l for l in leads if l["name"] == "Ironbark Gym")["status"].startswith("DM sent"))
        tracker_server.apply(ws, {"kind": "lead", "name": "Bluebell Vets", "action": "status", "status": "do not contact"})
        self.assertTrue(oos.suppressed(ws, "care@bluebellvets.example"))
        tracker_server.apply(ws, {"kind": "lead", "name": "Maple Row Salon", "action": "called", "outcome": "interested", "note": "wants a demo"})
        _, leads = oos.load(ws, "leads")
        row = next(l for l in leads if l["name"] == "Maple Row Salon")
        self.assertIn("interested", row["status"])
        self.assertIn("wants a demo", row["notes"])


if __name__ == "__main__":
    unittest.main()
