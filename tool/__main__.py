"""Commands Claude runs for you. See CLAUDE.md.

    python -m tool doctor                       what is set up and what is missing
    python -m tool login                        log in once in the tool's Chrome
    python -m tool preview [--approve]          show the note and emails; --approve after the person says yes
    python -m tool scan [--limit 10]            read and score new jobs (clicks nothing)
    python -m tool run [--limit 10]             autopilot: apply, connect and draft (only when autopilot is on)
    python -m tool schedule [--at HH:MM [--limit 10] | --off]   every day on a Mac: run if autopilot is on, else scan
    python -m tool leads [--all]                list saved jobs
    python -m tool show JOB                     one job in full
    python -m tool set JOB [--salary N] [--fit N] [--age-days N] [--recruiter-url URL] [--cv NAME]
    python -m tool apply JOB [JOB ...]          click Apply for these jobs
    python -m tool dismiss JOB [JOB ...]        click Not interested for these jobs
    python -m tool recruiter JOB                find the recruiter, or open a LinkedIn search
    python -m tool connect JOB                  send the connection request (only when linkedin_automation is on)
    python -m tool note JOB [--first-name X]    open the profile and print the note, or say to connect without one
    python -m tool cv JOB [--tweaks FILE | --approve | --reset]   which CV this job gets; build, confirm or drop a tweaked one
    python -m tool draft JOB [--email X] [--first-name X] [--save]   preview the email; --save puts it in Gmail Drafts
    python -m tool mark JOB connected|connected-no-note|messaged|sent|skipped
"""
import argparse
import sys
import time
import webbrowser

from . import autopilot
from . import cv as cvs
from . import instahyre, linkedin, mailer, schedule, score, store
from .browser import Browser, pause
from .store import ToolError


def line(j):
    sal = f"{j['salary']:g}L ({j['salary_source']})" if j["salary"] else "salary unknown"
    age = f"{j['age_days']}d old" if j["age_days"] is not None else "date unknown"
    s = f"{j['job_id']} | {j['tier']} | fit {j['fit']} | {j['company']} - {j['job_title']} | {sal} | {age} | {j['status']}"
    if j["outreach"]:
        s += f", LinkedIn {j['outreach']}"
    if j["email_status"]:
        s += f", email {j['email_status']}"
    s += f" | why {j['tier']}: {j['tier_reason']}"
    return s + (f" | FLAG: {j['flag']}" if j["flag"] else "")


def doctor(a, con):
    cfg, profile = store.load()
    ok = True

    def report(good, name, fix=""):
        nonlocal ok
        ok = ok and good
        print(f"{'OK     ' if good else 'MISSING'} {name}" + ("" if good else f" -> {fix}"))

    def works(fn):
        try:
            fn()
            return True, ""
        except (ToolError, OSError) as e:
            return False, str(e)

    example = store.load_yaml("profile.example.yaml")
    same = [k for k in ("name", "phone", "linkedin", "looking_for", "roles", "experience", "education", "note_intro") if profile.get(k) == example[k]]
    report(not same, "profile.yaml has your details", "still the example text: " + ", ".join(same))
    good, why = works(lambda: cvs.files(profile))
    report(good, "CV PDFs", why)
    good, why = works(lambda: cvs.rules(cfg)["level"] == "none" or cvs.base())
    report(good, "CV tweaks " + ("" if good else "setup") + (f"({cvs.rules(cfg)['level']})" if good else ""), why)
    good, why = works(mailer.check_login)
    report(good, "Gmail login (for drafts)", why)
    sample = dict(job_title="Senior Software Engineer", company="Example Company", recruiter_name="Priya", my_title="Engineer")
    good, why = works(lambda: (mailer.note(sample, profile, cfg["note_max_chars"]), mailer.email(sample, profile)))
    report(good, "Email and note templates", why)
    good, why = works(lambda: mailer.need_approval(profile, cfg["note_max_chars"]))
    report(good, "You confirmed the note and email wording", why)
    try:
        with Browser() as b:
            b.page.goto(instahyre.list_url(cfg), wait_until="domcontentloaded")
            b.page.wait_for_timeout(2000)
            report(instahyre.logged_in(b.page), "Instahyre login", "run: .venv/bin/python -m tool login")
            if cfg.get("linkedin_automation"):
                report(linkedin.logged_in(b.page), "LinkedIn login", "run: .venv/bin/python -m tool login")
    except Exception as e:  # noqa: BLE001
        report(False, "Browser window", f"close the tool's open browser window, or run ./setup.sh again ({str(e).splitlines()[0][:150]})")
    print("Everything is ready." if ok else "Fix the MISSING lines, then run doctor again.")
    return 0 if ok else 1


