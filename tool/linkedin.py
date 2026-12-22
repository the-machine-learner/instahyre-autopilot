"""LinkedIn: find the recruiter and the posting date, and send a connection request. Used only when linkedin_automation is on."""
import json
import re
import urllib.parse

from .browser import pause, shot, wait
from .score import tokens

REL = re.compile(r"(\d+)\s+(minute|hour|day|week|month|year)s?\s+ago", re.I)
UNIT_DAYS = {"minute": 0, "hour": 0, "day": 1, "week": 7, "month": 30, "year": 365}


def rel_to_days(text):
    m = REL.search(text or "")
    if not m:
        return None
    return int(m.group(1)) * UNIT_DAYS[m.group(2).lower()]


ABBR = {"tl": "technical lead", "sr": "senior", "sr.": "senior", "sde": "software development engineer",
        "swe": "software engineer", "fe": "frontend", "be": "backend", "mts": "member technical staff"}


def title_tokens(title):
    words = re.findall(r"[a-z0-9+#.]+", (title or "").lower())
    return tokens(" ".join(ABBR.get(w, w) for w in words).replace("-", " "))


def logged_in(page):
    page.goto("https://www.linkedin.com/feed/", wait_until="domcontentloaded")
    wait(page, 3000)
    return "/login" not in page.url and "/authwall" not in page.url and "/checkpoint" not in page.url


def find_job(page, company, title):
    """Search LinkedIn Jobs for this opening. Returns dict(url, age_days) or None."""
    q = urllib.parse.quote(f"{title} {company}")
    page.goto(f"https://www.linkedin.com/jobs/search/?keywords={q}&location=India", wait_until="domcontentloaded")
    wait(page, 6000)
    # Job cards: the outermost elements holding one card's text (title, company, place, "x days ago").
    cards = page.evaluate("""() => {
        const ago = t => ((t || '').match(/\\bago\\b/g) || []).length;
        const cand = [...document.querySelectorAll('main div, main li')].filter(e => {
            const t = e.innerText || '', p = e.parentElement;
            return ago(t) >= 1 && ago(t) <= 2 && t.length < 700 && p && ago(p.innerText) > ago(t);
        });
        const outer = cand.filter(e => !cand.some(o => o !== e && o.contains(e)));
        return outer.slice(0, 25).map((e, i) => {
            e.setAttribute('data-bot-card', String(i));
            const a = e.querySelector('a[href*="/jobs/view/"]');
            return {i, text: (e.innerText || '').slice(0, 600), href: a ? a.href.split('?')[0] : null};
        });
    }""")
    want_c, want_t = tokens(company), title_tokens(title)
    best = None
    for c in cards:
        lines = [l.strip() for l in c["text"].splitlines() if l.strip()]
        text_tok = tokens(c["text"])
        if not want_c or not (want_c <= text_tok or len(want_c & text_tok) >= max(1, len(want_c) - 1)):
            continue
        overlap = max((len(want_t & title_tokens(l)) / max(1, len(want_t)) for l in lines[:3]), default=0)
        if overlap >= 0.67 and (best is None or overlap > best[0]):
            best = (overlap, c)
    if not best:
        return None
    c = best[1]
    age = rel_to_days(c["text"])
    href = c["href"]
    if not href:  # click the card; LinkedIn puts its id in the address bar
        try:
            page.click(f'[data-bot-card="{c["i"]}"]')
            wait(page, 2500)
            m = re.search(r"currentJobId=(\d+)", page.url)
            href = f"https://www.linkedin.com/jobs/view/{m.group(1)}/" if m else page.url
            if age is None:
                age = rel_to_days(page.inner_text("main")[:4000])
        except Exception:  # noqa: BLE001
            href = page.url
    return {"url": href, "age_days": age}


def search_url(query):
    return "https://www.linkedin.com/search/results/people/?keywords=" + urllib.parse.quote(query)


def _people_results(page, query):
    page.goto(search_url(query), wait_until="domcontentloaded")
    wait(page, 4500)
    return page.evaluate("""() => {
        const seen = new Set(), out = [];
        for (const a of document.querySelectorAll('main a[href*="/in/"]')) {
            const href = a.href.split('?')[0];
            if (seen.has(href)) continue; seen.add(href);
            const box = a.closest('li') || a.parentElement;
            out.push({href, text: (box.innerText || '').slice(0, 400)});
        }
        return out.slice(0, 10);
    }""")


