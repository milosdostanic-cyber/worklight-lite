# Worklight Lite

**Your reviews, failing checks and tickets for today, on one private page.**

Worklight Lite is a [Claude Code](https://code.claude.com/docs/en/overview) skill. It reads GitHub, Jira, your calendar, meeting notes and Discord, then puts your work in order:

- pull requests that wait for your review, and who they block
- failing checks on your own pull requests
- bugs and tickets assigned to you
- what people asked you for in Discord or in a meeting
- decisions that change what you build

![The daily brief, with made-up data](docs/brief.png)

## Quick start

![Do these once: install, start the setup, check the page. Do this every day: get your brief.](docs/steps.png)

You need Claude Code with a paid claude.ai plan, Python 3, Git, Jira, Google Calendar and GitHub. For Discord you also need [Chrome with the Claude extension](docs/help.md#set-up-discord).

**1. Install**

```bash
git clone https://github.com/milosdostanic-cyber/worklight-lite.git ~/.claude/skills/worklight-lite
```

**2. Start the setup**

```bash
gh auth login      # skip this if you are signed in
claude --chrome
```

Then, in Claude Code:

```text
/worklight-lite
```

Claude reads the tools you have connected and finds your repositories, projects, team and channels. If a tool is missing, it helps you [connect it](docs/help.md#connect-your-tools).

**3. Check the page**

Claude gives you a link to a setup page. Fix what is wrong, press **Copy my answers**, and paste them into the same chat.

![The setup page, with made-up data](docs/setup.png)

**4. Get your brief**

Run `/worklight-lite` again, every morning. The link to your page does not change.

**Only want to look?** Run `/worklight-lite demo`. It uses made-up data and needs no work tools.

## Commands

| Command | What it does |
|---|---|
| `/worklight-lite` | Builds today's brief |
| `/worklight-lite list` | Lists today's tasks and their ids |
| `/worklight-lite start <id>` | Reads the ticket and its links, asks you a few questions, shows a plan, then does the work |
| `/worklight-lite check <id>` | Checks the ticket, the pull request and messages to see if the task is done |
| `/worklight-lite done <id>` | Reports finished work, so the open page updates |
| `/worklight-lite setup` | Changes your team, channels, repositories or tools |

The buttons on the page copy these commands for you.

## How it works

```mermaid
flowchart LR
    A["Your tools"] -->|Claude reads| B["data.json"]
    B -->|build.py| C["Private page"]
```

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
- Claude opens only the Discord chats and channels you pick.
- Your settings and briefs are in `~/.worklight-lite`, not in this repository. The page is private in your claude.ai account.

## Good to know

- This is an early version. No new user has done the full setup yet, so please [open an issue](https://github.com/milosdostanic-cyber/worklight-lite/issues) if something breaks.
- It also works for designers, product managers, QA and team leads. You pick your role in the setup.
- If something does not work, see [Help](docs/help.md).

[MIT license](LICENSE)
