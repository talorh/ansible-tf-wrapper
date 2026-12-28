# Documentation

What to write down, where it goes and how to keep it true.

**Load when:** Changing behaviour, setting up a project, or writing a README, runbook, decision record or agent file.

**Must** rules hold unless the project records an exception. **Should** rules are the default, and a departure needs a reason.

## What every project has

### DOC-001 Start with a README that gets someone running

**Must:** Say what it is, who it is for, how to install, run, test and deploy, and where to read next.

- Why: It is the first and often the only page read.
- Check: Follow it on a clean machine.
- Source: courtside, ukho, microsoft

### DOC-002 Keep one source of truth for behaviour

**Must:** Have a spec that says what the product does and does not do, in the present tense.

- Why: Code shows what happens, not what was meant.
- Check: Does the spec match the running product?
- Source: courtside, decisions

### DOC-003 Describe the architecture once

**Must:** Cover the parts, the request path, the data model and the trust boundaries, with a diagram where it helps.

- Why: New people and agents need the map before the streets.
- Check: The document names every deployed part and data store.
- Source: courtside, ukho

### DOC-004 Keep decisions with their reasons

**Must:** Number them, date them and replace instead of rewriting.

- Why: Otherwise settled questions get reopened.
- Check: Can you find why the main choices were made?
- Source: rmorison, ukho

### DOC-005 Write a runbook for each manual or emergency task

**Must:** Give exact commands, the expected result, how to undo it and when to stop. Try it before relying on it.

- Why: Nobody thinks clearly during an incident.
- Check: The runbook has a "last tried" date.
- Source: courtside, ukho

### DOC-006 Index the docs folder

**Should:** One line per document saying what it is for.

- Why: Unfindable docs get rewritten.
- Check: Every document appears in the index.
- Source: courtside

### DOC-023 Give each page one job

**Should:** Choose tutorial, how-to guide, reference or explanation, and link between them.

- Why: Someone fixing a fault does not want a lesson, and a learner is lost in a reference.
- Check: Each page fits one type and its title shows which.
- Source: diataxis

## Agent instructions

### DOC-007 Keep one agent file and point the others to it

**Must:** Put the rules in `AGENTS.md`. Have tool-specific files import or link to it.

- Why: Separate copies drift apart.
- Check: Only one file contains the rules.
- Source: courtside, agents-md, cc-bp

### DOC-008 Include only what the code does not show

**Must:** Give the exact commands, the hard rules, the traps and the approval limits.

- Why: Every line costs attention in every session.
- Check: Would an agent get this wrong without the line?
- Source: cc-bp

### DOC-009 Keep the agent file short and link to detail

**Should:** Aim for under 200 lines, and move area-specific rules to files loaded when needed.

- Why: Long files bury the rules that matter.
- Check: Count the lines.
- Source: cc-bp

### DOC-010 Enforce absolute rules with tools as well

**Must:** Back "never" rules with a hook, permission rule or check.

- Why: Written instructions are guidance and can be missed.
- Check: Each "never" has a mechanism, or a note saying why not.
- Source: cc-bp, courtside

### DOC-011 Treat the agent file as code

**Must:** Review changes to it, and remove lines that no longer apply.

- Why: It steers every later change.
- Check: It was updated when its commands or rules last changed.
- Source: cc-bp

## Keeping docs true

### DOC-012 Update docs in the change that makes them wrong

**Must:** Search for the old behaviour, name or command.

- Why: A wrong document is worse than none.
- Check: Search the docs for renamed things.
- Source: courtside, rmorison

### DOC-013 Generate reference from the source

**Should:** Produce command, schema and API reference from code, and fail the check when it is stale.

- Why: Copied lists always fall behind.
- Check: The check regenerates and compares.
- Source: courtside

### DOC-024 Document how an API fails

**Must:** For each operation give the sign-in needed, limits, paging, errors with their codes, and whether it is safe to retry.

- Why: Callers find the normal case themselves and get the failures wrong.
- Check: Pick an operation and find all five without reading its code.
- Source: practice

### DOC-014 Test the commands you publish

**Must:** Run each one as written before committing it.

- Why: Readers copy and paste.
- Check: The commands work in a clean shell.
- Source: practice

### DOC-015 Date and link facts that can change

**Must:** Give the source and the date checked for versions, limits and prices.

- Why: The reader can then judge how far to trust them.
- Check: Each such fact has both.
- Source: coast

### DOC-016 Record changes in a changelog people can read

**Should:** Write one line per release in a fixed format, from the user's point of view. Keep an Unreleased section at the top, and group lines as Added, Changed, Deprecated, Removed, Fixed or Security.

- Why: Commit messages are written for developers.
- Check: The newest line matches the live release.
- Source: courtside, decisions, keepachangelog

### DOC-017 Remove what no longer applies

**Must:** Delete it, since git has the history.

- Why: Old sections get followed by mistake.
- Check: No "previously" or "deprecated" sections in live docs.
- Source: coast

## Writing

### DOC-018 Write plain Australian English

**Must:** Use short sentences, everyday words and active voice. Explain a term the first time it is used.

- Why: Docs are read in a hurry, often by someone new.
- Check: Would a new colleague understand it on one read?
- Source: courtside, decisions

### DOC-019 Put the answer first

**Should:** Lead with the action or conclusion, then the detail.

- Why: Most readers stop early.
- Check: Does the first paragraph stand alone?
- Source: ukho

### DOC-020 Use sentence-case headings that say what follows

**Should:** Prefer "Restore a backup" to "Backups".

- Why: People scan headings for their task.
- Check: Read only the headings.
- Source: courtside

### DOC-021 Use invented examples

**Must:** Use `example.com`, made-up names and obvious placeholders for ids and keys.

- Why: Real values leak, and get copied.
- Check: Search for real domains, ids and people.
- Source: courtside

### DOC-022 Make docs accessible

**Must:** Use real headings, descriptive links, alt text and tables only for data.

- Why: Some readers hear the page, and agents parse it.
- Check: No "click here" and no text that exists only in an image.
- Source: ukho

## Sources

| Key | Title | Where | Checked |
| --- | --- | --- | --- |
| courtside | Courtside development standards, agent rules and source | https://github.com/talorh/courtside | 2026-12-26 |
| ukho | UK Home Office engineering guidance and standards | https://github.com/UKHomeOffice/engineering-guidance-and-standards | 2026-12-26 |
| microsoft | Microsoft code-with engineering playbook | https://github.com/microsoft/code-with-engineering-playbook | 2026-12-26 |
| decisions | Decisions development standards and agent rules | private repository | 2026-12-26 |
| rmorison | Engineering standards by Rod Morison | https://github.com/rmorison/engineering-standards | 2026-12-26 |
| agents-md | AGENTS.md | https://github.com/agentsmd/agents.md | 2026-12-26 |
| cc-bp | Best practices for Claude Code | https://code.claude.com/docs/en/best-practices | 2026-12-26 |
| practice | Catalogue author's engineering judgement, not taken from a listed source | no external source | 2026-12-26 |
| coast | Coast engineering standards | https://github.com/Up-Coast/coast-engineering-standards | 2026-12-26 |
| diataxis | Diátaxis | https://diataxis.fr/ | 2026-12-26 |
| keepachangelog | Keep a Changelog 1.1.0 | https://keepachangelog.com/en/1.1.0/ | 2026-12-26 |
