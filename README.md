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
2. What you are looking for: roles, experience, cities, salary and deal-breakers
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

## Tell it what you want

`/setup` asks what you are looking for before it scores anything. Your CV shows what you have done, not what you want next.

| Claude asks about | Example answer | How it is used |
|---|---|---|
| Roles you want | Backend, full stack | Matching titles earn 25 fit points, and set your title in the email |
| Roles you never want | QA, support | Flagged as the wrong field |
| Experience the posting asks for | 4 to 8 years | Up to 20 fit points |
| Cities and work mode | Pune, Bangalore, remote | 5 fit points for the city; Claude checks the work mode |
| Seniority and company type | Hands-on senior, product companies | Claude reads each description and corrects the score |
| Salary | 23L is worth extra effort, 25L is exciting | Sets the High and Ultra bars |
| Must have, and avoid | Mostly coding; no night shifts | Moves a job to "not sure" or "not recommended" |

Changed your mind? Tell Claude, for example "I only want remote roles now", and it updates your settings.

## How leads are ranked

Every job gets a tier, so your effort goes to the best ones.

| Tier | What you do |
|---|---|
| **Ultra** | LinkedIn note, email, and a call if you can find a number |
| **High** | LinkedIn note and email |
| **Medium** | LinkedIn note |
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
