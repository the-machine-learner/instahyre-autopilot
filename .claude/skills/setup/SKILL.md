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

3. **What they are looking for.** Ask before writing the profile; the CV shows the past, not what they want next. Ask in
   two or three short messages, offering a guess from the CV each time:
   - Which roles, and which they would also accept? Which do they never want?
   - Seniority: hands-on, lead or manager? How many years of experience should the posting ask for?
   - Cities, and remote, hybrid or office?
   - What kind of company: product, startup, service, any industry to prefer or avoid?
   - Lowest salary worth extra effort, and the salary that would excite them (lakhs per year)?
   - Anything a job must have, and anything that rules it out?
   Save the answers: `looking_for`, `roles`, `skip_titles`, `other_field_skills` and `locations` in `profile.yaml`;
   `experience` and the `high` and `ultra` salaries in `config.yaml`. Read it back in three or four lines and ask if it is right.
   When they change their mind later, update these same fields.

4. **Profile.** Fill the rest of `profile.yaml` from the CV: replace every example value.
   - `skills`: only skills on the CV. Include spelling variants that postings use, such as `react` and `react.js`.
   - `roles`: patterns for the job titles they want, most specific first. They need not be engineers.
   - `experience`: grouped by company, two or three plain bullets each, few numbers.
   - Ask for their availability or notice period.
   Show them the result and correct it with them.

5. **Rules.** Ask for applications per day (10 or fewer). Then ask how to find recruiters on LinkedIn, and set `linkedin_lookup`:
   - **false (recommended):** the tool opens a LinkedIn search and they paste the right profile link. No automation.
   - **true:** the tool searches LinkedIn by itself. Faster, but LinkedIn does not allow automated tools and may
     restrict the account. Set it only if they accept that.

6. **Note and email: they must confirm these.** Real recruiters will read them.
   1. Write the wording from their CV: `note_intro`, `headline`, `experience`, the role `highlight` lines, and
      `templates/email.txt` and `templates/linkedin_note.txt` if the standard wording does not suit them. Keep the
      `{placeholders}`. The subject must say plainly that this is a job application.
   2. Run `preview` and show them the full note and every email in the chat, not a summary.
   3. Ask them to check three things: is every fact true, does it sound like them, is anything missing or too much? Point out
      each line you wrote yourself rather than copied from the CV.
   4. Change what they ask for and show it again, until they clearly say yes.
   5. Only then run `preview --approve`. Never approve for them, and do not take silence or "continue" about something else
      as a yes. The tool refuses to use the note or save a draft until this is done, and asks again if the wording changes.

7. **Gmail.** For saving drafts. They do this part themselves:
   1. Turn on 2-Step Verification at https://myaccount.google.com/security
   2. Create an app password at https://myaccount.google.com/apppasswords
   3. Open the file with `open -e .env`, type the Gmail address and the 16-letter app password, and save.
   Use the same address as on the CV, so replies come to one place. Do not read `.env`.
   They can skip this and copy emails from the chat instead; `doctor` will then keep showing Gmail as MISSING.

8. **Log in.** Run `.venv/bin/python -m tool login` in the background; it waits up to 10 minutes. They log in inside the
   Chrome window that opens. If "Sign in with Google" is refused there, use email and password on Instahyre. Google
   often blocks sign-in in a window controlled by a program.

9. **Check.** Run `doctor`. When it says everything is ready, suggest `/find-jobs`.
