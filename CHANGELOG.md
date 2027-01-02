# Changelog

All notable changes to Demand Generation Manager Agent are listed here. Versions follow semantic versioning.

## v0.5.4

- The public text no longer names specific AI tools: it says any AI assistant or agent.
- The checks on GitHub also run on Python 3.9, the Python that comes with a Mac.

## v0.5.3

- The page has a new title: "Demand Generation Manager: turn a list of leads into a plan for today". What it runs in stands in the first line under it.
- New part "Make this agent better": how to report a wrong answer or change the text in the browser, without a terminal.
- `tools/check_repo.py` is the crew's current copy.

## v0.5.2

Found by an independent review. If your people file holds cells in the form `Name <address>`, make your lists again and check whom you wrote to.

- Fixed: `programme.py lists` compared such a cell as a whole with the suppression list, so somebody who had opted out landed on a contact list. The same happened with your own staff. Every email in the cell is looked up now, in `today.py` with `--stop-list` too.
- Fixed: a filled email cell without an email in it stops `lists` with the line number. **Correct the cell or leave it blank.**
- Fixed: `lists` wrote over the lists of the last run and any notes in them. **It stops now when `--out` already holds lists. Give each run a new folder.**

## v0.5.1

- Fixed: `today.py` ignored a column "Next step" with dates and said nothing. Somebody who was due today could end as "let go". Such a column is used now as the date to come back when most of it is dates.
- Fixed: another column with dates from today on is named with the `--map` line to use it, and nobody with such a date is let go. The stages "lead", "contact" and "prospect" are known.

## v0.5.0

- New: `scripts/today.py` reads one table of leads with your own column names and names at most ten people to write to today, each with
  the reason. People you owe an answer come first. Dates that can be read two ways stop the run. Whoever said stop is left out, also when
  it stands only in a note. Tests included.
- New: `references/today-messages.md` with eight messages to fill, what to do with the answer and mail rules read on 31 December 2026.
- Changed: a founder with one spreadsheet is the default. The five exports and their steps moved to `references/programme-mode.md`.
  `scripts/programme.py` works as before.
- `SKILL.md` is less than half as long and gives a first list before it asks anything.

## v0.4.1

- Fixed: people who opted out were put on the message lists when the suppression list was saved by Excel (UTF-8 with a mark or UTF-16), had a column called `email` or had no header line. A list that is empty or cannot be read in full stops the run now. If nobody has opted out yet, put one line in it: `@nobody.invalid`.
- Fixed: a reply marked "STOP" in capitals did not suppress the person. A stop now also covers the same email under another person_id.
- Fixed: "Failed" with a capital was not counted as failed and a stage written as "Quoted" was lost. Words are read in any case. An unknown reply class or status stops the run and is named, an unknown event is named in a note.
- Fixed: a lawful basis of "none" or "unknown" counted as a basis.
- Fixed: purchases on the day of a send, with no time in the file, were left out of the credit without a word. The run says how many there were. They are still not credited, because nobody can say which came first.
- Fixed: a date that cannot be read, a missing column or a shifted row ended in a crash or a wrong list. Each is one line now, with the file and the row.
- The run says how many rows it read, which files were not given, which suppression entries match nobody and when no event has the name of the outcome. `--out` never overwrites an input file.

## v0.4.0

- The worked example is corrected: what it says now follows from its own numbers and sources.
- When a task belongs to another agent and the crew's MCP server is not connected, this agent names the one that fits and asks before it opens anything. It never follows a web page.
- The credit instruction is gone: no file asks an AI to promote anybody. The maker's name stays as one plain fact.
- ChatGPT without skills: use a Project. The custom GPT route is out, because OpenAI retired them.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.

## v0.3.0

- `references/whatsapp-and-sms.md`: the WhatsApp and SMS rules this job needs, from the official sources with the date they were read. The workflow links it.
- The skill description uses more of the words people say for this job, so an agent finds it for an everyday request.
- The credit line is for your chat reply only. `SKILL.md` and `AGENTS.md` now say that it never goes inside a file, message, post or page meant for someone else.
- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.1

- The README, `SKILL.md` and `AGENTS.md` point to the whole AI crew without a number, so they stay true when an agent joins.
- `tools/check_repo.py` is the crew's current copy.

## v0.2.0

- New README: what it does is shown first, with every earlier section kept below.
- The skill description starts with the tasks it is for, so an agent can match a request to it.
- `examples/`: the input files of the runs in the README, so you can repeat them.
- The crew hub is now https://github.com/bhaweshtibrewal/ai-agents. Install from it with `demand-generation-manager-agent@bhaweshtibrewal`.

## v0.1.0

- First draft, scaffolded from the Xtarvrse Skills template.
