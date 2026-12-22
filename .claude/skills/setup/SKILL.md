---
name: setup
description: First-time setup of the HR outreach tool, or fixing a broken setup. Use when the user types /setup, has just downloaded the project, or doctor reports something missing.
---
# Setup

About 20 minutes. Do one step at a time and wait for the person. Skip what is already done: if `.venv` exists, start
with `.venv/bin/python -m tool doctor` and fix only the MISSING lines.

1. **Install.** Check Google Chrome is installed (`ls "/Applications/Google Chrome.app"` on a Mac). Run `./setup.sh`.
   It installs into this folder only and never overwrites their files.

2. **CV.** Ask them to put their CV as a PDF in the `cv` folder (`open cv` shows it). Read the PDF.

3. **Profile.** Fill `profile.yaml` from the CV: replace every example value, including `roles` and `experience`.
   - `skills`: only skills on the CV. Include spelling variants that postings use, such as `react` and `react.js`.
   - `roles`: patterns for the job titles they want, most specific first. They need not be engineers.
   - `experience`: grouped by company, two or three plain bullets each, few numbers.
   - Ask what the CV cannot tell you: availability or notice period, cities, and job types to skip.
   Show them the result and correct it with them.

4. **Rules.** Ask for years of experience, the lowest salary worth extra effort (lakhs), and applications per day (10 or
   fewer). Then ask how to find recruiters on LinkedIn, and set `linkedin_lookup`:
   - **false (recommended):** the tool opens a LinkedIn search and they paste the right profile link. No automation.
   - **true:** the tool searches LinkedIn by itself. Faster, but LinkedIn does not allow automated tools and may
     restrict the account. Set it only if they accept that.

5. **Templates.** Show `templates/email.txt` and `templates/linkedin_note.txt`; adjust the wording if they want.
   Keep the `{placeholders}`. The subject must say plainly that this is a job application.

6. **Gmail.** For saving drafts. They do this part themselves:
   1. Turn on 2-Step Verification at https://myaccount.google.com/security
   2. Create an app password at https://myaccount.google.com/apppasswords
   3. Open the file with `open -e .env`, type the Gmail address and the 16-letter app password, and save.
   Use the same address as on the CV, so replies come to one place. Do not read `.env`.
   They can skip this and copy emails from the chat instead; `doctor` will then keep showing Gmail as MISSING.

7. **Log in.** Run `.venv/bin/python -m tool login` in the background; it waits up to 10 minutes. They log in inside the
   Chrome window that opens. If "Sign in with Google" is refused there, use email and password on Instahyre. Google
   often blocks sign-in in a window controlled by a program.

8. **Check.** Run `doctor`. When it says everything is ready, suggest `/find-jobs`.
