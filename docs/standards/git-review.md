# Git and review

Branches, commits, pull requests and code review, by people or agents.

**Load when:** Committing, opening a pull request or reviewing a change.

**Must** rules hold unless the project records an exception. **Should** rules are the default, and a departure needs a reason.

## Branches

### GIT-001 Do each change on its own short-lived branch

**Must:** Name it `feature/<name>` or `fix/<name>`.

- Why: Isolated work can be reviewed, tested and dropped.
- Check: The branch holds one topic.
- Source: courtside, decisions

### GIT-002 Never commit straight to the production branch

**Must:** Merge to staging, test there, then fast-forward `main` to the same commit. A project with no staging uses a reviewed pull request into `main`.

- Why: What goes live should be exactly what was tested.
- Check: Branch protection is on, and the released commit equals the tested one.
- Source: courtside, decisions

### GIT-003 Know whether a push deploys

**Must:** Say so in the README and `AGENTS.md`. If it does, let only the release command push that branch.

- Why: An innocent push should not be a release.
- Check: The docs answer "what happens when I push to main?"
- Source: courtside

### GIT-004 Do not force-push shared branches

**Must:** On your own branch, use `--force-with-lease`.

- Why: A plain force push silently discards other people's work.
- Check: Protection refuses force pushes on shared branches.
- Source: rmorison

### GIT-005 Use a separate worktree for each parallel task

**Should:** Give every agent or task its own folder.

- Why: Two writers in one checkout overwrite each other.
- Check: `git worktree list` shows one folder per active task.
- Source: courtside, cc-bp

## Commits

### GIT-006 Commit one finished idea at a time

**Must:** Each commit passes the checks and makes sense alone.

- Why: It makes review, bisecting and undoing simple.
- Check: Could this commit be reverted without losing something else?
- Source: courtside, google-review

### GIT-007 Run the checks before committing

**Must:** Chain them, such as `npm run check && git commit`.

- Why: Broken commits waste everyone else's time.
- Check: A pre-commit hook or CI shows the check passed.
- Source: courtside

### GIT-008 Write what changed and why

**Must:** Start with a short instruction-style line that stands alone. Add the reason and any limits in the body.

- Why: The message is what people find years later.
- Check: Does the first line make sense in a list of a hundred?
- Source: google-review

### GIT-026 Use Conventional Commits only if a tool reads them

**Should:** Where releases are built from commit messages, use `feat:` and `fix:`, and mark breaking changes with `!` or a `BREAKING CHANGE:` footer. Otherwise write plainly.

- Why: The prefix is useful when it sets the version, and is noise when nothing reads it.
- Check: The release tool's config and the commit check use the same types.
- Source: conventional

### GIT-009 Leave out AI attribution and AI tells

**Must:** Write commit messages and pull requests as the owner would by hand: plain sentences about the change. Do not add `Co-Authored-By` lines for tools, session links or generated-by notes. Do not say a tool wrote or helped with the change, or refer to the prompt or the conversation. Leave out emoji, Markdown headings and bold in commit messages, "This commit" and "This PR" run-ups, closing summaries and words such as "comprehensive", "robust" and "seamless".

- Why: This is the owner's rule for their repositories, and it overrides tool defaults. The message records the change, not how it was written.
- Check: A commit-message hook refuses the credit lines. Before committing, read the message and ask whether anything in it shows a tool wrote it.
- Source: courtside, decisions

### GIT-010 Review the staged diff before committing

**Must:** Read `git diff --staged` and stage files by name.

- Why: "Add everything" picks up secrets, debris and other people's work.
- Check: No unrelated files in the commit.
- Source: courtside

### GIT-011 Scan every commit, message and push for secrets

**Must:** Use hooks installed by the project's setup, and scan again in CI.

- Why: Once pushed, a secret must be rotated.
- Check: Commit a dummy key and see it refused.
- Source: courtside, microsoft

### GIT-012 Do not rewrite pushed history to hide a mistake

**Should:** Fix it with a new commit. A leaked secret is rotated, not just erased.

- Why: Copies already exist, and rewriting breaks other checkouts.
- Check: Is anyone relying on the old history?
- Source: courtside

## Pull requests

### GIT-013 Get permission before pushing or creating remotes

**Must:** An agent pushes, opens pull requests or publishes only when asked.

- Why: Publishing is hard to take back.
- Check: The request or project rules clearly cover it.
- Source: courtside

### GIT-014 Keep changes small enough to review properly

**Must:** Split by behaviour. Put refactors, formatting and dependency bumps in their own change.

- Why: Large mixed changes get skimmed.
- Check: Can the reviewer hold it in their head in one sitting?
- Source: google-review, ukho

### GIT-015 Describe the change for someone without the context

