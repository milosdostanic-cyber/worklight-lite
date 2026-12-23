# Onboarding

This runs once, the first time somebody uses the skill. It finds out who the user is, who is in their team, who the team leads are and which Discord channels to follow. The user confirms everything before it is saved.

After `"setupDone": true`, never start it again by itself. The user can run `/worklight-lite setup` at any time to change something. Then skip what is already in place and show the saved answers first.

Do the steps in order. Say in one line what each step is for. Ask with multiple-choice questions wherever you can (AskUserQuestion: up to 4 questions per call, up to 4 options each, several answers allowed for lists). Save after every step to `~/.worklight-lite/config.json`, in the shape of `config.example.json`, with `"setupDone": false`.

## 1. Check the computer

Run `claude --version`, `python3 --version` and `git --version`. If one is missing, say how to get it and stop.

## Company accounts only

- Run `claude auth status`. Show the email and organization, and ask if this is the company account. Save the email domain as `companyDomain`.
- After a tool is ready, make one read call that shows who is signed in. Compare it with the company domain. If it is another account, read nothing else from it, and ask: connect the company account (recommended) or keep this one. Keep a private one only if the user clearly asks. List it in `personalTools`.
- Discord accounts are often personal. Ask which account the user uses for work.
- Never type a password or a code for the user, and never ask for a token in the chat.

## 2. Who is running the skill

1. Take the full name from the signed-in Atlassian user. If Atlassian is not connected yet, use the name from the Claude account.
2. Ask: "Are you <first name and last name>?" with Yes, or let the user type the name.
3. Ask for the role: designer, product manager, developer, QA or team lead. Put the one that the sources suggest first.
4. Ask for the project. The default is **Hydra**.

Save `name`, `role` and `project`.

## 3. Check what is already connected

Look at the tools this session has, then `claude mcp list` and `claude plugin list`. A claude.ai connector or a plugin counts. Look only for the tools in step 4. Never add a second copy of a tool. Show a short list for the user's role, from `SKILL.md`, **Required connectors**: each one is ready, needs sign-in or is missing.

## 4. Connect what is missing

Show the commands and ask once which ones to run. Run only those.

| Tool | How |
|---|---|
| Google Calendar, Google Drive | The user adds them at <https://claude.ai/customize/connectors>. |
| Atlassian | `claude mcp add --transport http --scope user atlassian https://mcp.atlassian.com/v2/mcp` |
| Figma | `claude plugin install figma@claude-plugins-official` |
| Granola | `claude mcp add --transport http --scope user granola https://mcp.granola.ai/mcp` |
| GitHub | If `gh auth status` works, use `gh`. If not, the user follows `README.md`, section "Connect your tools", in their own terminal. |
| Discord | Follow `README.md`, section "Set up Discord". The user installs the Chrome extension and signs in. |

For a tool that needs sign-in, run `claude mcp login <name>`, or ask the user to type `/mcp`. If a new tool does not load in this session, ask the user to restart Claude Code and type `/worklight-lite setup`. The saved answers stay.

## 5. Find the project

Find the Jira projects and the Confluence space of the project. Start with a search for the project's name, then add the Jira projects where the user has open or recent tickets. Show what you found and let the user pick, several answers allowed.

Save `projects` (the Jira keys), `sources.jiraProjects`, `sources.confluenceSpaces`, and `ticketBase` (the Jira site plus `/browse/`).

## 6. Find the team and the team leads

Use the user's full name to find who really works with them. Do not guess from memory, and do not take a name from this file. Read these sources:

| Source | What it shows |
|---|---|
| Google Calendar | People invited to the project's daily and other regular project meetings together with the user. A meeting for leads shows who the leads may be. |
| Jira | Assignees and reporters in the picked projects in the last 60 days, people on the user's own tickets, and the lead of each Jira project. |
| Confluence | Team, onboarding and planning pages in the space that name people and their roles. |
| Discord | In the project's server: the names and roles in the member list. Open no messages in this step. |

Then build the list:

1. Match a person across sources by full name or company email. Two people can share a first name, so always keep the full name. If you are not sure that two entries are the same person, ask.
2. Put a person on the list when at least two sources show them on the project, or when they share an open ticket with the user.
3. Mark a **team lead** only when a source says it: a role on a page, a Discord role, the lead of a Jira project, or a leads meeting. Write where it says so in `why`. A job title that you only assume is not enough. If no source says who leads, ask the user.
4. Leave out the user, bots, people who left, and people at the client. Clients are not on the company's Discord.

Show the result as a short table: name, role, lead or not, and why. Ask the user:

- Are the team leads right?
- Is anyone missing, or is there anyone to remove?

Save the confirmed people in `team`: `{ "name", "role", "lead", "why", "dm" }`.

## 7. Pick the direct messages to read

Explain in two sentences: Worklight Lite reads the user's own one-to-one Discord messages with the people they pick, to find requests, promises and answers. It never writes, and it opens no other direct message.

Ask who to follow, several answers allowed. Suggest the team leads first, then people who share open tickets with the user. With more than 16 people, show a numbered list and let the user type the numbers.

For each person picked, find the direct message in the Discord sidebar in Chrome, open it, and check that the name on top is that person. Save the link in `team[].dm`. If the Discord name differs from the full name, ask the user which one it is. If there is no direct message, leave `dm` empty and say so. Do not start a new one.

## 8. Pick the Discord channels

Read the list of channels in the sidebar of the project's server. Read only the names. Never suggest a channel that is not there.

Ask which ones to follow on the project, several answers allowed. Group them, so each question has up to 4 options, for example:

- **Team:** general, team leads, product support, daily
- **Build:** backend, frontend, QA, deployments
- **Product and design:** design, product, AI research, feedback
- **More:** the project's other channels

Use the real names from the server, and put the ones that fit the user's role first. Always offer to type more names. If there are more than 16, show the rest as a numbered list.

Save each one in `sources.chatChannels` as `{ "name", "url" }`. A channel that the user did not pick is never read.

## 9. Ask for the rest

- Meeting notes: Granola, Google Drive (Gemini notes) or none.
- Figma files to follow, as links. Ask designers first; others can skip it.
- Repositories they work on: the GitHub link or local folder, and who changes each one. Save them in `repos`.
- The folder where they work (`workDir`).
- Desktop buttons (macOS only). Explain that they let the installed page open Terminal and run Claude Code on this Mac. The default is no.

Set `claudePath` from `command -v claude`.

## 10. Test and finish

1. Make one small read call to each required tool.
2. Open one picked channel and one picked direct message on Discord, and confirm that messages show.
3. If something fails, name it, say what to do next, and leave `"setupDone": false`. If the user wants to go on without that source, write it in the summary and go on. Atlassian and Google Calendar cannot be skipped.
4. Set `"setupDone": true`.

Then show this message, filled in, and stop. Do not build the first brief until the user asks.

> **Worklight Lite is ready, <first name>.**
>
> I follow: <number> people on Discord (<names, leads first>), <number> channels (<names>), and <the other sources>.
>
> **To make your brief, type:**
>
> `/worklight-lite`
>
> Run it once every morning. The first time takes the longest, because Claude reads the last 14 days. You get a link to your private page, and the link stays the same every day.
>
> Other commands:
> - `/worklight-lite list` shows today's cards
> - `/worklight-lite start <id>` starts work on a card
> - `/worklight-lite check <id>` checks if a card is done
> - `/worklight-lite setup` changes your team, channels or tools
