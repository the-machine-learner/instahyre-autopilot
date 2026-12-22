# HR Outreach Tool

Find matching jobs on Instahyre, apply to the ones you approve, and contact the recruiter with a personal LinkedIn note and
a tailored email. **Claude Code guides you through every step in plain language.** There is no app to learn: you open this
folder in Claude Code and type `/setup`.

| You type | What happens |
|---|---|
| `/setup` | Once: Claude reads your CV, asks a few questions, and connects Instahyre and Gmail |
| `/find-jobs` | Claude scores new jobs, explains the matches, and applies to the ones you approve |
| `/outreach` | Claude finds the recruiter, writes the note and email, and saves the email as a Gmail draft |

**You stay in control.** Claude asks before applying. You click Connect on LinkedIn, and you press Send in Gmail.

## What you need

- A Mac with macOS 13 or newer. Linux may work; Windows is not supported yet.
- [Google Chrome](https://www.google.com/chrome/) and [Python 3.9 or newer](https://www.python.org/downloads/)
- **Claude Code** (required, see step 1). It needs a paid Claude plan or an Anthropic Console account; the free Claude plan does not
  include it
- An Instahyre account with your profile filled in, a LinkedIn account and a Gmail account
- Optional: a free [Apollo.io](https://www.apollo.io) account, to look up recruiter emails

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

Setup takes about 20 minutes. Claude helps you with:

1. Your CV, saved as a PDF in the `cv` folder
2. Your skills, target roles and salary bar
3. A Gmail **app password**, a 16-letter code that lets the tool save drafts. You type it into a file yourself. **Never
   paste a password into the chat.**
4. Logging in to Instahyre once, in the tool's own Chrome window

<!-- PHOTO 3: docs/images/03-setup.png -->
<!-- PHOTO 4: docs/images/04-gmail-app-password.png -->
<!-- PHOTO 5: docs/images/05-instahyre-login.png -->

## Step 4: Find jobs

Type `/find-jobs`. Claude shows a table of matches and asks which ones to apply to.

<!-- PHOTO 6: docs/images/06-job-table.png -->

## Step 5: Contact recruiters

Type `/outreach`. For each recruiter:

1. Claude opens their LinkedIn profile and gives you the note. You click **Connect > Add a note**, paste it, and send.
2. You open the Apollo extension on that profile, get the email, and paste it into the chat.
3. Claude shows you the email, then saves it in Gmail Drafts with your CV attached.
4. You read it and press **Send**.

<!-- PHOTO 7: docs/images/07-linkedin-note.png -->
<!-- PHOTO 8: docs/images/08-apollo-email.png -->
<!-- PHOTO 9: docs/images/09-gmail-draft.png -->

## How leads are ranked

| Tier | Needs (you can change these in `config.yaml`) | What you do |
|---|---|---|
| Ultra | Fit 80+, 25L+, posted within 7 days | Note, email and a call |
| High | Fit 70+, 20L+, posted within 14 days | Note and email |
| Medium | Fit 60+ | Note |
| Low | Anything else | Apply only |

Fit is a score out of 100: skills 40, role 25, experience 20, domain 10, location 5. If the posting date is unknown, a job
stays at medium unless its recruiter works at the hiring company and you found them on LinkedIn.
Salaries marked "estimate" are Claude's guess, not the company's number.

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
