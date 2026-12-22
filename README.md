# Instahyre Autopilot

**From a new job on Instahyre to an email in the recruiter's inbox, guided by Claude Code.**

Most job automation stops at clicking Apply. This one goes further: it learns what you want from your CV, scores each Instahyre
job, applies to the ones you approve, works out which are worth extra effort, and helps you reach the recruiter with a
personal LinkedIn note and a tailored email.

There is no app to learn. You open this folder in Claude Code and type `/setup`.

<img src="docs/images/workflow.png" alt="Workflow: Claude reads your CV, scores jobs, applies on Instahyre and drafts the email. You correct, pick jobs, connect on LinkedIn and press Send." width="540">

*It works with Instahyre only. This is an unofficial personal project, not made, approved or supported by Instahyre, LinkedIn or
Apollo.*

| You type | What happens |
|---|---|
| `/setup` | Once: Claude fills in your settings from your CV, you correct them, and it connects Instahyre and Gmail |
| `/find-jobs` | Claude scores new Instahyre jobs, then clicks Apply on the ones you approve |
| `/outreach` | Claude helps you find the recruiter and writes the note. You click Connect on LinkedIn, and you send the email from Gmail |

**You stay in control.** Claude asks before applying. You click Connect on LinkedIn, and you press Send in Gmail.

## What you need

