# Core standards

The short set of rules that applies to every project, whatever the language or platform.

**Load when:** Always. Read this file first, then the ones for the work in hand.

**Must** rules hold unless the project records an exception. **Should** rules are the default, and a departure needs a reason.

## Working from the request

### CORE-001 Work to the request and nothing beyond it

**Must:** Before changing anything, name the outcome asked for, what is ruled out and how you will know it is done. Raise unrelated findings once and leave them alone.

- Why: Extra work is unreviewed work, and it hides the change that was asked for.
- Check: Can every changed line be tied to something in the request?
- Source: coast, cc-bp

### CORE-002 Read the project's own rules before editing

**Must:** Read `AGENTS.md` or `CLAUDE.md`, then the standards and architecture docs they name. The project's rules override this catalogue.

- Why: Local rules record decisions the code does not explain.
- Check: The plan or first message names the project docs that were read.
- Source: courtside, decisions, agents-md

### CORE-003 Decide routine details, ask about consequential ones

**Should:** Choose the simplest safe option for ordinary details. Ask when the answer changes who gets access, what someone pays, what data is lost or what the product does.

- Why: Constant questions waste the owner's time, and silent product decisions waste more.
- Check: Is each question one that only the owner can answer?
- Source: coast, cc-bp

### CORE-004 Keep refused features refused

**Must:** Keep a list of things the product deliberately does not do. If a task needs one, say so and get a decision before building.

- Why: Unwanted features tend to return one small piece at a time.
- Check: The spec has an anti-features section, and the change adds nothing on it.
- Source: courtside

## Simplicity

### CORE-005 Choose the simplest design that meets today's need

**Must:** Do not add a layer, option or service for a need nobody has yet.

- Why: Speculative code costs upkeep now and usually guesses the future wrongly.
- Check: For each new abstraction, what breaks today if it is removed?
- Source: google-review, coast, ukho

### CORE-006 Give each fact one home

**Must:** Define a limit, name, URL or calculation once and refer to it from everywhere else.

- Why: Copies drift, and a fix to one leaves the others wrong.
- Check: Search for the literal value. It should have one definition.
- Source: coast, courtside

### CORE-007 Reuse before writing, share at the second real use

**Should:** Search for existing code first. Extract a shared helper when a second caller truly needs the same thing.

- Why: Early sharing couples things that only look alike.
- Check: Does each shared helper have at least two real callers?
- Source: coast

### CORE-008 Delete what nothing uses

**Must:** Remove dead code, stale flags and unused dependencies in the change that makes them unused.

- Why: Dead code is read, searched and maintained as if it mattered.
- Check: Compiler unused-code checks pass, and nothing is commented out.
- Source: courtside

## Safety

### CORE-009 Get a yes before anything destructive, billed or account-wide

**Must:** This covers deleting data, buying plans, DNS, access rules, secrets and production changes. Approval covers that step only.

- Why: These actions cannot be undone by reverting a commit.
- Check: The approval for each such step is in the conversation or the change record.
- Source: courtside, decisions, coast

### CORE-010 Dry-run before a real change

**Must:** Use the tool's plan, diff or dry-run mode, read the output, then apply exactly that.

- Why: It shows the wrong target or an unexpected deletion while it is still harmless.
- Check: The dry-run output exists and matches what was applied.
- Source: courtside, decisions

### CORE-011 Keep secrets out of git, logs, prompts and command lines

**Must:** Store them in the platform's secret store. Commit their names, never their values.

- Why: Git history and logs outlive the mistake, and command lines are visible to other processes.
- Check: A secret scan runs on commits, pushes and in CI.
- Source: courtside, coast, microsoft

### CORE-012 Rotate a leaked secret before cleaning up

**Must:** Revoke and replace it first. Then remove it from the code and look for use.

- Why: Anything that has been published must be treated as copied.
- Check: The incident note records the rotation time before the clean-up commit.
- Source: courtside

### CORE-013 Never bypass a guard to get past it

**Must:** Do not use `--no-verify`, widen an ignore list or weaken a rule because a check failed. Fix the cause or ask the owner.

- Why: A guard that is skipped when it fires protects nothing.
- Check: The diff contains no new suppressions without a stated reason and approval.
- Source: courtside, coast

### CORE-024 Give every exception an owner and an end date