def preview(a, con):
    cfg, profile = store.load()
    if a.approve:
        mailer.approve(profile, cfg["note_max_chars"])
        print("Wording confirmed. Any later change to it needs a new confirmation.")
        return
    for title, text in mailer.samples(profile, cfg["note_max_chars"]):
        print(f"===== {title} =====\n{text}\n")
    print("Status:", "confirmed" if mailer.approved(profile, cfg["note_max_chars"]) else "NOT confirmed yet")


def login(a, con):
    cfg, _ = store.load()
    want_li = bool(cfg.get("linkedin_automation"))
    with Browser() as b:
        b.page.goto(instahyre.BASE + "/login/")
        if want_li:
            b.ctx.new_page().goto("https://www.linkedin.com/login")
        print("Log in in the Chrome window that opened. Waiting up to 10 minutes.", flush=True)
        insta = li = False
        for _ in range(200):
            time.sleep(3)
            try:
                insta = instahyre.logged_in(b.page)
            except Exception:  # noqa: BLE001 - page is changing
                if not b.ctx.pages:
                    raise ToolError("The Chrome window was closed before login finished. Run login again.")
            li = not want_li or any(c["name"] == "li_at" for c in b.ctx.cookies())
            if insta and li:
                time.sleep(2)
                print("Logged in. This is saved on this computer.")
                return 0
    raise ToolError(f"Timed out. Instahyre: {'ok' if insta else 'not logged in'}. LinkedIn: {'ok' if li else 'not logged in'}.")


def _start_unattended():
    print(time.strftime("\n=== %Y-%m-%d %H:%M"), flush=True)
    schedule.wait_online()


def scan(a, con):
    cfg, profile = store.load()
    if a.wait_online:
        _start_unattended()
    new = 0
    with Browser() as b:
        instahyre.open_list(b.page, cfg)
        for job in autopilot.read_new_jobs(b.page, con, cfg, profile, a.limit):
            print(line(job))
            new += 1
    store.export_csv(con)
    print(f"{new} new jobs saved. Nothing was applied to or dismissed.")


def run(a, con):
    cfg, profile = store.load()
    if a.wait_online:
        _start_unattended()
    autopilot.run(con, cfg, profile, a.limit)


def schedule_(a, con):
    if a.off:
        schedule.off()
    elif a.at:
        cfg, profile = store.load()
        if cfg.get("autopilot"):
            autopilot.check_ready(cfg, profile)
        schedule.on(a.at, a.limit, "run" if cfg.get("autopilot") else "scan")
    print("Daily run:", schedule.status())


def leads(a, con):
    rows = [j for j in store.all_jobs(con) if a.all or j["status"] not in ("dismissed", "skipped")]
    print("\n".join(line(j) for j in rows) or "No jobs saved yet. Run scan.")
    print("CSV:", store.export_csv(con))


def show(a, con):
    for k, v in store.get(con, a.job).items():
        if v not in (None, "", []):
            print(f"{k}: {v}")


def set_(a, con):
    cfg, _ = store.load()
    job = store.get(con, a.job)
    if a.salary is not None:
        job.update(salary=a.salary, salary_source="estimate")
    if a.fit is not None:
        job.update(fit=max(0, min(100, a.fit)), fit_detail=(job["fit_detail"] or "") + f"; set to {a.fit}")
    if a.age_days is not None:
        job["age_days"] = a.age_days
    if a.recruiter_url:
        if not a.recruiter_url.startswith("https://www.linkedin.com/in/"):
            raise ToolError("The profile link must start with https://www.linkedin.com/in/")
        job["recruiter_url"] = a.recruiter_url.split("?")[0]
    if a.cv:
        names = cvs.files(store.load()[1])
        if a.cv not in names:
            raise ToolError(f"There is no CV called '{a.cv}'. You have: {', '.join(names)}")
        job["cv_choice"] = a.cv
    print(line(store.rescore(con, job, cfg)))


