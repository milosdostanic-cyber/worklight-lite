# Worklight Lite

Worklight Lite is a Claude Code skill. It reads your work tools and builds one private page for your day.

The page shows:

- **Today and Week:** your tasks in order, with the reason, the steps and links.
- **Meetings and Waiting on others:** next to your tasks.
- **Context:** what was decided, what to check, what comes later and who is away.

It is the short version of Worklight. It has no strategy page and no standup text. Everything is in English.

## Quick start

1. Check that you have what is listed in [Before you start](#before-you-start).
2. This repository is private, so ask its owner for access first. Then clone it into your Claude Code skills folder:

   ```bash
   git clone https://github.com/milosdostanic-cyber/worklight-lite.git ~/.claude/skills/worklight-lite
   ```

3. Start `claude --chrome` and type:

   ```text
   /worklight-lite
   ```

The first time, it runs the setup. When that ends, it tells you how to make your brief.

To only look around first, type `/worklight-lite demo`, or `/worklight-lite demo setup` for the setup page. Both use made-up data and need no tools.

## How the setup works

You do it once. It takes a few minutes.

1. **Claude looks around by itself.** It sees which tools you already have connected, such as Jira, Google Calendar, Granola, GitHub or Figma. From them it finds your projects, who works with you, who the team leads are and which Discord channels exist. It only reads. The default project is Hydra.
2. **You check it on the setup page.** Claude gives you a link to a private page. Most of it is filled in, and you can change all of it:
   - you and your role
   - your tools: which are connected, which to use, and which to connect
   - your team, the team leads, and whose one-to-one messages with you Claude can read
   - the Discord channels to follow, such as general, product support, QA, backend, frontend, AI research or design
   - Jira projects and Confluence spaces
   - where your meeting notes come from (you can pick more than one), Figma files and repositories
   - your work folder
3. **You press Copy my answers and paste them into the Claude chat.** If you picked a tool that is not connected, Claude helps you connect it. You sign in yourself.
4. **Claude tests each source,** saves your answers and shows you the commands.

To change something later, type `/worklight-lite setup`. The page opens with your saved answers.

## Before you start

You need:

- **Claude Code**, a recent version. Run `claude update` to get it.
- **A claude.ai account on a Pro, Max, Team or Enterprise plan.** Sign in with `/login`. An API key cannot create the page.
- **Python 3** and **Git**.
- **Google Chrome** with the Claude in Chrome extension, for Discord.

## Connect your tools

The onboarding does this with you. Use these steps only if you want to do it yourself.

| Your role | Required | Recommended |
|---|---|---|
| Product designer | Atlassian (Jira and Confluence), Google Calendar, Discord, Figma | Granola, Google Drive |
| Product manager | Atlassian, Google Calendar, Discord | Granola, Google Drive, Figma |
| Developer | Atlassian, Google Calendar, Discord, GitHub | Granola, Google Drive, Figma |
| QA | Atlassian, Google Calendar, Discord | GitHub, Granola, Google Drive |
| Team lead | Atlassian, Google Calendar, Discord, GitHub | Granola, Google Drive |

Run the commands in your terminal, not inside a Claude Code session.

**Google Calendar and Google Drive:** add them at <https://claude.ai/customize/connectors>.

**Atlassian**

```bash
claude mcp add --transport http --scope user atlassian https://mcp.atlassian.com/v2/mcp
```

**Figma**

```bash
claude plugin install figma@claude-plugins-official
```

**Granola**

```bash
claude mcp add --transport http --scope user granola https://mcp.granola.ai/mcp
```

**GitHub:** the easiest way is the GitHub CLI.

```bash
gh auth login
```

Then start `claude`, type `/mcp`, and sign in to each tool with your company account.

## Set up Discord

Claude opens Discord in your Chrome, in a new tab, with the account that is signed in there. You do not need a bot or a token.

1. Install the **Claude in Chrome** extension from the Chrome Web Store, and sign in with the same claude.ai account you use in Claude Code.
2. Open <https://discord.com/app> in Chrome and sign in. The Discord desktop app is not enough.
3. Start Claude Code with Chrome turned on:

   ```bash
   claude --chrome
   ```

4. Type `/chrome` and check that the extension is connected. Here you can also turn Chrome on by default.
5. When Claude asks to use discord.com, allow it.

Good to know:

- Claude reads only the people and channels you picked. It never sends a message.
- When Claude opens a chat, Discord can mark its messages as read.
- If Discord shows a sign-in page or a CAPTCHA, Claude stops there. Sign in yourself and run the command again.
- Check that your company and Discord's terms allow this.

## Daily use

| Command | What it does |
|---|---|
| `/worklight-lite` | Builds today's brief and updates your page |
| `/worklight-lite list` | Shows today's cards |
| `/worklight-lite start <id>` | Reads the sources for one card, asks a few questions, then does the work |
| `/worklight-lite check <id>` | Checks your tools to see if the card is done |
| `/worklight-lite done <id>` | Reports finished work, so the open page updates |
| `/worklight-lite setup` | Changes your team, channels or tools |
| `/worklight-lite demo` | Shows the page with made-up data. Add `setup` to see the setup page |

The buttons on the page copy these commands. Paste them into Claude Code.

To build it every morning, ask in the Claude desktop app: "Run /worklight-lite every working day at 9:00." The app must be open and the computer awake.

## Your data

- Your settings and briefs stay in `~/.worklight-lite`. They are not part of this repository.
- The page is a private artifact in your own claude.ai account. It holds work information, so think before you share it.
- Worklight Lite only reads your tools. It writes the page, its ticks and its own files.

## What has been tested

- The page was built from the sample data and checked in a browser.
- The author built a real brief with a personal version of the skill.
- The setup page was filled in with sample data, and the copied answers were read back and saved.
- The part that looks around and fills in the setup page was tried once with real accounts. The rest of the setup has not been tried by a new user yet.

## Problems

| Problem | What to do |
|---|---|
| You get no page link | Run `/status` and check that you use a claude.ai sign-in. Then run `/login`. |
| Discord does not open | Type `/chrome` and choose **Reconnect extension**. Then restart Chrome and Claude Code. |
| "These answers come from an older setup page" | Reload the setup page, check your answers and copy them again. |
| Someone is missing from your team | Type `/worklight-lite setup` and add them. |
| `data.json needs work` | Ask Claude to fix the listed fields and build again. |

## License

[MIT](LICENSE)
