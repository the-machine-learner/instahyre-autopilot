"""Instahyre: list jobs, read details, apply, dismiss.

Reads jobs from the JSON the logged-in Instahyre page itself uses, and clicks the page's own buttons.
"""
import json

from .browser import pause, shot
from .score import strip_html
from .store import ToolError

BASE = "https://www.instahyre.com"
WAIT = 4000  # ms for the page to load its cards
LIST_URL = None


LOGIN_CHECK = """async () => { try { return (await fetch('/api/v1/candidate_opportunities/candidate_matching/fetch_navbar_count',
    {credentials:'include'})).status === 200 } catch (e) { return false } }"""


def list_url(cfg):
    return f"{BASE}/candidate/opportunities/?experience={int(cfg['experience'])}&matching=true"


def logged_in(page):
    return page.url.startswith(BASE) and page.evaluate(LOGIN_CHECK)


def open_list(page, cfg):
    global LIST_URL
    LIST_URL = list_url(cfg)
    page.goto(LIST_URL, wait_until="domcontentloaded")
    page.wait_for_timeout(WAIT)
    if not logged_in(page):
        raise ToolError("Not logged in to Instahyre in the tool's Chrome. Run: .venv/bin/python -m tool login")


def list_jobs(page, cfg):
    exp = int(cfg["experience"])
    objs = page.evaluate("""async (exp) => {
        let out = [], offset = 0;
        while (offset < 600) {
            const u = `/api/v1/candidate_opportunities/candidate_matching?companies=&company_size=&experience=${exp}` +
                      `&industry_type=&interest_facet=0&job_categories=&job_functions=&job_type=&limit=30&location=&offset=${offset}`;
            const r = await fetch(u, {credentials:'include'}).then(r => r.json());
            out = out.concat(r.objects.map(o => ({opp_id: o.id, employer_id: o.employer.id,
                company: o.employer.company_name, company_note: o.employer.instahyre_note_short || '',
                job_id: o.job.id, job_title: o.job.title, url: o.job.opportunity_url})));
            if (!r.meta.next) break;
            offset += 30;
        }
        return out;
    }""", exp)
    return objs


def job_detail(page, employer_id, job_id):
    j = page.evaluate("""async ([emp, jid]) => {
        const a = await fetch(`/api/v1/employer_misc/employer_profile/anon_employer/${emp}?jobId=${jid}`,
                              {credentials:'include'}).then(r => r.json());
        const j = (a.jobs || []).find(x => x.id == jid);
        return j ? {job: j, company: a.company_name, summary: a.summary || ''} : null;
    }""", [employer_id, job_id])
    if not j:
        return None
    job = j["job"]

    def as_list(v):
        if isinstance(v, list):
            return v
        try:
            return json.loads(v or "[]")
        except Exception:  # noqa: BLE001
            return [v] if v else []

    return {
        "job_id": job["id"], "employer_id": employer_id, "company": job.get("hiring_company_name") or j["company"],
        "job_title": job["title"], "locations": as_list(job.get("locations")), "keywords": as_list(job.get("keywords")),
        "exp_min": job.get("workex_min"), "exp_max": job.get("workex_max"),
        "description": strip_html(job.get("description", "")),
        "recruiter_name": (job.get("recruiter_name") or "").strip(),
        "recruiter_designation": (job.get("recruiter_designation") or "").strip(),
        "recruiter_company": (job.get("recruiter_company_name") or "").strip(),
        "accept_outstation": job.get("accept_outstation"),
        "job_url": BASE + job.get("opportunity_url", ""),
    }


FIND_CARD = """(jid) => {
    const els = [...document.querySelectorAll('[ng-click="openApplyModal(opp)"]')];
    for (const el of els) {
        try { const s = angular.element(el).scope(); if (s && s.opp && s.opp.job.id == jid) { el.scrollIntoView({block:'center'}); return true; } }
        catch (e) {}
    }
    return false;
}"""


def _fresh_list(page):
    """Reload the job list so no popup from the previous job is in the way."""
    if LIST_URL:
        page.goto(LIST_URL, wait_until="domcontentloaded")
        page.wait_for_timeout(WAIT)
    _close_popups(page)


def _close_popups(page):
    for _ in range(3):
        x = page.locator(".modal:visible .close, .modal:visible [ng-click*='close' i], .modal:visible button.close")
        if x.count() == 0:
            break
        try:
            x.first.click(timeout=3000)
        except Exception:  # noqa: BLE001
            page.keyboard.press("Escape")
        page.wait_for_timeout(1000)


def _find_card(page, job_id, tries=12):
    _fresh_list(page)
    for _ in range(tries):
        if page.evaluate(FIND_CARD, job_id):
            return True
        page.mouse.wheel(0, 4000)
        page.wait_for_timeout(1500)
    return False


def _card_button(page, job_id, ng, tag):
    """Mark the card's button (ng-click value) for this job so Playwright can click it like a person."""
    return page.evaluate("""([jid, ng, tag]) => {
        for (const el of document.querySelectorAll(`[ng-click="${ng}"]`)) {
            try { const s = angular.element(el).scope(); if (s && s.opp && s.opp.job.id == jid) {
                el.setAttribute('data-bot-target', tag + '-' + jid); return true; } } catch (e) {}
        }
        return false;
    }""", [job_id, ng, tag])


def apply(page, job_id):
    """Returns (status, message). status is applied, check (clicked, no confirmation seen) or failed (not clicked)."""
    if not _find_card(page, job_id) or not _card_button(page, job_id, "openApplyModal(opp)", "open"):
        return "failed", "job card not found on the list page"
    pause()
    page.click(f'[data-bot-target="open-{job_id}"]')
    page.wait_for_timeout(2500)
    btn = page.locator(".modal:visible button, [role=dialog]:visible button").filter(has_text="Apply")
    if btn.count() == 0:
        shot(page, f"no_apply_button_{job_id}")
        return "failed", "Apply button not found; see the screenshot in logs/"
    pause()
    btn.first.click()
    page.wait_for_timeout(3000)
    shot(page, f"applied_{job_id}")
    ok = page.locator("text=/Application sent/i").count() > 0
    return ("applied", "Instahyre confirmed the application") if ok else (
        "check", "clicked Apply but saw no confirmation; check Instahyre's Applied tab")


def dismiss(page, job_id):
    if not _find_card(page, job_id) or not _card_button(page, job_id, "submitChoice(opp, false)", "no"):
        return "failed", "Not interested button not found"
    pause()
    page.click(f'[data-bot-target="no-{job_id}"]')
    page.wait_for_timeout(2000)
    shot(page, f"dismissed_{job_id}")
    return "dismissed", "clicked Not interested"