**Must:** Record the rule, the reason, what protects you meanwhile, who owns it and when to look again.

- Why: Undated exceptions quietly become the rule.
- Check: List the exceptions. None is past its date or without an owner.
- Source: practice

### CORE-014 Keep real people's details out of the repository

**Must:** Use invented names and reserved example domains in docs, tests and sample data.

- Why: Test data spreads to places that production data would never be allowed.
- Check: Search fixtures and docs for real names, emails and phone numbers.
- Source: courtside, coast

## Truth and evidence

### CORE-015 Prove it works before saying so

**Must:** Run the check and show the command with its result. If something was not tested, say that.

- Why: Work that looks finished and work that is finished read the same in a summary.
- Check: The hand-over lists the commands run and their results.
- Source: cc-bp, coast

### CORE-016 Check outside facts at their source

**Must:** Confirm versions, limits, prices and API behaviour in the vendor's current documentation. Mark anything else as unverified.

- Why: Memory goes stale, for people and for models.
- Check: Each such claim has a link or a date checked.
- Source: coast

### CORE-017 Report missing evidence as a gap

**Must:** A check that failed or did not run is unknown. Never show it as a pass or as zero findings.

- Why: A false all-clear is worse than an honest blank.
- Check: Do reports separate "passed", "failed" and "not checked"?
- Source: earlier-work

### CORE-018 Make every check fail once before trusting it

**Must:** Break the thing on purpose and see the check go red.

- Why: A check that cannot fail looks exactly like one that passes.
- Check: The change notes how the check was seen to fail.
- Source: rmorison

## Automation and upkeep

### CORE-019 Turn mechanical rules into checks

**Should:** Put anything a script can judge into one check command. Leave judgement to review.

- Why: Written rules are followed most of the time, and scripts apply every time.
- Check: Is there one command that runs every mechanical check?
- Source: courtside, decisions, cc-bp

### CORE-020 Provide one command that proves the project is healthy

**Must:** It runs types, lint, tests and project rules, both locally and in CI.

- Why: People and agents only run checks that are easy to find.
- Check: `npm run check` or its equivalent is in the README and used by CI.
- Source: courtside, decisions

### CORE-021 Check support dates whenever you plan a change

**Should:** Look for runtimes, packages, images and APIs near the end of support, and put any update in the plan.

- Why: Planned upgrades are cheap, and deadline upgrades are not.
- Check: The plan has a short section on ageing dependencies with dates.
- Source: courtside

### CORE-022 Fix the class of fault, not the one instance

**Must:** Once the cause is known, search for the same fault nearby and add a guard.

- Why: The same mistake was probably made more than once.
- Check: The fix names the search done and the test or rule added.
- Source: coast

### CORE-023 Clean up your own temporary files

**Should:** Remove what the task created. Look before deleting anything you did not create.

- Why: Leftovers get committed or mistaken for real work.
- Check: `git status` is clean apart from the intended change.
- Source: coast

## Sources

| Key | Title | Where | Checked |
| --- | --- | --- | --- |
| coast | Coast engineering standards | https://github.com/Up-Coast/coast-engineering-standards | 2026-12-26 |
| cc-bp | Best practices for Claude Code | https://code.claude.com/docs/en/best-practices | 2026-12-26 |
| courtside | Courtside development standards, agent rules and source | https://github.com/talorh/courtside | 2026-12-26 |
| decisions | Decisions development standards and agent rules | private repository | 2026-12-26 |
| agents-md | AGENTS.md | https://github.com/agentsmd/agents.md | 2026-12-26 |
| google-review | Google engineering practices: code review | https://github.com/google/eng-practices | 2026-12-26 |
| ukho | UK Home Office engineering guidance and standards | https://github.com/UKHomeOffice/engineering-guidance-and-standards | 2026-12-26 |
| microsoft | Microsoft code-with engineering playbook | https://github.com/microsoft/code-with-engineering-playbook | 2026-12-26 |
| earlier-work | Notes from the owner's earlier projects (general principles only) | private repository | 2026-12-26 |
| rmorison | Engineering standards by Rod Morison | https://github.com/rmorison/engineering-standards | 2026-12-26 |
| practice | Catalogue author's engineering judgement, not taken from a listed source | no external source | 2026-12-26 |
