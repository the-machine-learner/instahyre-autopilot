---
name: find-jobs
description: Find, score and apply to jobs on Instahyre. Use when the user types /find-jobs or asks for new jobs, matches, or to apply.
---
# Find jobs

1. **Scan.** `.venv/bin/python -m tool scan --limit 10`. It reads new jobs and clicks nothing. Skip it if `leads`
   already has jobs with status `found` that they have not decided on.

2. **Judge.** The score is only a keyword match. Read `looking_for` in `profile.yaml`, then run `show JOB` for each new job
   and compare the description with what they want. Correct what is wrong:
   - Something in `avoid`, or clearly the wrong seniority or company type: lower the fit and recommend against it.
   - Missing or unclear `must_have`: put it under "not sure" and say what is unclear.
   - Fit clearly off after reading the description: `set JOB --fit N`, and tell them why.
   - No salary in the posting: estimate it for that company, role and experience in India with
     `set JOB --salary N`. Call it an estimate every time you mention it. If you have no basis, leave it unknown.
   - `FLAG` means it may be the wrong field. Decide from the description, not the title.

3. **Show a short table**, best first: company, role, tier, fit, salary (with "est."), why it fits, any concern. Split it into
   "apply", "not sure" and "wrong field".

4. **Ask** which to apply to, and whether to click Not interested on the wrong-field ones. Not interested removes a job
   from their Instahyre list. Wait for the answer.

5. **Act** on exactly the approved jobs: `apply JOB JOB ...`, `dismiss JOB JOB ...`. Allow a minute per job; run it in the
   background when there are more than three.
   - `applied`: Instahyre confirmed it.
   - `check`: clicked, not confirmed. Look at the screenshot in `logs/` and ask them to check the Applied tab. Never
     apply again on a guess.
   - `failed`: nothing was clicked. Look at the screenshot. If several fail the same way, Instahyre may have changed its
     page: stop and say so.
   For jobs they turn down, use `mark JOB skipped`.

6. **Next:** suggest `/outreach` for the medium, high and ultra jobs that were applied to.

**Autopilot.** With `autopilot: true`, `run` does steps 1 to 5 by itself, connects with recruiters when `linkedin_automation` is on, and
leaves Gmail drafts for high and ultra leads. When they open Claude Code after a run, start with what it did: read the end of
`logs/schedule.log` and run `leads`. Tell them which drafts are waiting, best first, and offer `/outreach`. Mention any `check`
status and any flagged job it left for them. If a run is missing, the Mac was usually off, or a site logged them out (`login`).
`schedule` shows whether it is on, `schedule --at HH:MM` turns it on, `schedule --off` stops it.

Every job line ends with "why TIER", the rule that decided it. Use it when you explain a tier; do not invent another reason.
Most jobs start at medium because Instahyre shows no posting date. They move up in `/outreach`, when the same job is found
on LinkedIn or the in-house recruiter is found. The full logic with examples is in the README under "How leads are ranked".
