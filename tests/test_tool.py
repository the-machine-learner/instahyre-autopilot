"""Offline tests. Instahyre is a fake page in headless Chrome; nothing reaches a real site or mailbox."""
import contextlib
import io
import json
import re
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

from tool import __main__ as cli
from tool import autopilot, browser, cv, instahyre, llm, mailer, schedule, score, store

REPO = Path(__file__).resolve().parent.parent
JOBS = {
    11: dict(title="Senior Backend Engineer", keywords=["Java", "AWS"], workex_min=4, workex_max=8, recruiter_name="Asha Rao",
             recruiter_company_name="Acme", description="<p>Scale a product. 30-40 LPA</p>"),
    12: dict(title="QA Tester", keywords=["Selenium"], workex_min=2, workex_max=4, recruiter_name="",
             recruiter_company_name="Agency", description="Testing"),
    13: dict(title="Software Engineer", keywords=["React"], workex_min=3, workex_max=7, recruiter_name="Dev",
             recruiter_company_name="Agency", description="Build"),
}
# Applying to a job opens the next job's popup, like the real site. Job 13 never confirms.
PAGE = """<body><script>
const ids = [11, 12, 13];
window.angular = {element: el => ({scope: () => ({opp: {job: {id: +el.dataset.id}}})})};
const hit = (a, id) => fetch('/hit/' + a + '/' + id);
function openM(id) { document.getElementById('m')?.remove();
  document.body.insertAdjacentHTML('beforeend', `<div id=m class=modal style="position:fixed;inset:0;background:#fff">
   <button class=close onclick="this.parentElement.remove()">x</button><button onclick="ap(${id})">Apply</button></div>`); }
function ap(id) { hit('apply', id); if (id != 13) { openM(12); document.getElementById('m').append('Application sent to Acme!'); } }
for (const id of ids) document.write(`<p><a data-id=${id} ng-click="openApplyModal(opp)" onclick="openM(${id})">View</a>
  <button data-id=${id} ng-click="submitChoice(opp, false)" onclick="hit('no', ${id})">Not interested</button></p>`);
</script></body>"""

# LinkedIn profile: the sidebar's Connect belongs to someone else and must never be clicked.
# NOTE_MODE ok: the note box opens. premium: a Premium offer opens instead, as on a free account without notes left.
PROFILE = """<title>(2) Asha Rao | LinkedIn</title><main><section><h1>Asha Rao</h1>
<button aria-label="Invite Asha Rao to connect" onclick="pop()">Connect</button></section>
<section><button aria-label="Invite Other Person to connect" onclick="fetch('/hit/wrong/person')">Connect</button></section></main>
<script>
function pop() { document.body.insertAdjacentHTML('beforeend', `<div id=p><button onclick="add()">Add a note</button>
  <button onclick="done('without')">Send without a note</button></div>`); }
function add() { p.innerHTML = 'NOTE_MODE' == 'ok' ? '<textarea id=n></textarea><button onclick="done(n.value)">Send</button>'
  : '<b>Get Premium for more notes</b>'; }
function done(t) { fetch('/hit/connect/' + encodeURIComponent(t.slice(0, 30))); p.remove(); }
</script>"""
PEOPLE = '<main><ul><li><a href="/in/asha/">Asha Rao</a> Recruiter at Acme</li></ul></main>'
LI_JOBS = """<main><ul><li><div>Senior Backend Engineer</div><div>Acme</div><div>3 days ago</div></li>
<li><div>Chef</div><div>Cafe</div><div>1 day ago</div></li></ul></main>"""


class FlowTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir, ignore_errors=True)
        for n in ("config", "profile"):
            shutil.copy(REPO / f"{n}.example.yaml", self.dir / f"{n}.yaml")
        shutil.copy(REPO / "profile.example.yaml", self.dir)
        (self.dir / "templates").mkdir()
        for n in ("email", "linkedin_note"):
            shutil.copy(REPO / "templates" / f"{n}.example.txt", self.dir / "templates" / f"{n}.txt")
        (self.dir / "cv").mkdir()
        (self.dir / "cv" / "Your_Name.pdf").write_bytes(b"%PDF-1.4 test")
        self.hits, self.logged_in, self.li_in, self.note_mode = [], True, True, "ok"
        real_enter = browser.Browser.__enter__

        def enter(b):
            real_enter(b)
            b.ctx.route("**/*", self.route)
            return b

        for p in (mock.patch.object(store, "ROOT", self.dir), mock.patch.object(browser, "ROOT", self.dir),
                  mock.patch.object(mailer, "ROOT", self.dir), mock.patch.object(cv, "ROOT", self.dir),
                  mock.patch.object(browser, "PROFILE", self.dir / "chrome"),
                  mock.patch.object(browser, "HEADLESS", True), mock.patch.object(browser, "SPEED", 0.05),
                  mock.patch.object(browser.Browser, "__enter__", enter), mock.patch.object(cli.webbrowser, "open")):
            p.start()
            self.addCleanup(p.stop)

    def route(self, r):
        u = r.request.url
        if "/hit/" in u:
            self.hits.append(tuple(u.split("/")[-2:]))
            return r.fulfill(body="ok")
        if "linkedin.com" in u:
            if not self.li_in and "/feed" in u:
                return r.fulfill(status=302, headers={"location": "https://www.linkedin.com/login"})
            body = (PROFILE.replace("NOTE_MODE", self.note_mode) if "/in/" in u else PEOPLE if "/people/" in u
                    else LI_JOBS if "/jobs/" in u else "home")
            return r.fulfill(body=body, content_type="text/html")
        if "fetch_navbar_count" in u:
            return r.fulfill(status=200 if self.logged_in else 401, json={})
        if "anon_employer" in u:
            i = int(u.split("jobId=")[1])
            return r.fulfill(json={"company_name": "Acme", "jobs": [dict(JOBS[i], id=i, locations=json.dumps(["Pune"]),
                                                                            opportunity_url=f"/job-{i}")]})
        if "candidate_matching?" in u:
            return r.fulfill(json={"meta": {"next": None}, "objects": [
                {"id": i, "employer": {"id": 1, "company_name": "Acme"}, "job": {"id": i, "title": j["title"], "opportunity_url": "/"}}
                for i, j in JOBS.items()]})
        return r.fulfill(body=PAGE, content_type="text/html")

    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = cli.main([str(a) for a in args])
        return code, out.getvalue()

    def job(self, i):
        con = store.connect()
        try:
            return store.get(con, i)
        finally:
            con.close()

    def test_whole_flow(self):
        code, out = self.run_cli("scan")
        self.assertEqual(code, 0, out)
        self.assertIn("3 new jobs saved", out)
        self.assertEqual(self.hits, [])  # scanning clicks nothing
        self.assertEqual((self.job(11)["salary"], self.job(11)["tier"]), (35.0, "medium"))
        self.assertIn("skip rule", self.job(12)["flag"])

        code, out = self.run_cli("apply", 11, 13)
        self.assertEqual(self.hits, [("apply", "11"), ("apply", "13")], out)  # never the popup's job 12
        self.assertEqual((self.job(11)["status"], self.job(13)["status"]), ("applied", "check"))
        code, out = self.run_cli("apply", 11)
        self.assertEqual((code, len(self.hits)), (2, 2), out)  # no second application

        self.run_cli("dismiss", 12)
        self.assertEqual(self.hits[-1], ("no", "12"))
        self.assertIn("0 not seen before", self.run_cli("scan")[1])

        self.run_cli("recruiter", 11)
        self.assertIn("Asha%20Rao%20Acme", cli.webbrowser.open.call_args[0][0])
        self.assertEqual(self.run_cli("set", 11, "--recruiter-url", "https://evil.example/in/x")[0], 2)
        self.run_cli("set", 11, "--recruiter-url", "https://www.linkedin.com/in/asha/?x=1")
        self.assertEqual(self.job(11)["tier"], "ultra")  # in-house recruiter found
        # Nothing is used before the person confirms the wording, or after it changes.
        with mock.patch.object(mailer, "save_draft") as sd:
            for args in (("note", 11), ("draft", 11, "--email", "a@acme.com", "--save")):
                code, out = self.run_cli(*args)
                self.assertEqual(code, 2)
                self.assertIn("not been confirmed", out)
            sd.assert_not_called()
        out = self.run_cli("preview")[1]
        for text in ("LinkedIn note", "Email for Backend Engineer jobs", "One true result for backend jobs", "NOT confirmed"):
            self.assertIn(text, out)
        self.run_cli("preview", "--approve")
        self.assertIn("Status: confirmed", self.run_cli("preview")[1])
        profile = (self.dir / "profile.yaml").read_text()
        (self.dir / "profile.yaml").write_text(profile.replace("The difference it made", "Something new"))
        self.assertEqual(self.run_cli("note", 11)[0], 2)
        (self.dir / "profile.yaml").write_text(profile)
        self.assertIn("Hi Asha, I applied for the Senior Backend Engineer role", self.run_cli("note", 11)[1])

        # A note problem never blocks the request; the text is offered again as a message later.
        note = self.dir / "templates" / "linkedin_note.txt"
        good = note.read_text()
        note.write_text(good + "x" * 300)
        code, out = self.run_cli("note", 11)
        self.assertEqual(code, 0)
        self.assertIn("CONNECT WITHOUT A NOTE", out)
        note.write_text(good)
        cfg = (self.dir / "config.yaml").read_text()
        (self.dir / "config.yaml").write_text(cfg.replace("use_notes: true", "use_notes: false"))
        self.assertIn("CONNECT WITHOUT A NOTE", self.run_cli("note", 11)[1])
        self.run_cli("mark", 11, "connected-no-note")
        out = self.run_cli("note", 11)[1]
        self.assertIn("send this as a message:\n\nHi Asha", out)

        with mock.patch.object(mailer, "save_draft") as sd:
            out = self.run_cli("draft", 11, "--email", "asha@acme.com")[1]
            self.assertIn("| Senior Backend Engineer |", out)
            self.assertIn("I'm a Senior Backend Engineer with", out)
            self.assertNotIn("{", out)
            sd.assert_not_called()
            self.run_cli("draft", 11, "--email", "asha@acme.com", "--save")
            sd.assert_called_once()
        self.run_cli("mark", 11, "sent")
        self.assertEqual((self.job(11)["outreach"], self.job(11)["email_status"]), ("connected-no-note", "sent"))
        self.assertIn("Acme", (self.dir / "data" / "leads.csv").read_text())

    def test_cv_choice_and_tweaks(self):
        self.run_cli("scan")
        self.run_cli("preview", "--approve")
        self.run_cli("set", 11, "--recruiter-url", "https://www.linkedin.com/in/asha/")
        save = ("draft", 11, "--email", "a@acme.com", "--save")
        with mock.patch.object(mailer, "save_draft") as sd:
            self.run_cli(*save)  # defaults: the uploaded PDF, untouched, with a tidy file name
            self.assertEqual(sd.call_args[0][3:], (self.dir / "cv" / "Your_Name.pdf", "Your_Name.pdf"))
            # several CVs: the role picks one, and a choice for one job wins
            for n in ("backend", "ai"):
                (self.dir / "cv" / f"{n}.pdf").write_bytes(b"%PDF " + n.encode())
            p = yaml.safe_load((self.dir / "profile.yaml").read_text())
            p["cvs"].update(backend="cv/backend.pdf", ai="cv/ai.pdf")
            next(r for r in p["roles"] if r["title"] == "Backend Engineer")["cv"] = "backend"
            (self.dir / "profile.yaml").write_text(yaml.safe_dump(p, sort_keys=False))
            self.assertIn("your 'backend' CV", self.run_cli("cv", 11)[1])
            self.assertIn("your 'default' CV", self.run_cli("cv", 13)[1])
            self.assertEqual(self.run_cli("set", 11, "--cv", "nope")[0], 2)
            self.run_cli("set", 11, "--cv", "ai")
            self.run_cli(*save)
            self.assertEqual(sd.call_args[0][3].name, "ai.pdf")
            # tweaks: off by default, then built, refused until confirmed, and removable
            tw = self.dir / "t.yaml"
            tw.write_text(yaml.safe_dump({"title": "Senior Backend Engineer", "add_skills": ["Redis"]}))
            self.assertIn("tweaks are off", self.run_cli("cv", 11, "--tweaks", tw)[1])
            c = (self.dir / "config.yaml").read_text()
            (self.dir / "config.yaml").write_text(c.replace("level: none", "level: light"))
            shutil.copy(REPO / "templates" / "cv_base.example.yaml", self.dir / "cv" / "base.yaml")
            code, out = self.run_cli("cv", 11, "--tweaks", tw)
            self.assertEqual(code, 0, out)
            self.assertIn("(1 page)", out)
            self.assertIn("skill added: Redis", out)
            sd.reset_mock()
            self.assertIn("not been confirmed", self.run_cli(*save)[1])
            sd.assert_not_called()
            self.run_cli("cv", 11, "--approve")
            self.run_cli(*save)
            self.assertEqual(sd.call_args[0][3:], (self.dir / "data" / "cv" / "11" / "cv.pdf", "Your_Name.pdf"))
            self.assertIn("your 'ai' CV", self.run_cli("cv", 11, "--reset")[1])

    def set_config(self, **kw):
        p = self.dir / "config.yaml"
        p.write_text(yaml.safe_dump(dict(yaml.safe_load(p.read_text()), **kw)))

    def test_autopilot_run(self):
        self.assertIn("Autopilot is off", self.run_cli("run")[1])
        self.set_config(autopilot=True, linkedin_automation=True)
        self.assertIn("not been confirmed", self.run_cli("run")[1])
        self.assertEqual(self.hits, [])
        self.run_cli("preview", "--approve")
        views = {11: {"fit": 95, "salary": 90, "avoid": None}, 13: {"fit": 90, "salary": None, "avoid": "night shifts"}}
        with mock.patch.object(llm, "judge", side_effect=lambda j, p: views[j["job_id"]]), \
                mock.patch.object(mailer, "save_draft") as sd:
            code, out = self.run_cli("run")
        self.assertEqual(code, 0, out)
        # 12 is the wrong field and 13 is on the avoid list, so only 11 is applied to
        self.assertEqual(self.hits, [("apply", "11"), ("connect", "Hi%20Asha%2C%20I%20applied%20for%20the%20Sen")], out)
        j = self.job(11)
        self.assertEqual((j["status"], j["outreach"], j["email_status"], j["tier"], j["age_days"], j["salary"]),
                         ("applied", "connected", "drafted", "ultra", 3, 35.0))  # the posting's salary beats the estimate
        to, _, body, path, name = sd.call_args[0]
        self.assertEqual((to, name), (None, "Your_Name.pdf"))
        self.assertIn("ULTRA LEAD", body)
        self.assertIn("https://www.linkedin.com/in/asha/", body)
        self.assertIn("Hi Asha,", body)
        with mock.patch.object(llm, "judge", return_value=None):
            self.run_cli("run")
        self.assertEqual(len(self.hits), 2)  # a second run repeats nothing

    def test_autopilot_limits(self):
        self.set_config(autopilot=True, linkedin_automation=True, daily_apply_limit=1)
        self.run_cli("preview", "--approve")
        self.li_in = False
        with mock.patch.object(llm, "judge", return_value=None), mock.patch.object(mailer, "save_draft") as sd:
            out = self.run_cli("run")[1]
            self.assertIn("LinkedIn is logged out", out)
            self.assertEqual(self.hits, [("apply", "11")])
            sd.assert_not_called()
            self.assertIn("Daily application limit", self.run_cli("run")[1])

    def test_connect_without_note_when_notes_run_out(self):
        self.run_cli("scan")
        self.run_cli("preview", "--approve")
        self.run_cli("set", 11, "--recruiter-url", "https://www.linkedin.com/in/asha/")
        self.assertIn("is off", self.run_cli("connect", 11)[1])
        self.set_config(linkedin_automation=True)
        self.note_mode = "premium"
        out = self.run_cli("connect", 11)[1]
        self.assertEqual(self.hits, [("connect", "without")], out)
        self.assertEqual(self.job(11)["outreach"], "connected-no-note")
        self.run_cli("connect", 11)
        self.assertEqual(len(self.hits), 1)  # never twice

    def test_schedule(self):
        calls = []
        ok = mock.Mock(returncode=0, stderr="")
        with mock.patch.object(schedule, "_launchctl", side_effect=lambda *a: calls.append(a) or ok), \
                mock.patch.object(schedule, "ROOT", self.dir), mock.patch.object(schedule.sys, "platform", "darwin"), \
                mock.patch.object(schedule.Path, "home", return_value=self.dir / "home"):
            self.assertIn("off", self.run_cli("schedule")[1])
            self.assertEqual(self.run_cli("schedule", "--at", "25:00")[0], 2)
            self.assertIn("every day at 02:00", self.run_cli("schedule", "--at", "2:00")[1])
            args = schedule.plistlib.loads(schedule.plist_path().read_bytes())["ProgramArguments"]
            self.assertIn("scan", args)
            self.assertFalse({"apply", "dismiss", "draft"} & set(args))
            self.set_config(autopilot=True)
            self.assertIn("not been confirmed", self.run_cli("schedule", "--at", "2:00")[1])
            self.run_cli("preview", "--approve")
            self.assertIn("autopilot (applies", self.run_cli("schedule", "--at", "2:00")[1])
            args = schedule.plistlib.loads(schedule.plist_path().read_bytes())["ProgramArguments"]
            self.assertIn("run", args)
            self.assertIn("off", self.run_cli("schedule", "--off")[1])
            self.assertFalse(schedule.plist_path().exists())
            with mock.patch.object(schedule, "ROOT", self.dir / "home" / "Documents" / "x"):
                self.assertIn("macOS blocks", self.run_cli("schedule", "--at", "02:00")[1])

    def test_limits_and_login(self):
        self.run_cli("scan")
        cfg = yaml.safe_load((self.dir / "config.yaml").read_text())
        (self.dir / "config.yaml").write_text(yaml.safe_dump(dict(cfg, daily_apply_limit=1)))
        code, out = self.run_cli("apply", 11, 13)
        self.assertEqual((code, self.hits), (2, []), out)
        self.logged_in = False
        code, out = self.run_cli("apply", 11)
        self.assertEqual((code, self.hits), (2, []))
        self.assertIn("Not logged in", out)

    def test_doctor_flags_example_profile(self):
        code, out = self.run_cli("doctor")
        self.assertEqual(code, 1)
        self.assertIn("MISSING profile.yaml", out)
        self.assertIn("MISSING Gmail", out)
        self.assertIn("OK      Instahyre login", out)
        self.assertIn("OK      Email and note templates", out)


