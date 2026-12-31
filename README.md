<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.png">
  <img src="assets/header-light.png" alt="Demand Generation Manager Agent: Forty leads in a sheet. See who to write to today and why. A free, open-source AI agent by Bhawesh Tibrewal." width="100%">
</picture>

# Demand Generation Manager: turn a list of leads into a plan for today

AI agent skill for Claude, ChatGPT and Gemini. Works in Claude Code, Codex, Cursor and GitHub Copilot too.

<h3>Forty leads in a sheet. See who to write to today and why.</h3>

<a href="LICENSE"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-licence-dark.svg"><img src="assets/badge-licence-light.svg" alt="Licence: APACHE-2.0" height="30"></picture></a> <a href="CHANGELOG.md"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-version-dark.svg"><img src="assets/badge-version-light.svg" alt="Version: 0.5.3" height="30"></picture></a> <a href="https://www.npmjs.com/package/bhaweshtibrewal-crew"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-mcp-dark.svg"><img src="assets/badge-mcp-light.svg" alt="Mcp: ON NPM" height="30"></picture></a> <a href="https://bhaweshtibrewal.com/ai-agents/demand-generation-manager-agent/"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/badge-site-dark.svg"><img src="assets/badge-site-light.svg" alt="Website of the crew" height="30"></picture></a>

<h3><a href="#quick-install">Install</a> &nbsp;·&nbsp; <a href="https://github.com/bhaweshtibrewal/ai-agents">The whole AI crew</a></h3>

<p><picture><source media="(max-width: 600px)" srcset="assets/demo-phone.svg"><img src="assets/demo.svg" alt="A captured run of today.py: seven people to write to today, each with the reason and a message number, then who was left out." width="100%"></picture></p>

</div>

