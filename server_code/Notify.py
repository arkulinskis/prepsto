"""Email notifications (2026-12-11): an email when new feedback arrives.

- New feedback through a panel (Boards.widget_submit) -> an email to the link's team: the owner and the active members.
  Tickets filed through the API (Claude, scripts) send none: whoever filed them already knows.
- Each person chooses in Profile -> Email notifications: on/off and the address it goes to (their account email
  unless they type another). Stored in app_settings under "notify:<user id>" = {"on": bool, "to": str}; no schema change.
- Prepsto's own "Submit feedback" messages (Feedback.py) -> an email to the addresses in the admin_emails App Secret.
- Demo links/users and @example.com addresses never get mail. Sending runs in a background task so the panel stays fast;
  a failed email is printed to the log and never breaks a submission.
Sender: Anvil's Email service (anvil.yaml services: anvil/email.yml).
"""
import re

import anvil.email
import anvil.server
import anvil.users
from anvil.tables import app_tables

from . import common as C

APP_URL = "https://prepsto.com"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
KIND_LABEL = {"bug": "Bug", "idea": "Idea", "praise": "Praise", "question": "Question", "other": "Feedback"}


def _key(user):
    return "notify:" + user.get_id()


def prefs(user):
    """{"on", "to", "default_to"} for a user: on by default, to their account email."""
    saved = C.get_setting(_key(user)) or {}
    default_to = (user["email"] or "").strip().lower()
    to = (saved.get("to") or "").strip().lower() if isinstance(saved, dict) else ""
    on = saved.get("on", True) if isinstance(saved, dict) else True
    return {"on": on is not False, "to": to or default_to, "default_to": default_to}


@anvil.server.callable(require_user=True)
def get_notify_prefs():
    return C.ok(prefs=prefs(C.require_user()))


@anvil.server.callable(require_user=True)
def set_notify_prefs(on, to=""):
    user = C.require_user()
    to = C.text(to, 120).replace(" ", "").lower()
    if to and not EMAIL_RE.match(to):
        return C.fail("That email address doesn't look right (or leave it empty to use your account email).")
    if to == (user["email"] or "").strip().lower():
        to = ""
    C.set_setting(_key(user), {"on": bool(on), "to": to})
    return C.ok(prefs=prefs(user))


def _mailable(address):
    return bool(address) and EMAIL_RE.match(address) and not address.endswith("@example.com")


def _recipients(board):
    from . import Team
    out = []
    for u in Team.team_users(board):
        if u is None or C.col(u, "is_demo"):
            continue
        p = prefs(u)
        if p["on"] and _mailable(p["to"]) and p["to"] not in out:
            out.append(p["to"])
    return out


def _esc(s):
    return (str(s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def _send(to, subject, text, html):
    try:
        anvil.email.send(to=to, from_name="Prepsto", subject=subject, text=text, html=html)
    except Exception as ex:  # never let mail break anything
        print("Notify: email to", to, "failed:", ex)


def _ticket_mail(e):
    b = e["board"]
    kind = KIND_LABEL.get(e["kind"], (e["kind"] or "Feedback").capitalize())
    who = e["name"] or "Someone"
    stars = (" · " + "★" * int(e["rating"])) if e["rating"] else ""
    link = "%s/#inbox/entry/%s" % (APP_URL, e.get_id())
    first = " ".join((e["message"] or "").split())[:70]
    subject = "[%s] %s: %s" % (b["name"] or "Prepsto", kind, first)
    facts = ["Link: %s" % (b["name"] or b["slug"]), "Kind: %s%s" % (kind, stars), "From: %s" % who]
    if e["email"]:
        facts.append("Reply-to address: %s" % e["email"])
    if e["page_url"]:
        facts.append("Page: %s" % e["page_url"])
    off = "Turn these emails off or send them elsewhere: %s/#profile" % APP_URL
    text = "New feedback on Prepsto\n\n%s\n\n%s\n\nOpen it: %s\n\n%s\n" % (e["message"], "\n".join(facts), link, off)
    html = (
        '<div style="font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;max-width:560px;color:#1d1b26">'
        '<p style="margin:0 0 6px;font-size:13px;color:#6b6780">New feedback on <b>%s</b></p>'
        '<div style="border-left:3px solid #6d5bd0;padding:10px 14px;background:#f6f5fb;white-space:pre-wrap;'
        'font-size:15px;line-height:1.5">%s</div>'
        '<p style="font-size:13px;line-height:1.6;color:#45415a">%s</p>'
        '<p><a href="%s" style="display:inline-block;background:#6d5bd0;color:#fff;text-decoration:none;'
        'padding:9px 16px;border-radius:8px;font-weight:600">Open in Prepsto</a></p>'
        '<p style="font-size:12px;color:#8a869c">You get this because you are on this link\'s team. '
        '<a href="%s/#profile" style="color:#6d5bd0">Change email notifications</a></p></div>'
    ) % (_esc(b["name"] or b["slug"]), _esc(e["message"]), "<br>".join(_esc(f) for f in facts), link, APP_URL)
    return subject, text, html


@anvil.server.background_task
def _new_ticket_task(entry):
    send_new_ticket(entry)


def send_new_ticket(e):
    b = e["board"]
    if b is None or b["is_demo"] or e["is_demo"]:
        return 0
    to = _recipients(b)
    if not to:
        return 0
    subject, text, html = _ticket_mail(e)
    for address in to:
        _send(address, subject, text, html)
    return len(to)


def new_ticket(entry):
    """Called after a panel submission is saved. Mails in the background; falls back to sending now."""
    try:
        anvil.server.launch_background_task("_new_ticket_task", entry)
    except Exception as ex:
        print("Notify: background task unavailable, sending now:", ex)
        try:
            send_new_ticket(entry)
        except Exception as ex2:
            print("Notify: new ticket email failed:", ex2)


def app_feedback(kind, message, name, email):
    """Prepsto's own Submit feedback -> the admins (admin_emails App Secret)."""
    try:
        from .AdminAccess import ADMIN_EMAILS
        to = [a for a in ADMIN_EMAILS if _mailable(a)]
        if not to:
            return
        first = " ".join((message or "").split())[:70]
        text = "New Prepsto app feedback (%s) from %s%s\n\n%s\n\nRead it: %s/#admin\n" % (
            kind, name or "Guest", (" <%s>" % email) if email else "", message, APP_URL)
        html = ('<div style="font-family:system-ui,sans-serif;max-width:560px"><p>New Prepsto app feedback (%s) from %s</p>'
                '<div style="border-left:3px solid #6d5bd0;padding:10px 14px;background:#f6f5fb;white-space:pre-wrap">%s</div>'
                '<p><a href="%s/#admin">Read it in Admin</a></p></div>') % (
            _esc(kind), _esc((name or "Guest") + ((" <%s>" % email) if email else "")), _esc(message), APP_URL)
        for a in to:
            _send(a, "[Prepsto app] %s: %s" % (kind, first), text, html)
    except Exception as ex:
        print("Notify: app feedback email failed:", ex)
