# Help

[Back to the README](../README.md)

- [Something does not work](#something-does-not-work)
- [Set up Discord](#set-up-discord)
- [Connect your tools](#connect-your-tools)
- [Make the brief every morning](#make-the-brief-every-morning)
- [Your data](#your-data)
- [What has been tested](#what-has-been-tested)

## Something does not work

| Problem | What to do |
|---|---|
| You get no page link | Run `/status` and check that you use a claude.ai sign-in. Then run `/login`. |
| Discord does not open | Type `/chrome` and choose **Reconnect extension**. Then restart Chrome and Claude Code. |
| "These answers come from an older setup page" | Reload the setup page, check your answers and copy them again. |
| The page looks old after an update | Reload it, or open the link again. The time next to **Refresh** shows which version you see. |
| A task is missing | Run `/worklight-lite add` and write the task, or give it a file. |
| The brief takes long | A full brief takes about 15 minutes. Later in the day use `/worklight-lite refresh`. |
| Someone is missing from your team | Type `/worklight-lite setup` and add them. |
| `data.json needs work` | Ask Claude to fix the listed fields and build again. |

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

- You pick whose direct messages Claude may read, one person at a time, in the setup. Nobody is picked at first. To change it, run `/worklight-lite setup`.
- Claude reads only the people and channels you picked. It never sends a message.
- Claude also reads text files that people share there, for example a transcript. It does not download files without asking you.
- When Claude opens a chat, Discord can mark its messages as read.
- If Discord shows a sign-in page or a CAPTCHA, Claude stops there. Sign in yourself and run the command again.
- Check that your company and Discord's terms allow this.

## Connect your tools

The setup does this with you. Use these steps only if you want to do it yourself.

| Your role | Required | Recommended |
|---|---|---|
| Developer | Atlassian, Google Calendar, Discord, GitHub | Granola, Google Drive, Figma |
| Product designer | Atlassian (Jira and Confluence), Google Calendar, Discord, Figma | Granola, Google Drive |
| Product manager | Atlassian, Google Calendar, Discord | Granola, Google Drive, Figma |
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

## Make the brief every morning

In the Claude desktop app, ask: "Run /worklight-lite every working day at 9:00." The app must be open and the computer awake.

## Your data

- Your settings and briefs stay in `~/.worklight-lite`. They are not part of this repository.
- The page is a private artifact in your own claude.ai account. It holds work information, so think before you share it.
- Worklight Lite only reads your tools. It writes the page, its ticks and its own files.

## What has been tested

- The page was built from the sample data and checked in a browser.
- The author built a real brief with a personal version of the skill.
- The setup page was filled in with sample data, and the copied answers were read back and saved.
- The part that looks around and fills in the setup page was tried once with real accounts. One new user, a product manager, has done the full setup and made a first brief.
- `refresh`, `add` and the list of meetings without notes are new. They were tested with sample data only.
