---
name: setup
description: First-time setup of Instahyre Autopilot, or fixing a broken setup. Use when the user types /setup, has just downloaded the project, or doctor reports something missing.
---
# Setup

About 15 minutes. **Work out everything you can from the CV and fill it in yourself. The person corrects a finished draft; they do
not fill in a form.** Ask only what the CV cannot tell you. Do one step at a time and wait for the person. Skip what is already done: if `.venv` exists, start
with `.venv/bin/python -m tool doctor` and fix only the MISSING lines.

1. **Install.** Run `./setup.sh` (allow 5 minutes). It brings its own Python, and its own browser if Google Chrome is missing, all
   inside this folder. It never overwrites their files. Do not ask them to install Python, Homebrew, git or Docker; none is needed.
   If it prints `STOPPED:`, fix that and run it again. If it says everything is already set up, go on.

2. **CV.** Ask them to put their CV as a PDF in the `cv` folder (`open cv` shows it). If they keep several for different roles,
   they add them all. Read every PDF.

3. **Fill in everything from the CV, without asking.** Write all of this before you show anything:

   | Setting | How to work it out |
   |---|---|
   | name, phone, linkedin, education | Copy from the CV |
   | `years` | From the work dates, without overlaps or internships |
   | `skills` | Only skills on the CV, plus spelling variants postings use, such as `react` and `react.js` |
   | `domain_keywords` | Themes of their work, such as payments, scale, mentoring |
   | `experience` | Grouped by company, two or three plain bullets each, few numbers |
   | `roles` | Two to four job titles that fit their recent work, most specific first, each with one true `highlight`. Not only engineers |
   | `looking_for` | Same kind of role and level as now or one step up; `experience_range` from years - 1 to years + 3; company type like their recent ones; `must_have` and `avoid` empty |
   | `skip_titles`, `other_field_skills` | Nearby fields that are clearly not theirs |
   | `locations` | The city on the CV, its other spellings, and remote |
   | `cvs` | One PDF: `default`. Several: match each to a role by its content, and set `cv:` on that role |
   | `experience` in config.yaml | Same as `years`, rounded |
   | `high` and `ultra` salary | Your estimate for their role and years in India: a fair offer, and a very good one |
   | `cv_tweaks`, limits, `use_notes` | Keep the defaults |
   | `note_intro`, `headline` | One short true line each |

   If the CV does not show something, leave it out or empty. Never invent it.

4. **Show it once and let them edit.** One short table: setting, your value, and where it came from: **CV**, **guess** or
   **default**. Put guesses first, because those are the ones likely to be wrong. Then ask in one message:
   - "What should I change?" They can answer in plain words, or edit `profile.yaml` and `config.yaml` themselves.
   - **Availability or notice period.** Always ask; it goes into every email and CVs rarely say it.
   - Anything a job must have, or anything that rules it out? "Nothing" is a fine answer.
   Apply the changes, show only what changed, and go on when they say it is right. "Looks good" is enough. These can all be
   changed later in the same way.

5. **Offer the extras in one line, then move on.** They are off, and everything works without them. Explain one only if asked:
   - **CV tweaks per job** (`cv_tweaks`): you adjust a copy for each job and they confirm each one. `light` is title, order of
     skills and added skills; `full` adds the summary and moving or hiding bullets. To turn it on, set `level`,
     `max_changes` (default 4) and `max_added_skills` (default 2), copy the CV word for word into `cv/base.yaml` following
     `templates/cv_base.example.yaml`, and ask which true skills are missing from the CV for `extra_skills`. A tweaked CV uses
     this tool's plain layout, not their PDF's design.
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
   browser window that opens. If "Sign in with Google" is refused there, use email and password on Instahyre. Google
   often blocks sign-in in a window controlled by a program.

9. **Check.** Run `doctor` and fix what is MISSING.

10. **Autopilot.** This is the main feature, so explain it and ask. Say it in your own words, with the risk:
    > Autopilot runs every night. It applies on Instahyre to jobs that pass your bars, connects with the recruiter on LinkedIn, and
    > leaves an email draft in Gmail. In the morning you find the email address with Apollo and press Send. It applies without
    > asking you about each job. LinkedIn does not allow automated tools, and Instahyre may not either, so your accounts could be restricted.
    > Do you want both parts, only the applying, or neither?
    - **Both:** `autopilot: true` and `linkedin_automation: true`.
    - **Only applying:** `autopilot: true`. You help with LinkedIn in `/outreach`.
    - **Neither:** leave both false. You ask before each application.
    Turned on: run `login` again if LinkedIn is new, then do a first run together with `run --limit 1` so they can watch it. If it goes
    well, ask what time suits them and run `schedule --at 02:00`. Tell them to leave the Mac plugged in with the lid open. If it
    sleeps, the run starts when it wakes. To have it wake by itself they can run this in Terminal and type their Mac
    password: `sudo pmset repeat wakeorpoweron MTWRFSU 01:58:00`. It replaces any other repeating wake time they have set.
    To stop everything later: `schedule --off` and `autopilot: false`.

    Then suggest `/find-jobs`.
