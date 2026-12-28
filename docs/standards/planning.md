# Planning

How to turn a request into a small, checkable piece of work before writing code.

**Load when:** A task needs more than one step, touches data or infrastructure, or has an unclear outcome.

**Must** rules hold unless the project records an exception. **Should** rules are the default, and a departure needs a reason.

## Before the plan

### PLAN-001 Match the planning to the risk

**Should:** Skip the written plan for a change you could describe in a sentence. Write one for new features, data changes, infrastructure and anything hard to undo.

- Why: Planning everything wastes time, and planning nothing wastes more on the risky work.
- Check: Would a wrong first attempt cost more than writing the plan?
- Source: rmorison, cc-bp

### PLAN-002 State the problem before the solution

**Must:** Write who has the problem, what happens now and what should happen instead.

- Why: A solution without a problem cannot be judged.
- Check: Can someone else suggest a different solution from the problem statement alone?
- Source: rmorison, archive

### PLAN-003 Write how you will know it is done

**Must:** List outcomes that can be observed, including the main failure cases.

- Why: Without them, "done" means whoever stopped first.
- Check: Each outcome maps to a test, a command or a named manual check.
- Source: cc-bp, rmorison

### PLAN-004 List what is out of scope

**Must:** Name the tempting extras that this work will not do.

- Why: It stops the work growing and shows reviewers the omission was deliberate.
- Check: The plan has an out-of-scope list.
- Source: courtside, coast

### PLAN-005 Interview the owner when the idea is still loose

**Should:** Ask about the choices that change the design, one topic at a time, then write the answers into a spec.

- Why: Questions are cheaper than rebuilding.
- Check: Does the spec answer every open question, or name who will?
- Source: cc-bp

### PLAN-006 Read the existing code and docs first

**Must:** Find how the project already solves similar problems, and follow it unless the plan explains why not.

- Why: Most rework comes from missing an existing pattern.
- Check: The plan names the files or patterns it follows.
- Source: cc-bp, coast

## The design

### PLAN-007 Compare real alternatives

**Should:** For a decision that is hard to reverse, record at least two workable options and why the losers lost.

- Why: Later readers ask "why not X?", and the answer is gone if nobody wrote it down.
- Check: The design has an alternatives section with reasons.
- Source: archive, microsoft

### PLAN-008 Record decisions that are costly to reverse

**Must:** Write a short decision record with the context, the choice and its consequences. Replace an old record with a new one that links back.

- Why: The reasoning is lost long before the code is.
- Check: A decision record exists for each new dependency, data store, auth model or public contract.
- Source: rmorison, ukho, microsoft

### PLAN-009 Plan for every dependency failing

**Must:** For each outside service, say what the user sees when it is slow, down or wrong, and whether the feature fails open or closed.

- Why: The failure will happen whether it was designed or not.
- Check: A table lists each dependency, its timeout and its failure behaviour.
- Source: archive, courtside

### PLAN-010 Fail closed on identity and permission

**Must:** If the service that decides access is unavailable, refuse.

- Why: Availability is recoverable, and disclosure is not.
- Check: The plan and a test cover the auth dependency being down.
- Source: archive, earlier-work

### PLAN-011 Do a small threat review for new entry points

**Must:** For each new route, input, token or integration, ask who could misuse it, what they could reach and what stops them.

- Why: Security added after launch is usually a redesign.
- Check: The plan lists the misuse cases and the matching tests.
- Source: ukho, earlier-work

### PLAN-024 Ask what personal data the feature needs

**Must:** Name each item, its purpose, where it is stored, who receives it and when it is deleted. Drop anything without a purpose.

- Why: It is far easier not to collect data than to remove it later.
- Check: The plan has this list, or says no personal data is involved.
- Source: practice

### PLAN-012 Plan data changes as additive steps

**Must:** Add the new shape, move readers and writers, and remove the old shape in a later release.

- Why: Old and new code run side by side during a deploy, and a rollback keeps the new data.
- Check: Could the currently live version run on the migrated database?
- Source: courtside

### PLAN-013 Capture the qualities as numbers

**Should:** Write targets for response time, volume, cost, retention and accessibility where they matter.

- Why: "Fast" and "cheap" cannot be tested.
- Check: Each target has a number and a way to measure it.
- Source: microsoft

