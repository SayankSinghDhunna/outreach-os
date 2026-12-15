#!/usr/bin/env python3
"""Make a sample workspace full of MADE-UP businesses, so the dashboard looks alive on first run.

  python3 examples/make_sample.py [folder]     (default: examples/sample-workspace)

Every name, address and number here is invented. Domains end in .example (reserved, never real),
phone numbers use the 555-01xx range set aside for fiction, and social handles are plain text.
Dates are relative to today, so the sample always has something due.
"""
import json
import os
import shutil
import sys
from datetime import timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import oos  # noqa: E402

CONFIG = {
    "you": {"name": "Alex Rivera", "business": "Rivera Studio", "website": "https://riverastudio.example",
            "what_you_do": "I set up websites, online booking and simple automations for local businesses, and cut short clips for creators."},
    "offer": {"services": ["Website with online booking", "Booking reminders by text and email", "Short clips from long videos"],
              "free_offer": "a 1-minute demo built on their own site, or 3 free sample clips",
              "proof": "A dental clinic I work with cut no-shows by about a third with booking reminders."},
    "targets": [
        {"segment": "Clinics, salons, gyms and studios in Austin with 30+ Google reviews",
         "where_to_look": "Google Maps, their own websites",
         "angle": "No online booking or no reminders -> booking page + reminders", "size_check": False},
        {"segment": "Law and accounting firms in Austin", "where_to_look": "Firm websites, Google Maps",
         "angle": "How they track client work and deadlines -> one tracker with automatic reminders", "size_check": True},
        {"segment": "YouTube creators and podcasters with 10k-200k subscribers who sell a course or coaching",
         "where_to_look": "YouTube, the email in their channel's About page",
         "angle": "Strong long videos, weak Shorts -> clips", "size_check": False},
    ],
    "signature": {"sign_off": "Thanks,", "name": "Alex Rivera", "link_text": "riverastudio.example",
                  "link_url": "https://riverastudio.example", "postal_address": ""},
    "mode": "draft",
    "size_check": {"enabled": True},
}