def _click_each(a, con, action, kind, limit=None):
    cfg, _ = store.load()
    jobs = [store.get(con, i) for i in dict.fromkeys(a.jobs)]
    for j in jobs:
        if j["status"] in ("applied", "check", "dismissed"):
            raise ToolError(f"Job {j['job_id']} is already '{j['status']}'. Nothing was clicked.")
    if limit is not None:
        left = limit - store.count_today(con, kind)
        if len(jobs) > left:
            raise ToolError(f"Daily limit: {max(0, left)} left today, you asked for {len(jobs)}. Nothing was clicked.")
    failed = 0
    with Browser() as b:
        instahyre.open_list(b.page, cfg)
        for j in jobs:
            try:
                status, msg = action(b.page, j["job_id"])
            except Exception as e:  # noqa: BLE001 - the click may or may not have landed
                status, msg = "check", f"stopped part-way, check Instahyre: {str(e).splitlines()[0][:150]}"
            if status == "failed":
                failed += 1
            else:
                store.save(con, {"job_id": j["job_id"], "status": status})
                store.log(con, j["job_id"], kind, msg)
            print(f"{j['job_id']} | {j['company']} - {j['job_title']} | {status}: {msg}", flush=True)
            pause(3, 7)
    store.export_csv(con)
    return 1 if failed else 0


def apply(a, con):
    return _click_each(a, con, instahyre.apply, "apply", store.load()[0]["daily_apply_limit"])


def dismiss(a, con):
    return _click_each(a, con, instahyre.dismiss, "dismiss")


def recruiter(a, con):
    cfg, _ = store.load()
    job = store.get(con, a.job)
    if not cfg.get("linkedin_automation"):
        who = job["recruiter_name"] or job["recruiter_designation"] or "recruiter"
        webbrowser.open(linkedin.search_url(f"{who} {job['recruiter_company'] or job['company']}"))
        print(f"Opened a LinkedIn search in your browser for {who} at {job['recruiter_company'] or job['company']}.\n"
              f"Save the right profile with: set {a.job} --recruiter-url LINK")
        return
    if store.count_today(con, "lookup") >= cfg["daily_connect_limit"]:
        raise ToolError("Daily LinkedIn limit reached.")
    with Browser() as b:
        if not linkedin.logged_in(b.page):
            raise ToolError("Not logged in to LinkedIn in the tool's Chrome. Run: .venv/bin/python -m tool login")
        job, how = autopilot.lookup(b.page, con, job, cfg)
    print(f"Recruiter: {job['recruiter_url'] or '-'} ({how})\nLinkedIn job post: {job['li_job_url'] or 'not found'}")
    print(line(job))


def connect(a, con):
    cfg, profile = store.load()
    job = store.get(con, a.job)
    if not cfg.get("linkedin_automation"):
        raise ToolError("Automatic connecting is off (linkedin_automation in config.yaml). Use: note " + str(a.job))
    if not job["recruiter_url"]:
        raise ToolError(f"No recruiter profile yet. Run: recruiter {a.job}")
    with Browser() as b:
        if not linkedin.logged_in(b.page):
            raise ToolError("Not logged in to LinkedIn in the tool's Chrome. Run: .venv/bin/python -m tool login")
        print("LinkedIn:", autopilot.connect(b.page, con, job, cfg, profile)[0])


def note(a, con):
    cfg, profile = store.load()
    job = store.get(con, a.job)
    if not job["recruiter_url"]:
        raise ToolError(f"No recruiter profile yet. Run: recruiter {a.job}")
    waiting = job["outreach"] == "connected-no-note"  # already invited: the text now goes in a message, which has no such limit
    text = why = None
    if waiting or cfg.get("use_notes", True):
        try:
            mailer.fingerprint(profile, cfg["note_max_chars"])
        except ToolError:
            pass  # a broken or too long note is handled below: connect without it
        else:
            mailer.need_approval(profile, cfg["note_max_chars"])
    if not waiting and not cfg.get("use_notes", True):
        why = "notes are turned off in config.yaml"
    else:
        try:
            text = mailer.note(job, profile, 10_000 if waiting else cfg["note_max_chars"], a.first_name)
        except ToolError as e:  # a problem with the note must not stop the connection request
            why = str(e)
    webbrowser.open(job["recruiter_url"])
    print(f"Opened {job['recruiter_url']} in your browser.")
    if text is None:
        print(f"CONNECT WITHOUT A NOTE: {why}\nThen run: mark {a.job} connected-no-note")
    elif waiting:
        print(f"Invited earlier without a note. If they accepted, send this as a message:\n\n{text}\n\nThen run: mark {a.job} messaged")
    else:
        print(f"Note ({len(text)} characters):\n\n{text}\n\nThen run: mark {a.job} connected\n"
              f"If LinkedIn does not allow the note, connect without it and run: mark {a.job} connected-no-note")