### PLAN-014 Spike the unknown before committing to it

**Should:** Use a short, throwaway experiment to answer one question. Record the answer and delete the code.

- Why: Uncertainty hides in estimates until it is tested.
- Check: The spike has a question, a time limit and a written result.
- Source: microsoft, rmorison

## Breaking it down

### PLAN-015 Slice work so each piece can ship

**Must:** Prefer thin slices through every layer over finishing one layer at a time. Each slice leaves the main branch working.

- Why: Small slices give feedback early and are easy to undo.
- Check: Could the work stop after any slice and still be useful or harmless?
- Source: google-review, ukho

### PLAN-016 Put the riskiest slice first

**Must:** Start with the piece most likely to change the design.

- Why: Late surprises throw away the most work.
- Check: What is the biggest unknown, and is it in the first slice?
- Source: rmorison

### PLAN-017 Give every task its own check

**Must:** Name the files or area, the result and the command that proves it.

- Why: Agents and people both drift when a task has no finish line.
- Check: Each task ends with a verification step.
- Source: cc-bp, rmorison

### PLAN-018 Mark which tasks can run side by side

**Should:** Say what depends on what. Give parallel tasks separate files and a named owner.

- Why: Two workers in one file cost more than working in turn.
- Check: Do any two parallel tasks edit the same file?
- Source: rmorison

### PLAN-019 Plan the release and the way back

**Must:** Cover the staging test, the order of migration and deploy, what to watch and how to roll back.

- Why: A rollback invented during an incident is slow and often wrong.
- Check: The plan has release and rollback steps that have been tried or dry-run.
- Source: courtside

### PLAN-020 Name the approvals needed

**Must:** List each destructive, billed or account-level step and who must say yes.

- Why: The work stalls or oversteps when this is found halfway through.
- Check: Every such step in the plan is marked.
- Source: courtside

## Keeping it honest

### PLAN-021 Give estimates as ranges with assumptions

**Should:** Split anything too large to reason about, and say what would change the number.

- Why: A single figure hides the uncertainty the reader needs.
- Check: Does the estimate list its assumptions?
- Source: rmorison

### PLAN-025 Keep a short risk list

**Should:** For each real risk write the sign that it is happening, the response and an owner. Review it when the plan changes.

- Why: A named warning sign gets noticed in time.
- Check: Each risk has all three, and closed risks are marked.
- Source: practice

### PLAN-022 Update the plan when the facts change

**Must:** Correct the document in the same piece of work, and tell the owner if scope, cost or risk moved.

- Why: A stale plan misleads the next person or session.
- Check: Does the plan match what was built?
- Source: rmorison, coast

### PLAN-023 Review the result against the spec with fresh eyes

**Should:** Have someone who did not write it, or a clean session, check each requirement and report gaps only.

- Why: The author reads what they meant to build.
- Check: Each requirement is marked met, not met or changed.
- Source: cc-bp

## Sources

| Key | Title | Where | Checked |
| --- | --- | --- | --- |
| rmorison | Engineering standards by Rod Morison | https://github.com/rmorison/engineering-standards | 2026-12-26 |
| cc-bp | Best practices for Claude Code | https://code.claude.com/docs/en/best-practices | 2026-12-26 |
| archive | Owner's skills archive: TypeScript, Python, resilience, review and planning notes (general principles only) | private archive | 2026-12-26 |
| courtside | Courtside development standards, agent rules and source | https://github.com/talorh/courtside | 2026-12-26 |
| coast | Coast engineering standards | https://github.com/Up-Coast/coast-engineering-standards | 2026-12-26 |
| microsoft | Microsoft code-with engineering playbook | https://github.com/microsoft/code-with-engineering-playbook | 2026-12-26 |
| ukho | UK Home Office engineering guidance and standards | https://github.com/UKHomeOffice/engineering-guidance-and-standards | 2026-12-26 |
| earlier-work | Notes from the owner's earlier projects (general principles only) | private repository | 2026-12-26 |
| google-review | Google engineering practices: code review | https://github.com/google/eng-practices | 2026-12-26 |
| practice | Catalogue author's engineering judgement, not taken from a listed source | no external source | 2026-12-26 |