# name, type, category, channel, contact, fit, pitch
LEADS = [
    ("Brightside Dental Studio", "local business", "dental clinic", "email", "hello@brightside-dental.example", 5, "Books by phone only; 140 reviews mention long hold times"),
    ("Juniper & Sage Law", "local business", "law firm", "email", "office@juniperandsage.example", 4, "Three partners, family law; deadlines tracked in a shared sheet"),
    ("Ledgerline Accounting", "local business", "accounting firm", "email", "team@ledgerline.example", 5, "Tax season backlog; clients email documents one by one"),
    ("Northwind Physio", "local business", "clinic", "email", "frontdesk@northwind-physio.example", 4, "Booking form emails the front desk; no reminders"),
    ("Bluebell Vets", "local business", "vet clinic", "email", "care@bluebellvets.example", 4, "Vaccination reminders sent by hand"),
    ("Harbor & Pine Realty", "local business", "real estate", "email", "hi@harborandpine.example", 3, "Listings page not updated in weeks"),
    ("Oakhurst Chiropractic", "local business", "clinic", "email", "visit@oakhurst-chiro.example", 4, "New-patient form is a PDF download"),
    ("Summit Tax Partners", "local business", "accounting firm", "email", "info@summittax.example", 4, "Two offices; no client portal"),
    ("Riverstone Family Law", "local business", "law firm", "email", "contact@riverstonelaw.example", 3, "Blog last updated two years ago"),
    ("Cobalt Climbing Gym", "local business", "gym", "email", "crew@cobaltclimbing.example", 4, "Class booking through DMs"),
    ("Little Lantern Montessori", "local business", "school", "email", "admissions@littlelantern.example", 3, "Tour requests by phone only"),
    ("Fernwood Pediatrics", "local business", "clinic", "email", "office@fernwoodpeds.example", 5, "Same-day slots announced on a static page"),
    ("Priya Codes", "creator", "coding coach", "email", "collab@priyacodes.example", 5, "120k subs, long tutorials do well, Shorts get under 2k views"),
    ("The Frugal Founder Podcast", "creator", "podcast", "email", "show@frugalfounder.example", 4, "Weekly 60-min episodes, no clips at all"),
    ("Money with Maya", "creator", "finance", "email", "maya@moneywithmaya.example", 5, "Sells a budgeting course; Shorts posted twice a month"),
    ("Desk to Dawn Podcast", "creator", "podcast", "email", "hello@desktodawn.example", 3, "Video podcast, 40k subs"),
    ("Kai Explains Science", "creator", "education", "email", "kai@kaiexplains.example", 4, "Explainers with strong 30-second moments"),
    ("Startup Stories with Lena", "creator", "podcast", "email", "lena@startupstories.example", 4, "Founder interviews, guest clips never posted"),
    ("Greenleaf Pilates", "local business", "studio", "email", "studio@greenleafpilates.example", 3, "Waitlist kept in a notebook"),
    ("Ember & Oak Barbers", "local business", "salon", "email", "book@emberandoak.example", 3, "Walk-ins only; queue on a whiteboard"),
    ("Wildflower Wellness", "local business", "clinic", "email", "hello@wildflowerwellness.example", 3, "Two booking systems that disagree"),
    ("Ironbark Gym", "local business", "gym", "DM", "@ironbark_gym_sample", 4, "Class times only in Instagram stories"),
    ("Tidewater Yoga", "local business", "studio", "DM", "@tidewater_yoga_sample", 3, "Booking link in bio is broken"),
    ("Quillfeather Bookshop", "local business", "shop", "DM", "@quillfeather_books_sample", 2, "Events posted, no sign-up"),
    ("Sam Lifts", "creator", "fitness coach", "DM", "@samlifts_sample", 4, "Coaching offer, no clips from his long videos"),
    ("Chef Theo at Home", "creator", "food", "DM", "@cheftheo_sample", 3, "Long recipe videos, Reels inconsistent"),
    ("Ruth the Resume Coach", "creator", "career", "DM", "@ruthresumes_sample", 4, "Sells reviews; comment-to-DM would fit"),
    ("Plant Based Pablo", "creator", "food", "DM", "@plantbasedpablo_sample", 2, "Small but fast-growing"),
    ("Copper Kettle Café", "local business", "cafe", "phone / walk-in", "+1 512-555-0114", 3, "Menu is a photo; no online ordering"),
    ("Maple Row Salon", "local business", "salon", "phone / walk-in", "+1 512-555-0121", 4, "Phone bookings only, busy weekends"),
    ("Saffron Street Kitchen", "local business", "restaurant", "phone / walk-in", "+1 512-555-0133", 3, "No website, 300 Google reviews"),
    ("Pebble Lane Florist", "local business", "shop", "phone / walk-in", "+1 512-555-0142", 2, "Orders by phone, no delivery slots"),
    ("Marigold Bakehouse", "local business", "bakery", "phone / walk-in", "+1 512-555-0156", 3, "Pre-orders by phone"),
    ("Golden Crust Pizza Co.", "local business", "restaurant", "phone / walk-in", "+1 512-555-0161", 3, "No online menu"),
    ("Silverline Dental Care", "local business", "dental clinic", "phone / walk-in", "+1 512-555-0167", 5, "Website has no booking at all"),
    ("Hearth & Hound Grooming", "local business", "pet care", "phone / walk-in", "+1 512-555-0172", 4, "Fully booked by phone, no reminders"),
    ("Lakeside Family Clinic", "local business", "clinic", "phone / walk-in", "+1 512-555-0178", 5, "Phone line busy all morning"),
    ("Thistle Tea Room", "local business", "cafe", "phone / walk-in", "+1 512-555-0183", 2, "No website"),
    ("Bramble Kids Dentistry", "local business", "dental clinic", "phone / walk-in", "+1 512-555-0188", 4, "Recall reminders by post"),
    ("Arrowhead CPA Group", "local business", "accounting firm", "phone / walk-in", "+1 512-555-0191", 4, "Four partners, form goes to a shared inbox"),
    ("Kestrel Martial Arts", "local business", "gym", "phone / walk-in", "+1 512-555-0194", 3, "Trial classes booked by phone"),
    ("Cedar & Stone Builders", "local business", "trades", "phone / walk-in", "+1 512-555-0197", 2, "Quote requests by phone only"),
    ("Velvet Fern Nails", "local business", "salon", "phone / walk-in", "+1 512-555-0102", 3, "Instagram busy, no booking link"),
    ("Harvest Table Bistro", "local business", "restaurant", "email", "hello@harvesttable.example", 4, "Menu is a PDF; no online ordering"),
    ("Northside Smiles Dental", "local business", "dental clinic", "email", "front@northsidesmiles.example", 5, "Online form, but no confirmation or reminders"),
    ("Lumen Physical Therapy", "local business", "clinic", "email", "care@lumenpt.example", 4, "Two locations, booking by phone only"),
    ("Coach Nadia Talks Money", "creator", "finance", "email", "team@coachnadia.example", 4, "80k subs, sells a course, no Shorts"),
    ("Brick & Ledger CPAs", "local business", "accounting firm", "email", "office@brickledger.example", 4, "Three partners; document requests go by email"),
    ("Moonbeam Music School", "local business", "school", "phone / walk-in", "+1 512-555-0107", 3, "Trial lessons booked by phone"),
]

