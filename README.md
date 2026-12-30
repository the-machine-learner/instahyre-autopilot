# Instahyre Autopilot

**It job-hunts on Instahyre every night. You wake up to recruiter emails that are ready to send.**

Most job automation stops at clicking Apply. This one runs on a schedule and goes all the way to the recruiter:

1. **Finds** new jobs on Instahyre and **scores** them against your CV and what you want
2. **Applies** to the good ones
3. **Finds the recruiter** on LinkedIn and **connects** with a personal note
4. **Writes the email** in Gmail, with the right CV attached

Your part in the morning: find the recruiter's email with Apollo, and press Send.

You set it up by talking to Claude Code. Open this folder in it and type `/setup`.

<img src="docs/images/workflow.png" alt="Every night it finds, scores and applies to jobs, connects with recruiters on LinkedIn and drafts emails. In the morning you find the address and press Send." width="540">

*It works with Instahyre only. This is an unofficial personal project, not made, approved or supported by Instahyre, LinkedIn or
Apollo.*

| You type | What happens |
|---|---|
| `/setup` | Once: Claude fills in your settings from your CV, you correct them, and choose whether to turn autopilot on |
| `/find-jobs` | See what last night's run did, or look for jobs right now |
| `/outreach` | Go through the best leads and finish the emails |

**You choose how much it does alone.** Autopilot is off until you say yes in setup.

| | Applies on Instahyre | Connects on LinkedIn | Sends the email |
|---|---|---|---|
| **Autopilot, everything** | By itself, every night | By itself | You |
| **Autopilot, applying only** | By itself, every night | You click, Claude writes the note | You |
| **Guided** | After you approve each job | You click, Claude writes the note | You |

## What you need

- A Mac with macOS 13 or newer. Linux may work; Windows is not supported yet.
- **A Claude account that includes Claude Code** (step 1 installs Claude Code itself): a paid Claude plan or an
  Anthropic Console account. The free Claude plan does not include it