class RulesTest(unittest.TestCase):
    def test_tier_matches_readme_examples(self):
        cfg = yaml.safe_load((REPO / "config.example.yaml").read_text())
        section = (REPO / "README.md").read_text().split("### Examples")[1].split("\n## ")[0]
        rows = [[c.strip() for c in l.strip("|").split("|")] for l in section.splitlines() if l.startswith("| ")][1:]
        ranked = [r for r in rows if r[1] != "-"]
        self.assertEqual(len(ranked), 9)
        for name, fit, sal, on_li, rec, want, _ in ranked:
            days = re.search(r"(\d+) day", on_li)
            job = dict(fit=int(fit), salary=float(sal.rstrip("L")), age_days=int(days.group(1)) if days else None, company="Acme",
                       recruiter_company="Acme" if rec.startswith("In-house") else "Agency",
                       recruiter_url="x" if "profile found" in rec else None)
            self.assertEqual(score.tier(job, cfg)[0], want.strip("*").lower(), name)
        job = dict(fit=90, salary=None, age_days=1, company="Acme")
        self.assertEqual(score.tier(job, cfg), ("medium", "posted 1 day ago; salary unknown"))

    def test_experience_range(self):
        profile = dict(years=5, skills=[], domain_keywords=[], locations=[], looking_for={"experience_range": [4, 8]})
        for lo, hi, pts in [(7, 10, 20), (9, 12, 12), (12, 15, 4), (0, 2, 4)]:
            job = dict(job_title="x", keywords=[], description="", locations=[], exp_min=lo, exp_max=hi)
            self.assertIn(f"experience {pts}/20", score.fit(job, profile)[1])

    def test_cv_tweak_limits(self):
        base = yaml.safe_load((REPO / "templates" / "cv_base.example.yaml").read_text())
        cfg = lambda level, n=4: {"cv_tweaks": {"level": level, "max_changes": n, "max_added_skills": 1}}  # noqa: E731
        new, changes = cv.tweak(base, {"skills_first": ["SQL"], "hide_bullets": ["Mentored two engineers"],
                                       "bullets_first": ["Built the customer dashboard in React"]}, cfg("full"))
        self.assertEqual((new["skills"]["Backend"][0], len(cv.bullets(new)), len(changes)), ("SQL", 2, 3))
        self.assertTrue(cv.bullets(new)[0].startswith("Built the customer"))
        self.assertEqual(len(cv.bullets(base)), 3)  # the base CV is never changed
        for tweaks, c in [({"add_skills": ["Rust"]}, cfg("full")), ({"add_skills": ["Redis", "Jest"]}, cfg("full")),
                          ({"summary": "x"}, cfg("light")), ({"hide_bullets": ["Invented"]}, cfg("full")),
                          ({"title": "A", "summary": "B"}, cfg("full", 1)), ({"new_job": "x"}, cfg("full")),
                          ({"title": "A"}, {}), ({}, cfg("full"))]:
            with self.assertRaises(store.ToolError, msg=str(tweaks)):
                cv.tweak(base, tweaks, c)

    def test_salary(self):
        for text, want in [("20-30 LPA", 25), ("CTC 18 lakhs", 18), ("used by 40 million people", None), ("5-8 years", None)]:
            self.assertEqual(score.salary_from_text(text), want, text)

    def test_message(self):
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
            msg = mailer.message("a@b.co", "hr@acme.com", "S", "Body", Path(f.name))
            self.assertEqual(len(list(msg.iter_attachments())), 1)
            for bad in ("https://www.linkedin.com/in/x", "a@b.co, c@d.co", "x"):
                with self.assertRaises(store.ToolError):
                    mailer.message("a@b.co", bad, "S", "Body", Path(f.name))


if __name__ == "__main__":
    unittest.main()