# email history: name, days ago written, status, follow_ups, reply, extra note
EMAILS = [
    ("Brightside Dental Studio", 13, "replied", 1, "Interested. Asked for the demo on their site next week.", ""),
    ("Priya Codes", 12, "replied", 0, "Loved the sample clips, wants a call Thursday.", ""),
    ("Ledgerline Accounting", 12, "replied", 1, "Busy until January, asked to reconnect then.", ""),
    ("Juniper & Sage Law", 11, "sent", 1, "", "size: 3 partners, 9 years, 64 reviews"),
    ("Northwind Physio", 11, "closed - no reply", 2, "", ""),
    ("Harbor & Pine Realty", 10, "bounced", 0, "", "bounced: mailbox full"),
    ("Money with Maya", 9, "replied", 0, "Asked for pricing for 8 clips a month.", ""),
    ("Bluebell Vets", 8, "sent", 1, "", ""),
    ("Oakhurst Chiropractic", 8, "do not contact", 0, "", "asked not to be emailed again"),
    ("Summit Tax Partners", 7, "sent", 0, "", "size: 2 offices, 12 staff"),
    ("The Frugal Founder Podcast", 6, "sent", 0, "", ""),
    ("Riverstone Family Law", 4, "sent", 0, "", "size: 2 partners, 41 reviews"),
    ("Cobalt Climbing Gym", 4, "sent", 0, "", ""),
    ("Kai Explains Science", 4, "replied", 0, "Not now, maybe in spring.", ""),
    ("Fernwood Pediatrics", 3, "sent", 0, "", ""),
    ("Desk to Dawn Podcast", 2, "sent", 0, "", ""),
    ("Little Lantern Montessori", 1, "sent", 0, "", ""),
    ("Startup Stories with Lena", 1, "sent", 0, "", ""),
    ("Greenleaf Pilates", 0, "draft", 0, "", "held as a draft: check the first name"),
    ("Ember & Oak Barbers", 0, "draft", 0, "", ""),
]
SUBJECTS = {
    "dental clinic": "Online booking for {short}", "clinic": "Fewer phone calls at {short}", "vet clinic": "Vaccination reminders at {short}",
    "law firm": "Tracking client deadlines at {short}", "accounting firm": "Tax season documents at {short}",
    "real estate": "Your listings page", "gym": "Class booking at {short}", "school": "Tour requests at {short}",
    "studio": "Your waitlist", "salon": "Bookings at {short}",
}

DMS = [
    (0, "Ironbark Gym", "Instagram", "@ironbark_gym_sample", "First DM",
     "Hi! Your class times only live in stories, so they vanish after a day. I could add a simple booking page you can link in your bio, and I'd set up a free demo first. Want me to send it?\n- Alex"),
    (0, "Sam Lifts", "Instagram", "@samlifts_sample", "First DM",
     "Your long training videos are great, but there are no short clips from them. I made 3 sample clips from last week's video, happy to send them over. Interested?\n- Alex"),
    (-1, "Ruth the Resume Coach", "Instagram", "@ruthresumes_sample", "Follow-up 1",
     "Quick idea after my last note: people commenting \"review\" on your posts could get your booking link by DM automatically. Want a 1-minute demo?\n- Alex"),
    (2, "Tidewater Yoga", "Instagram", "@tidewater_yoga_sample", "First DM",
     "Heads up, the booking link in your bio goes to an error page. I can fix it and add class reminders if you like.\n- Alex"),
    (4, "Chef Theo at Home", "Instagram", "@cheftheo_sample", "First DM",
     "Your recipe videos have great 20-second moments that would work as Reels. Want 3 free sample clips?\n- Alex"),
    (-3, "Quillfeather Bookshop", "Instagram", "@quillfeather_books_sample", "First DM", "Done last week.", "yes"),
]

PRIORITY = {
    "Silverline Dental Care": (1, "Website has no booking at all and 200+ reviews. Ask who handles the phones in the morning."),
    "Lakeside Family Clinic": (2, "Phone line busy every morning. Offer a booking page + text reminders demo."),
    "Arrowhead CPA Group": (3, "Four partners. Ask how they chase client documents before deadlines."),
}


