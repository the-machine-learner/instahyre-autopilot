---
name: outreach
description: Contact the recruiters of jobs already applied to, with a LinkedIn note and an email draft. Use when the user types /outreach or asks to message, connect with, or email a recruiter or HR.
---
# Outreach

Run `.venv/bin/python -m tool leads` and take applied jobs whose tier is medium or better, best first. Do one recruiter at a time.

First look for `connected-no-note` in the list. Ask whether any of those recruiters accepted. For each one who did, `note JOB`
prints the text to send as a normal LinkedIn message, which needs no note. Then `mark JOB messaged`.

1. **Find the recruiter.** `recruiter JOB`.
   - Automatic lookup on: check the name and company against `show JOB`. A first-name match can be the wrong person;
     ask them to confirm.
   - Off: a LinkedIn search opens in their browser. They pick the person and paste the profile link. Save it with
     `set JOB --recruiter-url LINK`. If they see the job on LinkedIn, save its age too: `set JOB --age-days N`.
   The tier can change here: a LinkedIn post gives the posting date, and an in-house recruiter can stand in for a missing
   one. Tell them when it does, using the "why" text. High and ultra leads get an email only after the profile is found.
   Many recruiters work for an agency, not the hiring company, so search under the recruiter's own company.
   Postings may show a partial name, or the agency's name as the person's name.

   After an autopilot run most of this is done: a job marked "LinkedIn connected" and "email drafted" needs only step 3, then they paste
   the address into the draft in Gmail, delete the lines above the line, and send it.

2. **Connect.** With `linkedin_automation: true`: show the note, and after their yes run `connect JOB`. It adds the note, and sends the
   request without one if LinkedIn has no notes left. Otherwise they click: `note JOB` opens the profile in their browser and prints the note. Use `--first-name` when the profile shows a
   better first name than the posting. Give them these clicks; they do it themselves:
   1. Click **Connect**. If it is not there, click **More**, then **Connect**.
   2. Click **Add a note**, paste the note, click **Send**.
   Then `mark JOB connected`.

   **If the note does not work, connect without it.** Free LinkedIn accounts get only a few notes a month. If LinkedIn shows a
   Premium offer, says they are out of notes, or the note box is missing: close that window, click **Connect** again and
   choose **Send without a note**. Then `mark JOB connected-no-note`. Never let a note problem stop the request.
   - Out of notes: offer to set `use_notes: false` in `config.yaml` so you stop suggesting them, and turn it back on next
     month if they ask.
   - Few notes left: use them on ultra and high leads first.
   - No Connect button at all: they may be connected already, or the profile only allows Follow. Move on to the email.

   Show the finished note first and ask if it is fine for this recruiter. If they want different words just this once, give
   them the edited text; if they want it for everyone, change the template and confirm it again (setup, step 6).

3. **Find the email** (high and ultra leads, or any they choose). They do this with the Apollo extension in their own Chrome;
   the README section "Find emails and phone numbers with Apollo" has the setup. On the recruiter's LinkedIn profile they open
   Apollo, reveal the email, and paste it here.
   - Credits are limited, so go in tier order: ultra, then high. A phone number is worth a reveal only for ultra leads.
   - Out of credits: wait for the monthly reset, use a paid plan, or stay with the LinkedIn request. Do not suggest extra
     Apollo accounts; Apollo's terms forbid them and it may close the account.
   - No email found: stay with the LinkedIn request. Do not guess addresses.

4. **CV.** `cv JOB` shows which CV this job gets. If another of their CVs fits better, suggest it: `set JOB --cv NAME`.
   Only if `cv_tweaks` is not `none`, and a change would really help for this job:
   1. Write the tweaks to `data/tweaks.yaml`, copying skills and bullets exactly from `cv/base.yaml`. Keys: `title`,
      `skills_first`, `add_skills`, and at level `full` also `summary`, `bullets_first`, `hide_bullets`. Use the job's
      "my_title" as the title, so CV and email match. A new summary may only restate facts already on the CV.
   2. `cv JOB --tweaks data/tweaks.yaml` builds it and lists the changes. Read the PDF: check the layout and page count.
   3. Show them every change and `open` the PDF. After a clear yes: `cv JOB --approve`. If they say no: `cv JOB --reset`.
   If the tool refuses a tweak, it is outside their limit. Do not raise the limit yourself; ask.

5. **Draft.** `draft JOB --email X` previews it. Read it as the recruiter would: right name, right role, nothing untrue, same
   title in the subject and body. Show it to them and fix the profile or template if something is off.
   Ask "Shall I save this draft?" and wait for a yes for this email; then add `--save`. It goes to Gmail Drafts with the CV attached.
   Without Gmail set up, give them the text to copy, and remind them to attach the CV.

6. **Send.** They open Gmail Drafts, read it once more and press Send. Then: `mark JOB sent`.

7. **Ultra leads:** suggest also calling, once, in working hours, if they revealed a number in Apollo or it is on the profile.

Finish with who was contacted, what is waiting on them, and that the list is in `data/leads.csv`.
