# Worklight Lite

**One private page that tells you what to do today.**

Worklight Lite is a skill for Claude Code. It reads your work tools, such as Jira, your calendar, meeting notes and Discord. Then it builds one page with:

- your tasks in order, each with the reason, the steps and links
- today's meetings, and who you are waiting for
- what was decided, and what comes later

It only reads. It never sends a message for you.

![The daily brief, with made-up data](docs/brief.png)

## How it works

![Do these once: install, start the setup, check the page. Do this every day: get your brief.](docs/steps.png)

### Before you start

You need:

- [Claude Code](https://code.claude.com/docs/en/overview), signed in with a paid claude.ai plan
- Jira and Google Calendar. Designers also need Figma, and developers and team leads need GitHub. The setup helps you [connect them](docs/help.md#connect-your-tools).
- Python 3 and Git
- Google Chrome with the Claude in Chrome extension, for Discord ([how to set it up](docs/help.md#set-up-discord))

### 1. Install

Copy this into your terminal:

```bash
git clone https://github.com/milosdostanic-cyber/worklight-lite.git ~/.claude/skills/worklight-lite
```

### 2. Start the setup

Open Claude Code:

```bash
claude --chrome
```

Then type:

```text
/worklight-lite
```

Claude looks at the tools you have connected. It finds your projects, your team and your channels, and gives you a link to a setup page.

### 3. Check the page

Most of it is filled in. Change what is wrong, press **Copy my answers**, and paste them into the same Claude chat. Claude tests your tools and tells you when it is ready.

![The setup page, with made-up data](docs/setup.png)

### 4. Get your brief

Type `/worklight-lite` again. Claude gives you the link to your page. Do this every morning, the link does not change.

**Only want to look first?** Type `/worklight-lite demo`. It uses made-up data and needs no work tools.

## Commands

The buttons on your page copy these for you. You can also type them.

| Command | What it does |
|---|---|
| `/worklight-lite` | Makes today's brief |
| `/worklight-lite list` | Shows today's tasks and their ids |
| `/worklight-lite start <id>` | Starts work on a task with Claude |
| `/worklight-lite check <id>` | Checks if a task is done |
| `/worklight-lite done <id>` | Marks a task as done |
| `/worklight-lite setup` | Changes your team, channels or tools |

## Good to know

- Your page is private, and your settings stay on your computer. [More about your data](docs/help.md#your-data)
- This is an early version. No new user has done the full setup yet, so tell me what breaks.
- Something does not work? See [Help](docs/help.md).

[MIT license](LICENSE)
