# worklight-lite

A [Claude Code](https://code.claude.com/docs/en/overview) skill that turns GitHub, Jira, Discord, your calendar and meeting notes into one ordered list of work for today.

Python 3 standard library only. No server, no bot, no API key.

## Install

```bash
git clone https://github.com/milosdostanic-cyber/worklight-lite.git ~/.claude/skills/worklight-lite
gh auth login     # skip if you are signed in
claude --chrome   # --chrome is only for Discord
```

Needs Claude Code on a paid claude.ai plan, Python 3, Git, `gh`, Jira and Google Calendar.

## First run

```text
> /worklight-lite                  first run starts the setup
  finds your connected tools, repos, team and channels
  → link to a setup page, already filled in

  fix what is wrong, press "Copy my answers", paste:

> /worklight-lite answers {...}
  tests each source, writes ~/.worklight-lite/config.json

> /worklight-lite                  every morning
  → link to your page, always the same one
```

To try it with made-up data and no setup, run `/worklight-lite demo`.

## Commands

| Command | What it does |
|---|---|
| `/worklight-lite` | Build today's brief |
| `/worklight-lite list` | List today's tasks and ids |
| `/worklight-lite start <id>` | Read the ticket and links, ask you a few questions, show a plan, do the work |
| `/worklight-lite check <id>` | Look for proof in the ticket, pull request and messages that the task is done |
| `/worklight-lite done <id>` | Mark it done on the open page |
| `/worklight-lite setup` | Change team, channels, repos or tools |

## What it reads

| Source | Access | Takes |
|---|---|---|
| GitHub | `gh` | Review requests, your open pull requests, failing checks |
| Jira, Confluence | MCP | Your open issues, mentions, new comments, changed pages |
| Google Calendar | claude.ai connector | Meetings, who is away |
| Discord | Your own Chrome session | Requests, answers and decisions, only in chats you pick |
| Granola, Google Drive | MCP or connector, optional | Decisions and tasks from meeting notes |

Someone blocked by you comes first, then deadlines, then requests with a date. The full rules are in [`brief-prompt.md`](brief-prompt.md).

## How it works

```text
sources ──▶ Claude ──▶ data.json ──▶ build.py ──▶ one HTML file ──▶ private claude.ai page
```

```text
SKILL.md              what each command does
brief-prompt.md       what to read, how to order it, the data.json format
onboarding.md         the setup, step by step
build.py              data.json + template.html → page, stops on bad data
card.py               prints the record that ticks a card or a step
onboard.py            makes the setup page, checks and saves the answers
template.html         the page: HTML, CSS and JS in one file
sample/               made-up data for the demo

~/.worklight-lite/    your config.json, data.json and built pages, never in the repo
```

<details>
<summary>What the page looks like</summary>

![The daily brief, with made-up data](docs/brief.png)

</details>

## Change it

Build the page from sample data, without your tools or Claude:

```bash
cd ~/.claude/skills/worklight-lite
python3 build.py --data sample/data.json --config config.example.json --home /tmp/wl
open /tmp/wl/out/worklight-lite.html
```

Update with `git -C ~/.claude/skills/worklight-lite pull`. Issues and pull requests are welcome.

## Privacy

- Building the brief is read-only. It never comments, pushes or sends a message.
- `start` can change code, but only after you answer its questions. It asks before it posts anything.
- Links in the setup come from your own computer, never from the pasted text.
- The page is private in your claude.ai account until you share it.

## Status

Early version. No new user has done the full setup yet, so please [open an issue](https://github.com/milosdostanic-cyber/worklight-lite/issues) if it breaks. For connecting tools, Discord and known problems, see [docs/help.md](docs/help.md).

[MIT](LICENSE)