def build(ws=None):
    ws = os.path.abspath(ws or os.path.join(HERE, "sample-workspace"))
    os.makedirs(ws, exist_ok=True)
    with open(os.path.join(ws, oos.CONFIG_NAME), "w", encoding="utf-8") as f:
        json.dump(CONFIG, f, indent=2, ensure_ascii=False)
        f.write("\n")
    t = oos.today()
    iso = lambda n: (t - timedelta(days=n)).isoformat()  # n days ago
    gaps = [4, 10]
    emails, by_name = [], {}
    for name, ago, status, fups, reply, note in EMAILS:
        lead = next(l for l in LEADS if l[0] == name)
        w = name.split(" ")
        short = " ".join(w[:3]) if len(w) > 2 and w[1] == "&" else " ".join(w[:2]) if w[0] in ("Little", "The") else w[0]
        subject = SUBJECTS.get(lead[2], "Short clips from your videos" if lead[1] == "creator" else "A small idea for {short}").format(short=short)
        row = {h: "" for h in oos.HEADERS["emails"]}
        row.update(date_drafted=iso(ago), name=name, type=lead[1], to_email=lead[4], subject=subject,
                   offer="clips" if lead[1] == "creator" else "booking + reminders", status=status,
                   follow_ups=str(fups), reply=reply)
        if status != "draft":
            row["sent_on"] = iso(ago)
            row["thread_id"] = f"sample-thread-{len(emails) + 1:03d}"
            notes = [f"{iso(ago - gaps[i])}: follow-up {i + 1} sent" for i in range(fups)]
            if note:
                notes.insert(0, f"{iso(ago)}: {note}")
            row["notes"] = "; ".join(notes)
            if status == "sent":
                due_ago = ago - gaps[min(fups, 1)]
                row["follow_up_due"] = iso(due_ago)
        else:
            row["notes"] = f"{iso(ago)}: {note}" if note else ""
        emails.append(row)
        by_name[name] = row

    leads = []
    for i, (name, typ, cat, ch, contact, fit, pitch) in enumerate(LEADS):
        row = {h: "" for h in oos.HEADERS["leads"]}
        site = contact.split("@")[1] if "@" in contact else ""
        row.update(added_on=iso(14 - i // 4), name=name, type=typ, category=cat, contact=contact,
                   link=f"https://{site}" if site else "", offer="clips" if typ == "creator" else "booking + reminders",
                   channel=ch, status="new", fit_1to5=str(fit), pitch_angle=pitch)
        e = by_name.get(name)
        if e:
            st = e["status"]
            reply_day = (t - timedelta(days=max(0, next(x[1] for x in EMAILS if x[0] == name) - 2))).isoformat()
            row["status"] = {"replied": f"replied {reply_day}", "draft": f"email drafted {e['date_drafted']}",
                             "bounced": "bounced", "do not contact": "do not contact",
                             "closed - no reply": "closed - no reply"}.get(st, f"email sent {e['sent_on']}")
            row["last_contact"] = e["sent_on"]
            row["follow_up_due"] = e["follow_up_due"]
            if "size:" in e["notes"]:
                row["notes"] = e["notes"].split(";")[0]
        if name == "Brightside Dental Studio":
            row["status"] = f"call booked {iso(2)}"
            row["notes"] = f"{iso(2)}: demo call booked for next Tuesday"
        if name == "Priya Codes":
            row["status"] = f"client {iso(1)}"
            row["notes"] = f"{iso(1)}: signed for 8 clips a month"
        if name in ("Tidewater Yoga", "Ruth the Resume Coach"):
            row["status"], row["last_contact"] = f"DM sent {iso(5)}", iso(5)
        if name == "Quillfeather Bookshop":
            row["status"], row["last_contact"] = f"DM sent {iso(3)}", iso(3)
        if name == "Copper Kettle Café":
            row["status"], row["last_contact"] = f"called {iso(3)} - interested", iso(3)
        if name == "Pebble Lane Florist":
            row["status"], row["last_contact"] = f"called {iso(2)} - no answer", iso(2)
        if name == "Marigold Bakehouse":
            row["status"], row["last_contact"], row["follow_up_due"] = f"called {iso(6)} - call back {iso(-1)}", iso(6), iso(-1)
        if name in PRIORITY:
            row["call_priority"], row["call_why"] = str(PRIORITY[name][0]), PRIORITY[name][1]
            row["call_phone"] = contact
        leads.append(row)

    dms = []
    for due_in, name, platform, profile, what, msg, *done in DMS:
        dms.append({"due": (t + timedelta(days=due_in)).isoformat(), "name": name, "platform": platform, "profile": profile,
                    "what_to_do": what, "message_to_send": msg, "done": done[0] if done else ""})
    suppress = [{"value": "hi@harborandpine.example", "reason": "bounced", "added_on": iso(10)},
                {"value": "visit@oakhurst-chiro.example", "reason": "do not contact", "added_on": iso(7)}]

    oos.save(ws, "leads", oos.HEADERS["leads"], leads)
    oos.save(ws, "emails", oos.HEADERS["emails"], emails)
    oos.save(ws, "dms", oos.HEADERS["dms"], dms)
    oos.save(ws, "suppress", oos.HEADERS["suppress"], suppress)
    return ws


if __name__ == "__main__":
    target = build(sys.argv[1] if len(sys.argv) > 1 else None)
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
    import dashboard
    print("sample workspace:", target)
    print("dashboard:", dashboard.build(target))