def cv(a, con):
    cfg, profile = store.load()
    job = store.get(con, a.job)
    if a.reset:
        cvs.reset(a.job)
    elif a.approve:
        cvs.approve(a.job)
    elif a.tweaks:
        path, pages, changes = cvs.build(a.job, a.tweaks, cfg)
        print(f"Built {path} ({pages} page{'' if pages == 1 else 's'}). Changes from the base CV:")
        print("\n".join("- " + c for c in changes))
    path, what, _ = cvs.pick(job, profile)
    r = cvs.rules(cfg)
    print(f"This job gets: {what}\nFile: {path}\nTweak level: {r['level']}, up to {r['max_changes']} changes")


def draft(a, con):
    cfg, profile = store.load()
    job = store.get(con, a.job)
    to = a.email or job["recruiter_email"]
    subject, body = mailer.email(job, profile, a.first_name)
    path, what, confirmed = cvs.pick(job, profile)
    filename = cvs.attachment_name(profile)
    print(f"To: {to or '(not set)'}\nSubject: {subject}\nAttachment: {filename} ({what})\n\n{body}")
    if not a.save:
        print("Preview only. Nothing was saved.")
        return
    if not to:
        raise ToolError("Add the recruiter's address with --email.")
    mailer.need_approval(profile, cfg["note_max_chars"])
    if not confirmed:
        raise ToolError(f"The tweaked CV has not been confirmed. Show it to the person, then run: cv {a.job} --approve")
    mailer.save_draft(to, subject, body, path, filename)
    store.save(con, {"job_id": a.job, "recruiter_email": to, "email_status": "drafted"})
    store.log(con, a.job, "draft")
    print("Saved in Gmail Drafts. It has not been sent.")


def mark(a, con):
    store.get(con, a.job)
    store.save(con, {"job_id": a.job, {"skipped": "status", "sent": "email_status"}.get(a.what, "outreach"): a.what})
    store.log(con, a.job, a.what)
    print(line(store.get(con, a.job)))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="tool", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, fn, job=False):
        p = sub.add_parser(name)
        p.set_defaults(fn=fn)
        if job:
            p.add_argument("job", type=int)
        return p

    add("doctor", doctor)
    add("login", login)
    add("preview", preview).add_argument("--approve", action="store_true")
    p = add("scan", scan)
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--wait-online", action="store_true")
    p = add("run", run)
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--wait-online", action="store_true")
    p = add("schedule", schedule_)
    p.add_argument("--limit", type=int, default=10)
    p = p.add_mutually_exclusive_group()
    p.add_argument("--at")
    p.add_argument("--off", action="store_true")
    add("leads", leads).add_argument("--all", action="store_true")
    add("show", show, True)
    p = add("set", set_, True)
    p.add_argument("--salary", type=float)
    p.add_argument("--fit", type=int)
    p.add_argument("--age-days", type=int)
    p.add_argument("--recruiter-url")
    p.add_argument("--cv")
    add("apply", apply).add_argument("jobs", type=int, nargs="+")
    add("dismiss", dismiss).add_argument("jobs", type=int, nargs="+")
    add("recruiter", recruiter, True)
    add("connect", connect, True)
    add("note", note, True).add_argument("--first-name")
    p = add("cv", cv, True).add_mutually_exclusive_group()
    p.add_argument("--tweaks")
    p.add_argument("--approve", action="store_true")
    p.add_argument("--reset", action="store_true")
    p = add("draft", draft, True)
    p.add_argument("--email")
    p.add_argument("--first-name")
    p.add_argument("--save", action="store_true")
    add("mark", mark, True).add_argument("what", choices=["connected", "connected-no-note", "messaged", "sent", "skipped"])
    a = ap.parse_args(argv)
    con = store.connect()
    try:
        return a.fn(a, con) or 0
    except ToolError as e:
        print(f"STOPPED: {e}", file=sys.stderr)
        return 2
    finally:
        con.close()


if __name__ == "__main__":
    sys.exit(main())