def find_person(page, name, recruiter_company, designation, hiring_company):
    """Find the recruiter, generously: postings often carry partial names ("Asha R", first name only)
    or the agency name inside the name. Full name, or first name + company, is a match."""
    if not name:
        return None, "no recruiter name on the posting"
    comp_tok = tokens(recruiter_company) | tokens(hiring_company)
    name_tok = tokens(name) - tokens(recruiter_company) - tokens(hiring_company)
    words = [w for w in re.findall(r"[a-z]+", name.lower()) if w in name_tok]
    if not words:
        return None, "no usable name on the posting"
    first = words[0]
    clean = " ".join(words)
    queries = [f"{clean} {recruiter_company}", f"{clean} {hiring_company}", f"{first} {recruiter_company}",
               f"{first} {hiring_company}", f"{designation} {recruiter_company}", clean]
    seen = set()
    for q in queries:
        q = q.strip()
        if not q or q in seen:
            continue
        seen.add(q)
        for r in _people_results(page, q):
            tt = tokens(r["text"])
            full = name_tok <= tt
            comp_ok = bool(comp_tok & tt)
            # first name alone is enough only with the recruiter's OWN company (agencies differ from the employer)
            own = tokens(recruiter_company) or tokens(hiring_company)
            partial = first in tt and bool(own & tt)
            if (full and (comp_ok or q == clean and len(name_tok) >= 2)) or partial:
                kind = "full name" if full else "first name + company"
                return r["href"], f"found ({kind}) with search '{q}'"
        pause(2, 5)
    return None, "not found on LinkedIn"


def _open_invite(page, url):
    """Opens the profile and its Connect popup. Returns (state, message, name); state None means the popup is open."""
    page.goto(url, wait_until="domcontentloaded")
    wait(page, 4500)
    who = re.sub(r"^\(\d+\)\s*", "", page.title()).split(" | ")[0].strip()  # tab title: "(3) Asha Rao | LinkedIn"
    if not who or who == "LinkedIn":
        return "failed", "not sent: could not read the profile name", ""
    top = page.locator("main section").first
    if top.locator("button:visible, a:visible").filter(has_text=re.compile(r"^\s*Pending\s*$")).count():
        return "pending", "a request is already pending", who
    # Only the button that names this person: the "More profiles for you" list has its own Connect buttons.
    label = "[aria-label=" + json.dumps(f"Invite {who} to connect") + "]"
    btn = top.locator(f"a{label}:visible, button{label}:visible")
    if btn.count() == 0:
        more = top.locator("button:visible").filter(has_text=re.compile(r"^\s*More\s*$"))
        if more.count():
            more.first.click()
            wait(page, 1500)
            btn = page.locator(f"[role=menuitem]{label}:visible")
    if btn.count() == 0:
        shot(page, "connect_nobutton")
        return "failed", "not sent: no Connect option (already connected, or only Follow)", who
    pause()
    btn.first.click()
    wait(page, 2500)
    return None, "", who


def _button(page, text):
    return page.locator("a:visible, button:visible").filter(has_text=re.compile(rf"^\s*{text}\s*$", re.I))


def _type_note(page, note):
    """True when the note is typed and Send is ready."""
    add = _button(page, "Add a note")
    if add.count() == 0:
        return False
    add.first.click()
    wait(page, 2000)
    box = page.locator('textarea:visible, [contenteditable="true"]:visible').first
    if box.count() == 0:  # out of free notes: LinkedIn shows a Premium offer instead
        return False
    box.click()
    page.keyboard.type(note, delay=25)
    wait(page, 1000)
    typed = box.input_value() if box.evaluate("e => e.tagName") == "TEXTAREA" else box.inner_text()
    send = _button(page, "Send")
    return " ".join(typed.split()) == " ".join(note.split()) and send.count() > 0 and send.first.is_enabled()


def connect(page, url, make_note):
    """Sends one request, with the note if possible and without it otherwise.
    Returns (state, message, name). state: connected, connected-no-note, pending, check, or None when nothing was sent."""
    state, msg, who = _open_invite(page, url)
    if state:
        return (None if state == "failed" else state), msg, who
    note = make_note(who.split()[0].title())
    with_note = bool(note) and _type_note(page, note)
    if not with_note:
        if note:  # start again from a clean popup
            shot(page, "connect_note_failed")
            state, msg, who = _open_invite(page, url)
            if state:
                return (None if state == "failed" else state), msg, who
        send = _button(page, "Send without a note")
    else:
        send = _button(page, "Send")
    if send.count() == 0:
        shot(page, "connect_nosend")
        return None, "not sent: Send button not found", who
    pause()
    send.first.click()
    wait(page, 3000)
    shot(page, "connect_sent")
    if send.count():  # the popup is still open, so LinkedIn may have refused
        return "check", "clicked Send but the popup stayed open; check your sent invitations on LinkedIn", who
    return ("connected", "request sent with a note", who) if with_note else (
        "connected-no-note", "request sent without a note", who)