**Demand Generation Manager Agent** is a free, open-source AI agent skill. It runs lead programmes for cold, in-funnel and existing-customer audiences. It works in any agent that loads the open Agent Skills format: Claude Code and the Claude apps, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents (see [Use it with](#use-it-with)). An `AGENTS.md` copy covers other coding agents.

## What it does

<h3>Sorted by the day you sent</h3>

<img align="right" src="assets/row-1.svg" alt="Sorted by the day you sent: quoted from the worked example" width="470">

Today's state is not used. Each send is judged by who the person was on its own date.

<br clear="all">

<h3>Credit only inside your window</h3>

<img align="right" src="assets/row-2.svg" alt="Credit only inside your window: a captured run" width="470">

A purchase counts for a message only when it follows within the days you chose, and every row shows the rate.

<br clear="all">

<h3>Lists that rebuild themselves</h3>

<img align="right" src="assets/row-3.svg" alt="Lists that rebuild themselves: quoted from the worked example" width="470">

Each run removes suppressed and internal addresses first, then rebuilds every follow-up list from the data.

<br clear="all">

**What it won't do:** writing a message series (use the [Lifecycle Messaging Manager Agent](https://github.com/bhaweshtibrewal/lifecycle-messaging-manager-agent)) or running the cold email machine (use the [Outbound Automation Engineer Agent](https://github.com/bhaweshtibrewal/outbound-automation-engineer-agent)).

<details>
<summary><b>Everything it does, in full</b></summary>

**Forty leads in a sheet. Who do you write to today?** One table is enough, with your own column names. You get at most ten names, each
with the reason and a message to fill:

```text
$ python3 scripts/today.py scripts/sample-leads.csv --today 2026-12-31
WRITE TO THESE 7 TODAY
 1. Mira Holt (row 2): you owe an answer: they wrote 7 days ago, you have not since. Message 1
 2. Ana Reis (row 4): your own date to come back was 2026-12-29. Message 2
 3. Studio Nord (row 5): new and never written to. Message 3
```

Shortened, with invented people. Whoever said stop is left out, also when it stands only in a note. The numbers of days are rules of
thumb and you can change them. Run it inside `skills/demand-generation-manager-agent/`. When your list grows, the second script
measures whole series.

- Ships `scripts/today.py`: one messy table in, today's list out. It reads your column names, stops on dates that can be read two
  ways, joins a person who stands there twice and says when nobody checked the opt-outs. It never sends.
- Has eight messages ready to fill, what to do with the answer and the mail rules of the United States and Germany with sources.
- For longer lists, checks consent and the suppression list before any list is built. Suppressed people never come back.
- Places every person in one head (cold, in the funnel, existing) by their state on the day each message went out.
- Writes a programme matrix: entry rules, cadence, channel order and exit rules per head and stage.
- Rebuilds the next lists on every run: stalled interest, stuck late stages, never messaged, read but silent,
  failed, new customers left alone, one future-need nudge, never reached and the not-interested hold.
- Credits an outcome to the first message inside a window you set, one outcome per journey.
- Builds a month-on-month template table counted on readers, and a weekly readout with three actions per head.
- Ships `scripts/programme.py` (`segment`, `lists`, `credit`). Every rule number comes from your parameters file.
  It plans and measures. It never sends. It stops when the suppression list is empty or cannot be read in full.
- The script does not see opt-outs that never reached the suppression list or the replies file. It does not know the same
  person under another address, and a same-day outcome with no time on it is counted apart, not credited.

</details>

<details>
<summary><b>Repeat the runs on this page</b></summary>

Every terminal on this page is a captured run of the files in this repo. Nothing in it was edited, long lines are only
wrapped. To repeat them:

```bash
git clone https://github.com/bhaweshtibrewal/demand-generation-manager-agent
cd demand-generation-manager-agent/examples
python3 ../skills/demand-generation-manager-agent/scripts/today.py leads.csv --today 2026-12-31 | tail -n +4 | head -14
python3 ../skills/demand-generation-manager-agent/scripts/programme.py credit --events events.csv --sends sends.csv --params params.json
```

</details>

## Quick install

```bash
npx skills add bhaweshtibrewal/demand-generation-manager-agent
```

It works as a Claude skill and a Claude Code plugin. The routes for ChatGPT, Gemini, Codex, Cursor, GitHub Copilot
and local agents are under [Use it with](#use-it-with). Every install route is under [Install](#install).

## Use it over MCP

Load this agent, or the whole AI crew, into any MCP client (Claude Code, Claude Desktop, Cursor, Codex,
Gemini CLI and more) with the free local MCP server [bhaweshtibrewal-crew](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew).
It runs on your own machine and checks every file against the hub catalogue.

```bash
# this agent only
claude mcp add demand-generation-manager -- npx -y bhaweshtibrewal-crew --only demand-generation-manager-agent
# the whole crew
claude mcp add crew -- npx -y bhaweshtibrewal-crew
```

Setup lines for other clients are in the [MCP server README](https://github.com/bhaweshtibrewal/bhaweshtibrewal-crew#readme).

<details>
<summary><b>First run, how it works and the rules it follows</b></summary>

## First run

On first use in a project the skill sets itself up. It reads `.crew/profile.md` (shared by every crew member) and
`.crew/demand-generation-manager-agent.md` if they exist and asks at most 3 short questions with suggested
defaults, after the first list. They are where the table is, where opt-outs are kept and which numbers of days fit you. Skip any question, or say "reconfigure" later. No secrets are stored, only environment
variable names.

## How it works

1. The skill is one folder: `skills/demand-generation-manager-agent/SKILL.md`.
2. The agent loads it when a request matches the skill's description, or when it is asked for by name.
3. It follows the written workflow step by step and asks only for what is missing.
4. The skill is Markdown and two small Python scripts (standard library, no network): no binary, no background process and no account.

## Rules it follows

From `SKILL.md`, word for word:

- Whoever said stop gets nothing, in any list, not even "just once". An opt-out goes into the table in the same minute.
- The script says when it found no opt-out column. Repeat that line to the founder. Never swallow it.
- Never buy lists and never scrape personal data. These are people who came to you or already do business with you.
- Nothing is sent by this agent.

</details>

<details>
<summary><b>When to use it and example prompts</b></summary>

## When to use it

The skill loads when a request looks like one of these:

- Deciding who to write to today, from one spreadsheet of leads.
- Deciding who to message next, and with which programme.
- Splitting leads into cold, in the funnel and existing customers.
- Finding which templates earned replies and purchases.
- Building a nurture list for people who said they would need you later.
- Replacing hand-kept follow-up lists with lists that rebuild themselves.
- Writing a weekly lead programme readout.

## Example prompts

```text
Here is my lead list. Who do I write to today, in what order and with what words?
```

```text
Here are our people, journey events, sends and replies as CSV files in data/. Check consent and suppression first,
split everyone by their state at send time, rebuild the next lists and tell me which programme recovered the most
journeys inside a 13-day window. Do not send anything.
```

</details>

<details>
<summary><b>Use it with Claude, ChatGPT, Gemini, Codex, Cursor, GitHub Copilot and local agents</b></summary>

## Use it with

Demand Generation Manager Agent is one folder in the open Agent Skills format (`skills/demand-generation-manager-agent/SKILL.md`), so any agent that loads that format can use it as a skill. The routes below follow each tool's own docs. This repo's CI checks the format with the Agent Skills validator.

| Where | How to add it | Docs |
|---|---|---|
| Claude Code | Run `/plugin marketplace add bhaweshtibrewal/ai-agents` then `/plugin install demand-generation-manager-agent@bhaweshtibrewal` or copy `skills/demand-generation-manager-agent/` into `~/.claude/skills/` | [Skills](https://code.claude.com/docs/en/skills) |
| Claude apps (web, desktop, mobile) | Zip `skills/demand-generation-manager-agent/` and upload it as a skill, with code execution on | [Using skills](https://support.claude.com/en/articles/12512180-using-skills-in-claude) |
| Claude API | Upload the folder with the Skills API (`/v1/skills`) | [Agent Skills](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) |
| ChatGPT (Business, Enterprise, Healthcare and Edu) | Skills, then Add, then Upload from your computer | [Skills in ChatGPT](https://help.openai.com/en/articles/20001066-skills-in-chatgpt) |
| ChatGPT (other plans) | Add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file | n/a |
| Gemini app (web, Mac, mobile; 18 or over) | Upload `SKILL.md`, the folder or a `.zip` of it on the Skills page | [Skills for Gemini Apps](https://support.google.com/gemini/answer/17094296) |
| Codex (CLI, IDE extension, app) | Copy the folder into `.agents/skills/` in the repo or `~/.agents/skills/` | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Antigravity and Gemini CLI | Copy the folder into `.agents/skills/` in the workspace or `~/.agents/skills/` | [Antigravity skills](https://antigravity.google/docs/skills), [Gemini CLI skills](https://geminicli.com/docs/cli/skills/) |
| Cursor (now Grok Build) | Copy the folder into `.agents/skills/` or `~/.cursor/skills/` | [Skills](https://docs.grok.com/build/agents-window/skills) |
| GitHub Copilot (VS Code, CLI, cloud agent, JetBrains) | Copy the folder into `.github/skills/`, `.agents/skills/` or `~/.copilot/skills/` | [About agent skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills) |
| Windsurf (now Devin Desktop) | Copy the folder into `.agents/skills/` or `~/.agents/skills/` | [Skills](https://docs.devin.ai/desktop/cascade/skills) |
| OpenCode, goose and other local agents | Copy the folder into `.agents/skills/` or `~/.agents/skills/`; on a local model run `ollama launch opencode` | [OpenCode skills](https://opencode.ai/docs/skills/), [goose skills](https://goose-docs.ai/docs/guides/context-engineering/using-skills), [Ollama](https://docs.ollama.com/integrations) |
| Any other agent | Point it at `AGENTS.md`, or paste `SKILL.md` into its instructions | [AGENTS.md](https://agents.md) |

One copy into the shared `.agents/skills/` folder serves Codex, Antigravity, Gemini CLI, GitHub Copilot, Devin Desktop, OpenCode and goose:

```bash
git clone https://github.com/bhaweshtibrewal/demand-generation-manager-agent
mkdir -p ~/.agents/skills && cp -R demand-generation-manager-agent/skills/demand-generation-manager-agent ~/.agents/skills/
```

Helper scripts run only where the agent can run code. The Gemini app and the Claude API give them no internet access.

</details>

<details>
<summary><b>FAQ</b></summary>

## FAQ

### What is Demand Generation Manager Agent?

Demand Generation Manager Agent is a free, open-source AI agent skill published as part of Bhawesh Tibrewal's AI Crew. It runs lead programmes for cold, in-funnel and existing-customer audiences.

### Is Demand Generation Manager Agent a Claude skill?

Yes. Demand Generation Manager Agent is a Claude skill in the open Agent Skills format: Claude Code, the Claude apps and the Claude API all load `SKILL.md` folders. It also installs as a Claude Code plugin from the crew marketplace.

### Does Demand Generation Manager Agent work with ChatGPT and Gemini?

Yes. ChatGPT Business, Enterprise, Healthcare and Edu workspaces can upload it as a skill. The Gemini app (web, Mac and mobile, signed in, 18 or over) takes a `SKILL.md`, folder or `.zip` upload. On other ChatGPT plans, add `SKILL.md` to a Project (or as a skill where your plan has them) and ask it to follow the file. Every route is under [Use it with](#use-it-with).

### Does Demand Generation Manager Agent work with Codex, Cursor, GitHub Copilot or Gemini CLI?

Yes. Each of them loads Agent Skills folders, per its own docs. Copy `skills/demand-generation-manager-agent/` into `.agents/skills/` in your project, or into `~/.agents/skills/` for every project. Cursor is now called Grok Build, and Gemini CLI is being replaced by Antigravity, which reads the same folder. Any other coding agent can follow `AGENTS.md`.

### Can Demand Generation Manager Agent run with a local model?

Yes, through a local agent that loads skills, such as OpenCode or goose. Copy the folder into `~/.agents/skills/`, then start the agent on a local model, for example with `ollama launch opencode`.

### How is Demand Generation Manager Agent installed?

Run `npx skills add bhaweshtibrewal/demand-generation-manager-agent`. The other routes are under [Install](#install): the Claude Code plugin marketplace, a manual copy or `AGENTS.md`.

### Is Demand Generation Manager Agent free?

Yes. It is licensed under Apache-2.0, so it can be used, changed and shared, in commercial work too.

</details>

<details>
<summary><b>Every install route</b></summary>

## Install

### 1. From the crew marketplace (all agents)

```text
/plugin marketplace add bhaweshtibrewal/ai-agents
/plugin install demand-generation-manager-agent@bhaweshtibrewal
```

### 2. From this repo alone

```text
/plugin marketplace add bhaweshtibrewal/demand-generation-manager-agent
/plugin install demand-generation-manager-agent@demand-generation-manager-agent
```

### 3. `npx skills add`

```bash
npx skills add bhaweshtibrewal/demand-generation-manager-agent
```

### 4. Manual copy

```bash
git clone https://github.com/bhaweshtibrewal/demand-generation-manager-agent
cp -R demand-generation-manager-agent/skills/demand-generation-manager-agent ~/.claude/skills/
```

For one project only, copy into `<project>/.claude/skills/` instead.

### 5. Codex, Gemini CLI, Cursor, Copilot and other agents

Copy `skills/demand-generation-manager-agent/` into `.agents/skills/` (one project) or `~/.agents/skills/` (all projects). The route for each
tool is under [Use it with](#use-it-with). An agent that does not load skills can follow `AGENTS.md`.

Installer commands change between versions. If one fails, check it against your tool's docs.

</details>

<details>
<summary><b>Repo layout and checks</b></summary>

## Repo layout

```text
skills/demand-generation-manager-agent/SKILL.md   the workflow (Agent Skills format)
skills/demand-generation-manager-agent/scripts/today.py   one table in, who to write to today out
skills/demand-generation-manager-agent/references/   messages, five-file mode, parameters, programme matrix, next lists, readout, worked example
skills/demand-generation-manager-agent/scripts/programme.py   segment, next lists and credit (never sends)
tests/                            plain-assert tests (python3 tests/run_all.py)
AGENTS.md                         the same workflow for other agents
tools/check_repo.py               lint: leaks, ids, contact details, house style
.claude-plugin/plugin.json        plugin manifest
.claude-plugin/marketplace.json   single-plugin marketplace
.github/workflows/check.yml       CI: lint, skill format check, gitleaks
CHANGELOG.md                      release notes
assets/                           header, demo and social preview images
llms.txt                          a short map of this repo for coding agents
CITATION.cff                      how to cite this repo
.github/repo-meta.json            GitHub description and topics
```

## Checking the repo

```bash
export CHECK_BANNED_WORDS=path/to/banned-words.txt   # your own private list, one word per line, never committed
python3 tools/check_repo.py --generic   # --generic: the video-study checks (post ids, view counts, captions) are off
gitleaks detect --source .
python3 tests/run_all.py
pip install skills-ref && agentskills validate skills/demand-generation-manager-agent   # the skills-ref package installs agentskills
```

In CI the word list comes from the `CHECK_BANNED_WORDS` repo secret (the words themselves, one per line) and the
allow list from the `CHECK_ALLOW_PATTERNS` repo secret (one pattern per line).

</details>

## Make this agent better

Did it get something wrong? You can help from your browser. No terminal and no setup.

- **Tell us what went wrong:** [open the form](https://github.com/bhaweshtibrewal/demand-generation-manager-agent/issues/new?template=agent-got-it-wrong.yml&agent=Demand%20Generation%20Manager%20Agent). It asks three things: what you asked, what came back and what you expected.
- **Fix the words yourself:** [open this agent's text](https://github.com/bhaweshtibrewal/demand-generation-manager-agent/edit/main/skills/demand-generation-manager-agent/SKILL.md), change it and press the green button. GitHub makes
  your own copy and the pull request.
- **Suggest an agent we do not have:** [open the form](https://github.com/bhaweshtibrewal/ai-agents/issues/new?template=request-an-agent.yml).

Every report gets an answer or a fix within 15 days. [How it works, in one page](https://github.com/bhaweshtibrewal/ai-agents/blob/main/CONTRIBUTING.md).

## About the maker

Built by **Bhawesh Tibrewal**, an AI entrepreneur helping the world adapt to AI. His ventures:

- **[Xtarvrse](https://xtarvrse.com)**: starts and runs AI companies, one for each problem people face with AI.
- **[Quayutec](https://quayutec.com)**: one room where AI agents, tools and people work together.
- **[Xtarwall](https://xtarwall.com)**: agentic security for everything you ship.

Want help getting more from this skill, or a version tuned to your team? Connect with Bhawesh on
[LinkedIn](https://www.linkedin.com/in/bhaweshtibrewal), [GitHub](https://github.com/bhaweshtibrewal) or
[bhaweshtibrewal.com](https://bhaweshtibrewal.com).

## Licence

Apache License 2.0. See `LICENSE` and `NOTICE`. To cite this repo, use `CITATION.cff`.

Demand Generation Manager Agent, Copyright 2026 Bhawesh Tibrewal.

> **See every agent in Bhawesh Tibrewal's AI Crew:** [the crew hub](https://github.com/bhaweshtibrewal/ai-agents) · [the website with every agent](https://bhaweshtibrewal.com/ai-agents/)
