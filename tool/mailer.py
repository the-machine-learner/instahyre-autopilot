"""Fills the templates and saves Gmail drafts. There is no code here that sends email."""
import hashlib
import imaplib
import re
import time
from email.message import EmailMessage

from . import score
from .store import ROOT, ToolError


def creds():
    env, p = {}, ROOT / ".env"
    for line in p.read_text().splitlines() if p.exists() else []:
        if "=" in line and not line.lstrip().startswith("#"):
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    addr, pw = env.get("GMAIL_ADDRESS"), (env.get("GMAIL_APP_PASSWORD") or "").replace(" ", "")
    if not addr or not pw:
        raise ToolError("Gmail is not set up. Fill in GMAIL_ADDRESS and GMAIL_APP_PASSWORD in the .env file yourself.")
    return addr, pw


def login(m):
    try:
        m.login(*creds())
    except imaplib.IMAP4.error:
        raise ToolError("Gmail refused the login. Use a 16-letter app password, not your normal password, "
                        "made in the same Google account as GMAIL_ADDRESS.")


def check_login():
    with imaplib.IMAP4_SSL("imap.gmail.com", timeout=20) as m:
        login(m)


def fill(name, values):
    p = ROOT / "templates" / name
    if not p.exists():
        raise ToolError(f"templates/{name} is missing. Run ./setup.sh first.")
    try:
        return p.read_text().format(**values).strip()
    except (KeyError, IndexError, ValueError) as e:
        raise ToolError(f"templates/{name} has an unknown or broken {{placeholder}}: {e}")


def experience(profile, role):
    blocks = [[e["heading"]] + ["- " + b for b in e.get("bullets") or []] for e in profile.get("experience") or []]
    if blocks and (role or {}).get("highlight"):
        blocks[0].append("- " + role["highlight"])
    return "\n\n".join("\n".join(b) for b in blocks)


def values(job, profile, first_name=None):
    first = first_name or (job.get("recruiter_name") or "").split(" ")[0].title() or "there"
    keys = ("name", "phone", "linkedin", "years", "availability", "headline", "education", "note_intro")
    return dict({k: profile.get(k, "") for k in keys}, first_name=first, job_title=job["job_title"],
                company=job["company"], my_title=job["my_title"],
                skills=", ".join(profile["skills_line"]),
                experience=experience(profile, score.role_for(job["job_title"], profile)))


def note(job, profile, limit, first_name=None):
    text = fill("linkedin_note.txt", values(job, profile, first_name))
    if len(text) > limit:
        raise ToolError(f"The LinkedIn note is {len(text)} characters; the limit is {limit}. "
                        f"Shorten templates/linkedin_note.txt or note_intro. Current note:\n{text}")
    return text


def email(job, profile, first_name=None):
    subject, _, body = fill("email.txt", values(job, profile, first_name)).partition("\n")
    return subject.replace("Subject:", "", 1).strip(), body.strip() + "\n"


def samples(profile, limit):
    """The note and one email per role, filled in for a made-up job. This is what the person approves."""
    out = []
    for i, role in enumerate(profile.get("roles") or []):
        job = dict(job_title=role["title"], company="Example Company", recruiter_name="Priya Sharma", my_title=role["title"])
        vals = dict(values(job, profile), experience=experience(profile, role))
        subject, _, body = fill("email.txt", vals).partition("\n")
        if i == 0:
            out.append(("LinkedIn note", note(job, profile, limit)))
        out.append((f"Email for {role['title']} jobs", f"{subject}\n\n{body.strip()}"))
    return out


def fingerprint(profile, limit):
    return hashlib.sha256(repr(samples(profile, limit)).encode()).hexdigest()


def approved(profile, limit):
    p = ROOT / "data" / "approved_wording.txt"
    return p.exists() and p.read_text().strip() == fingerprint(profile, limit)


def approve(profile, limit):
    (ROOT / "data" / "approved_wording.txt").write_text(fingerprint(profile, limit))


def need_approval(profile, limit):
    if not approved(profile, limit):
        raise ToolError("The note and email wording is new or has changed, and has not been confirmed yet. "
                        "Run preview, show it to the person, and run preview --approve after they say yes.")


def cv_path(profile):
    p = ROOT / str(profile.get("cv_file") or "")
    if not p.is_file() or p.suffix.lower() != ".pdf":
        raise ToolError(f"CV not found: {profile.get('cv_file')}. Put your PDF in the cv folder and set cv_file in profile.yaml.")
    return p


def message(sender, to, subject, body, cv):
    if not re.fullmatch(r"[^@\s,<>]+@[^@\s,<>]+\.[^@\s,<>]+", to):
        raise ToolError(f"This does not look like one email address: {to}")
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = sender, to, subject
    msg.set_content(body)
    msg.add_attachment(cv.read_bytes(), maintype="application", subtype="pdf", filename=cv.name)
    return msg


def save_draft(to, subject, body, cv):
    msg = message(creds()[0], to, subject, body, cv)
    with imaplib.IMAP4_SSL("imap.gmail.com", timeout=30) as m:
        login(m)
        # The drafts folder has a different name in other Gmail languages, so find it by its flag.
        box = next((re.search(rb'"([^"]+)"\s*$', b) for b in m.list()[1] if b and rb"\Drafts" in b), None)
        name = box.group(1).decode() if box else "[Gmail]/Drafts"
        typ, _ = m.append(f'"{name}"', "\\Draft", imaplib.Time2Internaldate(time.time()), msg.as_bytes())
    if typ != "OK":
        raise ToolError("Gmail did not save the draft.")
