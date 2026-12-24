# Worklight Lite

**Your work for today, on one private page.**

Worklight Lite is a [Claude Code](https://code.claude.com/docs/en/overview) skill. It reads Jira, your calendar, meeting notes, Discord and GitHub, then puts your work in order:

- pull requests that wait for your review, and who they block
- failing checks on your own pull requests
- bugs and tickets assigned to you
- what people asked you for in Discord or in a meeting
- decisions that change what you build

![The daily brief, with made-up data](docs/dev-brief.png)

## Quick start

![Do these once: install, start the setup, check the page. Do this every day: get your brief.](docs/dev-steps.png)

**What you need**

- Everyone: Claude Code with a paid claude.ai plan, Python 3, Git, Jira and Google Calendar.
- For Discord: [Chrome with the Claude extension](docs/help.md#set-up-discord), signed in to Discord in that Chrome.
- Developers and team leads: GitHub.
- Designers: Figma.

**1. Install**

Open the Terminal app, paste this line and press Enter:

```bash
git clone https://github.com/milosdostanic-cyber/worklight-lite.git ~/.claude/skills/worklight-lite
```

**2. Start the setup**

In the same Terminal window, start Claude Code with Chrome turned on:

```bash
claude --chrome
```

Choose the strongest model you have. We use Opus 5.6. Type this in Claude Code:

```text
/model opus
```

Then start:

```text
/worklight-lite
```

Claude reads the tools you have connected and finds your projects, team and channels. If a tool is missing, it helps you [connect it](docs/help.md#connect-your-tools).

Developers and team leads who are not signed in to GitHub yet: run `gh auth login` in the Terminal first.

**3. Check the page**

Claude gives you a link to a setup page. Fix what is wrong, press **Copy my answers**, and paste them into the same chat.

On this page you also pick whose Discord direct messages Claude may read. Nobody is picked until you do it.

![The setup page, with made-up data](docs/dev-setup.png)

**4. Get your brief**

When the setup is done, Claude offers to make your first brief. Say yes, and wait about 15 minutes.

## Every day

- **In the morning:** open a new session in Claude Code and run `/worklight-lite`. A new session is better than the old one, because the old chat only takes up space. It takes about 15 minutes, because Claude reads every source.
- **Later, for example before the daily:** run `/worklight-lite refresh`. It reads only what is new.
- **After each update:** reload the page. The link does not change, and the time next to **Refresh** shows which version you see.
- **Something is missing:** run `/worklight-lite add` and write the task, or give it a file. When a meeting has no notes, the page shows it and asks for them.

Use the **Code** tab in the Claude desktop app, or Claude Code in the Terminal. The Chat tab has not been tested.

**Only want to look?** Run `/worklight-lite demo`. It uses made-up data and needs no work tools.

## Commands

| Command | What it does |
|---|---|
| `/worklight-lite` | Builds today's brief from all sources |
| `/worklight-lite refresh` | Reads only what is new since the last update |
| `/worklight-lite add <text or file>` | Adds a task, or the notes of a meeting |
| `/worklight-lite list` | Lists today's tasks and their ids |
| `/worklight-lite start <id>` | Reads the ticket and its links, asks you a few questions, shows a plan, then does the work |
| `/worklight-lite check <id>` | Checks the ticket, the pull request and messages to see if the task is done |
| `/worklight-lite done <id>` | Reports finished work, so that one card updates on the open page |
| `/worklight-lite setup` | Changes your team, direct messages, channels, repositories or tools |

The buttons on the page copy these commands for you.

## How it works

Claude reads your tools and writes `data.json`. Then `build.py` makes one HTML page, and Claude uploads it as a private page to your claude.ai account.

There is no server and nothing to install with pip or npm. The scripts use only the Python standard library.

| To change | Edit |
|---|---|
| What goes into the brief, and in which order | `brief-prompt.md` |
| What each command does | `SKILL.md` |
| How the page looks | `template.html` |
| Your own team, channels and repositories | `~/.worklight-lite/config.json`, or run `setup` |

To test a change to the page without your work tools:

```bash
cd ~/.claude/skills/worklight-lite
python3 build.py --data sample/data.json --config config.example.json --home /tmp/worklight-demo
open /tmp/worklight-demo/out/worklight-lite.html
```

To update the skill, run `git -C ~/.claude/skills/worklight-lite pull`.

## Your data

- Making the brief only reads your tools. It never comments, pushes or sends a message.
- Claude opens only the Discord direct messages and channels you pick. No direct message is picked for you.
- Your settings and briefs are in `~/.worklight-lite`, not in this repository. The page is private in your claude.ai account.

## Good to know

- This is an early version, and few people have used it so far. Please [open an issue](https://github.com/milosdostanic-cyber/worklight-lite/issues) if something breaks.
- It also works for designers, product managers, QA and team leads. You pick your role in the setup.
- If something does not work, see [Help](docs/help.md).

[MIT license](LICENSE)