- About 1 GB of free space and an internet connection
- An Instahyre account with your profile filled in, a LinkedIn account and a Gmail account
- Optional: a free [Apollo.io](https://www.apollo.io) account, to find recruiter emails and phone numbers

You do **not** need Python, Docker, git, Homebrew, Google Chrome or an administrator password. The installer brings what is missing.

## Step 1: Install everything with one line

1. Open the **Terminal** app (press Cmd+Space, type "Terminal", press Enter).
2. Paste this and press Enter. It takes 2 to 5 minutes:
   ```bash
   curl -fsSL https://raw.githubusercontent.com/the-machine-learner/instahyre-autopilot/main/install.sh | bash
   ```
3. Wait for `Everything is installed.` If you see `STOPPED:` instead, the same line says what to do. Running the command again
   is always safe, and it never overwrites your files.

<!-- PHOTO 1: docs/images/01-install.png -->

| What it installs | Where | When |
|---|---|---|
| This project | `instahyre-autopilot` in your home folder | Always |
| A private copy of Python and two packages | Inside the project folder | Always. It does not touch any Python you have |
| A private browser | Inside the project folder | Only if Google Chrome is missing |
| Claude Code, with [Anthropic's own installer](https://code.claude.com/docs/en/setup) | Your home folder | Only if it is missing |

You can read [install.sh](install.sh) and [setup.sh](setup.sh) first. If you prefer to do it by hand, install Claude Code, download
this project into your home folder and run `./setup.sh` in it. Keep it out of Documents and Desktop if you use iCloud: your logins and
data would be uploaded with it.

## Step 2: Start Claude

1. Paste the line the installer shows at the end and press Enter. It looks like this:
   ```bash
   cd ~/instahyre-autopilot && ~/.local/bin/claude /setup
   ```
2. The first time, log in with your Claude account in the browser page that opens, and say yes when it asks if you trust the folder.

To remove everything later, tell Claude to turn the schedule off, then delete the `instahyre-autopilot` folder.

<!-- PHOTO 2: docs/images/02-start-claude.png -->

## Step 3: Answer Claude's setup questions

Setup starts by itself after step 2. If it does not, type `/setup` and press Enter. It takes about 15 minutes. **Claude fills in almost everything from your CV. You only check it and correct it.**

1. You put your CV as a PDF in the `cv` folder: one, or several for different roles.
2. Claude reads it and works out your skills, experience, target roles, cities, salary bars and wording. It shows you one table
   that marks each value as **from your CV**, **a guess** or **a default**. Say what to change in plain words, such as "add
   Pune" or "I don't want lead roles". If it is right, say "looks good".
3. You read and confirm your LinkedIn note and email (see below).
4. You create a Gmail **app password**, a 16-letter code that lets the tool save drafts. You type it into a file yourself. **Never
   paste a password into the chat.**
5. You log in to Instahyre once, in the tool's own browser window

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
4. **For each recruiter:** autopilot fills your confirmed wording with their name and the job. You read every email before you send
   it. With autopilot off, you also see each note before it goes out.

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

## Step 4: Turn on autopilot

At the end of `/setup`, Claude explains autopilot and asks if you want it. It then does one job while you watch, and asks what time
to run every day, for example 2:00 AM.

**What each run does**

1. Opens your Instahyre list and reads the new jobs.
2. Scores each one. A quick Claude check also reads the description, estimates the salary and looks for things you want to avoid.
3. Clicks **Apply** on the jobs that pass your bars, best first, up to 10 a day.
4. Looks for the same job and the recruiter on LinkedIn, and clicks **Connect** with your note. If LinkedIn has no notes left, as
   often happens on free accounts, it **sends the request without a note**.
5. For High and Ultra leads, it saves an email in Gmail Drafts with your CV attached, and the recruiter's LinkedIn link at the top.

**What it never does:** send an email, apply to a job you already applied to, click Not interested, or use wording you haven't
confirmed. Jobs in the wrong field or on your avoid list are left for you to decide.

**Keep in mind**

- It works on a Mac that is awake: plugged in, with the lid open. If the Mac sleeps, the run starts when it wakes up. Claude can
  show you how to make the Mac wake itself.
- Keep this folder in your home folder. macOS blocks scheduled jobs from Documents, Desktop and Downloads.
- A browser window opens during the run. If a site has logged you out, Claude helps you log in again.
- To stop, tell Claude "turn off autopilot".

<!-- PHOTO 6: docs/images/06-autopilot-run.png -->
<!-- PHOTO 7: docs/images/07-instahyre-applied.png -->

### Prefer to approve each job?

Leave autopilot off and type `/find-jobs`. Claude shows a table with the tier, fit, salary and reason for each job. Answer in plain
words, such as `apply to 1, 3 and 4`, and it applies to those. You can still have a nightly scan that only reads and scores.

## Step 5: Connect on LinkedIn

**With LinkedIn automation on, this is already done.** Type `/find-jobs` to see who it connected with.

**If you turned it off,** type `/outreach`, and for each recruiter:

1. Claude opens a LinkedIn search. You open the right profile and paste its link into the chat.
2. Claude gives you the note, for example:
   > Hi Asha, I applied for the Senior Backend Engineer role at Acme. I'm a software engineer (5 years: React, Java). Would be
   > glad to connect.
3. Click **Connect** (or **More**, then **Connect**), then **Add a note**, paste it, and click **Send**.
4. No notes left? Click **Connect** again and choose **Send without a note**.

**When someone invited without a note accepts,** type `/outreach`. Claude gives you the same text to send as a normal message.

<!-- PHOTO 8: docs/images/08-linkedin-connected.png -->
<!-- PHOTO 9: docs/images/09-linkedin-without-note.png -->

## Step 6: Send the emails

This is your part each morning. It takes a minute or two per recruiter.

1. Open **Gmail Drafts**. Each draft starts with its tier, the recruiter's LinkedIn link and the Instahyre job link.
2. Open the LinkedIn link and find the email with Apollo (next section).
3. Put the address in the **To** field and delete the lines at the top, down to the dashes.
4. Read it once more and press **Send**.

You can also type `/outreach` and paste the email there. Claude then shows you the finished email and saves it with the address filled in.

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

- **Your accounts could be restricted.** LinkedIn does not allow automated tools, and Instahyre may not either. Autopilot and LinkedIn
  automation are off until you turn them on, with limits of 10 a day. Keep the limits low. You use this at your own risk.
- Contact recruiters only about jobs that fit you, and stop if someone asks you to.
- Keep every claim in your profile true.

## Problems

Type `/setup` again, or tell Claude what went wrong. It checks each part and fixes what is missing.
