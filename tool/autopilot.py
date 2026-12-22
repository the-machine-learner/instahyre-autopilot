"""The unattended run: read new jobs, apply to the good ones, connect with their recruiters, prepare email drafts.

It runs only when the person has set autopilot: true. It never sends email and never clicks Not interested."""
import time

from . import cv, instahyre, linkedin, llm, mailer, score, store
from .browser import Browser, pause
from .store import ToolError


def read_new_jobs(page, con, cfg, profile, limit, use_llm=False):
    """Reads and scores jobs not seen before. Clicks nothing. Yields each saved job."""
    known = store.known_ids(con)
    jobs = instahyre.list_jobs(page, cfg)
    todo = [j for j in jobs if j["job_id"] not in known]
    print(f"{len(jobs)} jobs on your Instahyre list, {len(todo)} not seen before. Reading up to {limit}.", flush=True)
    for j in todo[:limit]:
        job = instahyre.job_detail(page, j["employer_id"], j["job_id"])
        if not job:
            print(f"{j['job_id']} | could not read this job, skipped")
            continue
        job.update(status="found", found_at=time.strftime("%Y-%m-%d %H:%M"), flag=score.wrong_field(job, profile),
                   my_title=score.my_title(job["job_title"], profile), salary=score.salary_from_text(job["description"]),
                   age_days=None, recruiter_url=None, outreach=None, email_status=None)
        job["salary_source"] = "posting" if job["salary"] else None
        job["fit"], job["fit_detail"] = score.fit(job, profile)
        view = llm.judge(job, profile) if use_llm and not job["flag"] else None
        if view:
            if view["fit"] is not None:
                job["fit_detail"] += f"; Claude says {view['fit']:g}, average used"
                job["fit"] = round((job["fit"] + view["fit"]) / 2)
            if view["salary"] and not job["salary"]:
                job.update(salary=view["salary"], salary_source="estimate")
            if view["avoid"]:
                job["flag"] = f"on your avoid list: {view['avoid']}"
        yield store.rescore(con, job, cfg)
        pause(0.5, 1.5)


def lookup(page, con, job, cfg):
    """Searches LinkedIn for the same job and for the recruiter. Read only."""
    store.log(con, job["job_id"], "lookup")
    found = linkedin.find_job(page, job["company"], job["job_title"])
    url, how = linkedin.find_person(page, job["recruiter_name"], job["recruiter_company"], job["recruiter_designation"],
                                    job["company"])
    if found:
        job.update(li_job_url=found["url"], age_days=found["age_days"])
    if url:
        job["recruiter_url"] = url
    return store.rescore(con, job, cfg), how


def connect(page, con, job, cfg, profile):
    """Sends one connection request, with the note when LinkedIn allows it. Returns (message, first name on LinkedIn)."""
    mailer.need_approval(profile, cfg["note_max_chars"])
    if job["outreach"]:
        return f"already {job['outreach']}", None
    if store.count_today(con, "connect") >= cfg["daily_connect_limit"]:
        return "not sent: daily connection limit reached", None

    def make_note(first):
        if not cfg.get("use_notes", True):
            return None
        try:
            return mailer.note(job, profile, cfg["note_max_chars"], first)
        except ToolError:  # too long for this job: connect without it
            return None

    state, msg, who = linkedin.connect(page, job["recruiter_url"], make_note)
    if state:
        store.save(con, {"job_id": job["job_id"], "outreach": state})
        job["outreach"] = state
    if state in ("connected", "connected-no-note", "check"):
        store.log(con, job["job_id"], "connect", msg)
    return msg, (who.split()[0].title() if who else None)


def lead_draft(con, job, profile, first):
    """A Gmail draft with no recipient: the person finds the address, deletes the top lines and sends it."""
    subject, body = mailer.email(job, profile, first)
    top = (f"{job['tier'].upper()} LEAD. Find the email with Apollo, put it in To, and delete everything down to the line.\n"
           f"Recruiter: {job['recruiter_url']}\nInstahyre job: {job['job_url']}\n----------\n\n")
    path, _, confirmed = cv.pick(job, profile)
    if not confirmed:
        raise ToolError("the tweaked CV for this job is not confirmed")
    mailer.save_draft(None, subject, top + body, path, cv.attachment_name(profile))
    store.save(con, {"job_id": job["job_id"], "email_status": "drafted"})
    store.log(con, job["job_id"], "draft")


def outreach(page, con, job, cfg, profile):
    if store.count_today(con, "lookup") >= cfg["daily_connect_limit"]:
        print("  LinkedIn: daily limit reached")
        return
    job, how = lookup(page, con, job, cfg)
    if not job["recruiter_url"]:
        print(f"  LinkedIn: {how}")
        return
    pause()
    first = None
    if job["tier"] != "low":
        msg, first = connect(page, con, job, cfg, profile)
        print(f"  LinkedIn: {msg}")
    print(f"  tier {job['tier']}: {job['tier_reason']}")
    if job["tier"] in ("high", "ultra"):
        lead_draft(con, job, profile, first)
        print("  Gmail: draft ready")


def check_ready(cfg, profile):
    if not cfg.get("autopilot"):
        raise ToolError("Autopilot is off. The person can turn it on with autopilot: true in config.yaml.")
    mailer.need_approval(profile, cfg["note_max_chars"])
    cv.files(profile)


def run(con, cfg, profile, limit):
    check_ready(cfg, profile)
    left = min(limit, cfg["daily_apply_limit"] - store.count_today(con, "apply"))
    if left <= 0:
        print("Daily application limit reached.")
        return
    with Browser() as b:
        instahyre.open_list(b.page, cfg)
        li = b.ctx.new_page() if cfg.get("linkedin_automation") else None
        if li and not linkedin.logged_in(li):
            print("LinkedIn is logged out, so this run only applies. Run: .venv/bin/python -m tool login")
            li = None
        for _ in read_new_jobs(b.page, con, cfg, profile, 3 * left, use_llm=True):
            pass
        good = [j for j in store.all_jobs(con) if j["status"] == "found" and not j["flag"] and j["tier"] != "low"]
        print(f"{len(good)} jobs pass your bars. Applying to up to {left}.", flush=True)
        failed = done = 0
        for job in sorted(good, key=lambda j: -j["fit"])[:left]:
            try:
                status, msg = instahyre.apply(b.page, job["job_id"])
            except Exception as e:  # noqa: BLE001 - the click may have landed, so never retry it
                status, msg = "check", f"stopped part-way, check Instahyre: {str(e).splitlines()[0][:150]}"
            print(f"\n{job['company']} - {job['job_title']} (fit {job['fit']})\n  Instahyre: {status}, {msg}", flush=True)
            if status == "failed":
                failed += 1
                if failed == 3:
                    print("Three jobs failed in a row. Instahyre may have changed its page, so the run stops here.")
                    break
                continue
            failed, done = 0, done + 1
            job["status"] = status
            store.save(con, {"job_id": job["job_id"], "status": status})
            store.log(con, job["job_id"], "apply", msg)
            if li and status == "applied":
                try:
                    outreach(li, con, job, cfg, profile)
                except Exception as e:  # noqa: BLE001 - one recruiter must not stop the run
                    print(f"  outreach stopped: {str(e).splitlines()[0][:200]}")
            pause(5, 12)
    store.export_csv(con)
    print(f"\nDone. Applied to {done} jobs. Drafts waiting for you are in Gmail Drafts.")