**Must:** Cover the problem, the approach, how it was tested, the risk and how to undo it.

- Why: The reviewer should not have to work out the intent.
- Check: The description answers all five.
- Source: google-review, microsoft

### GIT-016 Attach evidence of the result

**Should:** Include test output, and screenshots for visible changes at phone and desktop sizes.

- Why: It shows what a diff cannot.
- Check: Visible changes have an image.
- Source: cc-bp, google-review

### GIT-017 Update docs and the changelog in the same change

**Must:** Use the project's changelog format.

- Why: Later never comes, and the docs start lying.
- Check: The diff touches the docs that describe this behaviour.
- Source: courtside, decisions

### GIT-028 Read the release notes before an upgrade

**Must:** Upgrade one major version at a time. List the breaking changes that apply here and what was tested.

- Why: Passing tests do not show changed defaults or dropped support.
- Check: The pull request links the notes and says which changes matter.
- Source: practice

## Review

### GIT-018 Make two passes over every change

**Must:** First check it against the standards and security rules. Then read it fresh, asking what it could break for a user.

- Why: One pass tends to find only one kind of fault.
- Check: Both passes and their findings are noted.
- Source: courtside

### GIT-019 Have someone other than the author review risky work

**Must:** For agent-written code, use a person or a fresh session that has not seen the reasoning.

- Why: Authors read what they meant.
- Check: Auth, payment, data and infrastructure changes show an independent review.
- Source: cc-bp, coast

### GIT-020 Look at design and behaviour before style

**Must:** Ask whether the change should exist, whether it works at the edges and whether it is too complex.

- Why: Naming comments on the wrong design are wasted.
- Check: Do the first comments address design?
- Source: google-review

### GIT-027 Read the parts of a diff people skip

**Must:** Check lock files, generated files, migrations, permissions and deleted tests.

- Why: A new package or a lost check is easy to hide in a long diff.
- Check: The review names each such file and what it changes.
- Source: practice

### GIT-021 Verify a finding before raising it

**Must:** Give the file, the input that triggers it and the result. Mark guesses as questions.

- Why: False alarms teach people to ignore review.
- Check: Each finding has a concrete failure case.
- Source: archive

### GIT-022 Approve when the code is clearly better

**Should:** Do not hold out for perfection. Prefix optional points with "Nit:".

- Why: Endless polishing blocks real improvements.
- Check: Is every blocking comment about correctness, safety or upkeep?
- Source: google-review

### GIT-023 Review the code, explain the reason

**Should:** Comment on the change and never the person.

- Why: People act on reasons and resist verdicts.
- Check: Does each request say why?
- Source: google-review

### GIT-024 Answer a review request within a working day

**Should:** A short reply saying when is enough.

- Why: Slow review pushes people towards larger changes.
- Check: Look at the time to first response.
- Source: google-review

### GIT-025 Settle every comment

**Must:** Fix it, explain why not or agree on a follow-up with an owner. Do not follow a suggestion you believe is wrong without saying so.

- Why: Silent dismissal hides disagreement.
- Check: No open threads at merge.
- Source: google-review

## Where sources disagreed

- Branching: Rod Morison's standards use GitHub Flow. Courtside and Decisions go through a staging branch, so GIT-002 does too, with pull requests to `main` as the fallback.
- Attribution: tool defaults add AI credit lines. The owner's repositories refuse them, and anything else that shows a tool wrote the message (GIT-009).

## Sources

| Key | Title | Where | Checked |
| --- | --- | --- | --- |
| courtside | Courtside development standards, agent rules and source | https://github.com/talorh/courtside | 2026-12-26 |
| decisions | Decisions development standards and agent rules | private repository | 2026-12-26 |
| rmorison | Engineering standards by Rod Morison | https://github.com/rmorison/engineering-standards | 2026-12-26 |
| cc-bp | Best practices for Claude Code | https://code.claude.com/docs/en/best-practices | 2026-12-26 |
| google-review | Google engineering practices: code review | https://github.com/google/eng-practices | 2026-12-26 |
| microsoft | Microsoft code-with engineering playbook | https://github.com/microsoft/code-with-engineering-playbook | 2026-12-26 |
| ukho | UK Home Office engineering guidance and standards | https://github.com/UKHomeOffice/engineering-guidance-and-standards | 2026-12-26 |
| coast | Coast engineering standards | https://github.com/Up-Coast/coast-engineering-standards | 2026-12-26 |
| archive | Owner's skills archive: TypeScript, Python, resilience, review and planning notes (general principles only) | private archive | 2026-12-26 |
| conventional | Conventional Commits 1.0.0 | https://www.conventionalcommits.org/en/v1.0.0/ | 2026-12-26 |
| practice | Catalogue author's engineering judgement, not taken from a listed source | no external source | 2026-12-26 |