- A Mac with macOS 13 or newer. Linux may work; Windows is not supported yet.
- [Google Chrome](https://www.google.com/chrome/) and [Python 3.9 or newer](https://www.python.org/downloads/)
- **Claude Code** (required, see step 1). It needs a paid Claude plan or an Anthropic Console account; the free Claude plan does not
  include it
- An Instahyre account with your profile filled in, a LinkedIn account and a Gmail account
- Optional: a free [Apollo.io](https://www.apollo.io) account, to find recruiter emails and phone numbers

## Step 1: Install Claude Code

Claude Code is the assistant that runs this project, so it is required.

1. Open the **Terminal** app (press Cmd+Space, type "Terminal", press Enter).
2. Paste this and press Enter:
   ```bash
   curl -fsSL https://claude.ai/install.sh | bash
   ```
3. Close Terminal, open it again, and check that it works:
   ```bash
   claude --version
   ```
4. Start it and log in with your Claude account in the browser page that opens:
   ```bash
   claude
   ```
   Type `/exit` to leave.

Prefer an app with windows? The Claude desktop app includes Claude Code in its **Code** tab. Current instructions for both:
[code.claude.com/docs](https://code.claude.com/docs/en/quickstart).

<!-- PHOTO 1: docs/images/01-claude-code-login.png -->

## Step 2: Download this project

Click the green **Code** button on this page, then **Download ZIP**, and unzip it into your home folder.
Do not put it in Documents or Desktop if you use iCloud: your logins and data would be uploaded with it.

If you use git, clone it instead.

<!-- PHOTO 2: docs/images/02-download-zip.png -->

## Step 3: Open it and run setup

1. In Terminal, type `cd ` (with a space), drag the project folder into the window, and press Enter.
2. Type `claude` and press Enter. Choose to trust the folder when asked.
3. Type `/setup` and press Enter.

Setup takes about 15 minutes. **Claude fills in almost everything from your CV. You only check it and correct it.**

1. You put your CV as a PDF in the `cv` folder: one, or several for different roles.
2. Claude reads it and works out your skills, experience, target roles, cities, salary bars and wording. It shows you one table
   that marks each value as **from your CV**, **a guess** or **a default**. Say what to change in plain words, such as "add
   Pune" or "I don't want lead roles". If it is right, say "looks good".
3. You read and confirm your LinkedIn note and email (see below).
4. You create a Gmail **app password**, a 16-letter code that lets the tool save drafts. You type it into a file yourself. **Never
   paste a password into the chat.**
5. You log in to Instahyre once, in the tool's own Chrome window

### Your CV: one, several, or adjusted per job

**If you just add one PDF, everything works with no further settings.** Add several and Claude matches each to a role by reading it.

| Choice | What you do | What recruiters get |
|---|---|---|
| **One CV (default)** | Put one PDF in the `cv` folder | That PDF, unchanged, for every job |
| **Several CVs** | Add one per role, such as `ai.pdf`, `backend.pdf`, `frontend.pdf` | The one that matches the job title, or your default |
| **Tweaks per job** | Pick how much Claude may change, and confirm each result | A copy adjusted for that job |

You can combine them, and change your mind any time: tell Claude "use my backend CV for this one" or "stop changing my CV".

**You set the limit on tweaks** in `config.yaml`:

| Level | Claude may change |
|---|---|
| `none` (default) | Nothing |
| `light` | Your title, the order of your skills, and add skills from a list you wrote |
| `full` | All of that, plus the summary, and moving or hiding bullet points |

- At most 4 changes and 2 added skills per CV, unless you change those numbers.
- Claude can add only skills you listed as true. It can't add jobs, bullet points or new skills of its own.
- You see every change and the finished PDF, and it's attached only after you say yes.
- A tweaked CV uses a plain, clean layout, not the design of your original PDF.
- This is the CV attached to your **emails**. On Instahyre, recruiters see the CV on your Instahyre profile.

### You confirm every word

Claude writes your note and email from your CV. Recruiters will read them, so nothing is used until you say yes.

1. **In setup:** Claude shows the full LinkedIn note and one full email for each kind of role you want. Check that every fact is
   true, that it sounds like you, and that nothing important is missing.
2. **Ask for changes in plain words,** such as "make it shorter" or "don't mention my notice period". Claude shows it again.
3. **Say yes.** The tool locks that wording. If it changes later, you are asked to confirm again.
4. **For each recruiter:** you see the finished note or email, with their name and the job filled in, before it is used.

An email looks like this. The parts in capitals come from your CV and answers:

> **Subject:** Application for Backend Engineer at Acme | Backend Engineer | IMMEDIATE JOINER
>
> Hi Asha,
>
> I'm applying for the Backend Engineer role at Acme. I'm a Backend Engineer with 5+ years of experience. I CAN JOIN
> IMMEDIATELY.
>
> YOUR WORK, GROUPED BY COMPANY, IN TWO OR THREE POINTS EACH
>
> Education: YOUR DEGREE AND UNIVERSITY\
> Skills: YOUR SKILLS
>
> My CV is attached. I'd be glad to talk whenever suits you.
>
> Best,\
> YOUR NAME, PHONE AND LINKEDIN

<!-- PHOTO 3: docs/images/03-setup.png -->
<!-- PHOTO 4: docs/images/04-gmail-app-password.png -->
<!-- PHOTO 5: docs/images/05-instahyre-login.png -->

## Step 4: Apply on Instahyre

Type `/find-jobs`. **Claude does the clicking here, after you say yes.**

1. Claude opens your Instahyre job list in the tool's own Chrome window and reads the new jobs. It clicks nothing yet.
2. It shows you a table: company, role, tier, fit, salary and the reason.
3. You answer in plain words, for example `apply to 1, 3 and 4` or `apply to all of these`.
4. For each job you approved, Claude opens it and clicks **Apply**. You can watch it happen.
5. Claude reports each result: applied, not confirmed (check your **Applied** tab on Instahyre), or failed.
6. For jobs in the wrong field, Claude asks if it should click **Not interested**, so they stop showing up.

<!-- PHOTO 6: docs/images/06-job-table.png -->
<!-- PHOTO 7: docs/images/07-instahyre-applied.png -->

### Find new jobs every day (optional)

Tell Claude, for example, "check for new jobs every night at 2". When you next open Claude Code and type `/find-jobs`, the scored
list is ready.

- **It only reads and scores.** It never applies, dismisses or contacts anyone while you're away. You still approve each job.
- It's off until you ask for it, and it works on a Mac. To stop it, tell Claude "turn off the daily scan".
- If the Mac is asleep at that time, the scan runs when it next wakes up. If it's shut down, that day is skipped.
- Keep this folder in your home folder. macOS blocks scheduled jobs from Documents, Desktop and Downloads.
- A Chrome window opens during the scan. If Instahyre has logged you out, the scan stops, and Claude helps you log in again.

## Step 5: Connect with the recruiter on LinkedIn

Type `/outreach`. **You do the clicking here**, because LinkedIn restricts accounts that send automated requests.

1. Claude takes the best job you applied to and opens a LinkedIn search for its recruiter in your normal browser.
2. You open the right person's profile and paste the link into the chat.
3. Claude gives you a short note, for example:
   > Hi Asha, I applied for the Senior Backend Engineer role at Acme. I'm a software engineer (5 years: React, Java). Would be
   > glad to connect.
4. On the profile, click **Connect**. If you don't see it, click **More**, then **Connect**.
5. Click **Add a note**, paste it, and click **Send**.
6. Tell Claude `sent`.

### Free LinkedIn account, or the note doesn't work?

Free accounts can add a note to only a few requests each month. **Send the request without a note instead:**

1. Close the Premium offer or error, and click **Connect** again.
2. Click **Send without a note**.
3. Tell Claude `sent without a note`.
4. When the recruiter accepts, type `/outreach` again. Claude gives you the same text to send as a normal message.

If you have run out for the month, tell Claude "stop using notes". Claude saves notes for your best leads when you have only a
few left.

<!-- PHOTO 8: docs/images/08-linkedin-add-note.png -->
<!-- PHOTO 9: docs/images/09-linkedin-without-note.png -->

## Step 6: Email the recruiter

Claude continues with this for High and Ultra jobs, or any job you choose.

1. Find the recruiter's email with Apollo (next section).
2. Paste the email into the chat.
3. Claude picks the CV for this job, or shows you an adjusted copy to confirm if you turned tweaks on.
4. Claude shows you the full email. When you approve it, it's saved in Gmail Drafts with your CV attached.
5. Open Gmail Drafts, read it once more, and press **Send**.

No email found? The LinkedIn request is enough. Claude never guesses an address.

<!-- PHOTO 10: docs/images/10-gmail-draft.png -->

### Find emails and phone numbers with Apollo

Apollo.io is a contact database with a Chrome extension that works on LinkedIn profiles. It's a separate service, and you use it
yourself in your normal Chrome.

**Set it up once (about 5 minutes)**

1. Create an account at [apollo.io](https://www.apollo.io). There is a free plan.
2. Install the [Apollo Chrome extension](https://www.apollo.io/product/chrome-extension) and log in to it.
3. Click the puzzle icon in Chrome's toolbar and pin Apollo, so it's easy to find.

**For each recruiter**

1. Open their LinkedIn profile. Claude gives you the link.
2. Open Apollo: click its tab at the edge of the page, or its icon in the toolbar.
3. Click the button that shows the **email**, and paste the email into the chat.
4. For an Ultra lead, click the button that shows the **phone number** too, and call them.

Apollo changes its button names now and then. Look for words like "access email" or "reveal".

**Make your free credits last**

- Each reveal uses credits. The free plan gives you a limited number, and unused credits don't carry over to the next cycle.
  Your balance is in your Apollo account settings.
- Reveal emails for Ultra leads first, then High. Reveal phone numbers only for Ultra.
- Look on the LinkedIn profile first. Some recruiters post their email there, which costs nothing.
- Use one account. Apollo's [terms](https://www.apollo.io/terms) don't allow several accounts to get more free credits, and it can
  close them.
- Out of credits? The LinkedIn request still works without an email.

Not everyone is in Apollo, and some details are out of date. If an email bounces, don't try to guess another one.

<!-- PHOTO 11: docs/images/11-apollo-install.png -->
<!-- PHOTO 12: docs/images/12-apollo-reveal.png -->

## What it looks for

Claude guesses these from your CV during `/setup`, and you correct them. Check the guesses with care: your CV shows what you have
done, not what you want next. Claude always asks for your notice period, because CVs rarely say it.

| Setting | Example | How it is used |
|---|---|---|
| Roles you want | Backend, full stack | Matching titles earn 25 fit points, and set your title in the email |
| Roles you never want | QA, support | Flagged as the wrong field |
| Experience the posting asks for | 4 to 8 years | Up to 20 fit points |
| Cities and work mode | Pune, Bangalore, remote | 5 fit points for the city; Claude checks the work mode |
| Seniority and company type | Hands-on senior, product companies | Claude reads each description and corrects the score |
| Salary | 23L is worth extra effort, 25L is exciting | Sets the High and Ultra bars |
| Must have, and avoid | Mostly coding; no night shifts | Moves a job to "not sure" or "not recommended" |

Changed your mind? Tell Claude, for example "I only want remote roles now", and it updates your settings. You can
also edit `profile.yaml` and `config.yaml` yourself.

## How leads are ranked

Every job gets a tier, so your effort goes to the best ones.

| Tier | What you do |
|---|---|
| **Ultra** | Connect on LinkedIn, email, and call if you can find a number |
| **High** | Connect on LinkedIn and email |
| **Medium** | Connect on LinkedIn |
| **Low** | Apply only |

### The five questions

1. **Is it the right field?** A tester or designer job is flagged before ranking, and Claude asks if you want to dismiss it.
2. **How well does it fit you?** A score out of 100: skills 40, role 25, experience 20, domain 10, location 5. Claude then
   reads the description and corrects it.
3. **What does it pay?** From the posting if it says so. Otherwise it is Claude's estimate, and is marked "estimate".
4. **Is the same job on LinkedIn, and how old is it?** Instahyre shows no posting date, so the date comes from LinkedIn. A
   fresh post means they are hiring now.
5. **Who is the recruiter?** Someone who works **at the hiring company** is close to the decision. An **agency** recruiter
   handles many companies. If the job is not on LinkedIn, finding the in-house recruiter there counts as a good sign
   instead of the date. An agency recruiter does not.

### The bars

| | Fit | Salary | Posted on LinkedIn | Or, if it is not on LinkedIn |
|---|---|---|---|---|
| **Ultra** | 80+ | 25L+ | within 7 days | in-house recruiter found on LinkedIn |
| **High** | 70+ | 23L+ | within 14 days | in-house recruiter found on LinkedIn |
| **Medium** | 60+ | any | within 21 days | any recruiter |
| **Low** | below 60 | any | or older than 21 days | |

A job must pass every bar in its row. You can change the numbers in `config.yaml`.

### Examples

These are made-up jobs for someone who wants senior backend roles.

| Job | Fit | Salary | On LinkedIn? | Recruiter | Tier | Why |
|---|---|---|---|---|---|---|
| Senior Backend Engineer, payments company | 92 | 35L | Yes, 3 days ago | Agency | **Ultra** | Passes every bar. A fresh post is enough, even with an agency |
| The same job, posted earlier | 92 | 35L | Yes, 10 days ago | Agency | **High** | Too old for Ultra |
| Backend Engineer, startup | 88 | 30L | No | In-house, profile found | **Ultra** | The in-house recruiter stands in for the date |
| The same job, through an agency | 88 | 30L | No | Agency, profile found | **Medium** | No date, and an agency does not count |
| The same job, recruiter not found | 88 | 30L | No | In-house, no profile | **Medium** | Moves up once the profile is found |
| Full Stack Engineer, product company | 74 | 28L | Yes, 2 days ago | In-house | **High** | Good, but fit is below 80 |
| Senior Backend Engineer, service company | 90 | 18L | Yes, 2 days ago | In-house | **Medium** | Pay is below 23L |
| Lead Backend Engineer, big tech | 95 | 40L | Yes, 30 days ago | In-house | **Low** | Older than 21 days, probably filled |
| Data Engineer | 45 | 30L | Yes, 1 day ago | In-house | **Low** | Fit is below 60 |
| QA Automation Engineer | - | - | - | - | **Flagged** | Different field; Claude asks before dismissing it |

Most jobs start at **Medium** and move up during `/outreach`, when Claude finds the LinkedIn post or the recruiter's profile.
Claude always shows the reason, for example: `why medium: 18L is below 23L`.

## Your privacy

- Passwords, CV, logins and job list stay in this folder and are excluded from git.
- Claude reads your CV and the job postings to help you, so that text goes to Anthropic, as with any Claude chat.
- Do not share your copy of the folder. It holds your logged-in Chrome session.
- To remove everything, delete the folder and delete the app password in your Google account.

## Please read before using

- Instahyre and LinkedIn set their own rules on automated tools, and may limit accounts that break them. This tool clicks
  Apply on Instahyre for jobs you approve. It never connects or messages on LinkedIn. Automatic recruiter lookup on
  LinkedIn is off unless you turn it on. You use the tool at your own risk.
- Contact recruiters only about jobs that fit you, and stop if someone asks you to.
- Keep every claim in your profile true.

## Problems

Type `/setup` again, or tell Claude what went wrong. It checks each part and fixes what is missing.
