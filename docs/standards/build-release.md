# Build and release

Building, publishing, deploying and rolling back software.

**Load when:** a task touches CI workflows, packages, artefacts, deployments or release steps.

## Building

### REL-001 Use one command for all checks

**Must:** Provide a single local command that runs what CI runs.

- Why: People and agents find failures before pushing.
- Check: Run it in a clean checkout; compare its steps with CI.
- Source: CSD, CCBP

### REL-002 Build once and promote it

**Must:** Build one artefact per version and move that same artefact through each environment.

- Why: A rebuild for production isn't what was tested.
- Check: Compare digests between staging and production.
- Source: UKART

### REL-003 Keep configuration outside the artefact

**Must:** Supply environment settings at deploy time.

- Why: The same build can then run everywhere.
- Check: Search the artefact for environment names and hosts.
- Source: UKART

### REL-004 Make builds repeatable

**Must:** Pin the runtime, tools and dependencies, and install from lock files.

- Why: The same commit should build the same way next month.
- Check: Build twice from clean and compare versions.
- Source: UKART, CDA

### REL-005 Use supported runtimes

**Must:** Check end-of-life dates when planning, and schedule upgrades before support ends.

- Why: Unsupported versions stop getting security fixes.
- Check: Compare pinned versions with endoflife.date.
- Source: CSD, EOL

### REL-006 Cancel outdated runs

**Should:** Set a concurrency group on pull request checks, but don't cancel a running deployment.

- Why: Old checks waste time, while a stopped deployment may be half done.
- Check: Push twice and watch both workflows.
- Source: CDA

## CI security

### REL-007 Pin actions to a full commit

**Must:** Use the full SHA with the version in a comment, or commit an `actions.lock` file made by `gh actions-lock`. Pin reusable workflows by SHA either way.

- Why: A tag can be moved to different code.
- Check: Search for `uses:` without a 40-character SHA, or run `gh actions-lock --verify`.
- Source: GHSEC, GHLOCK

### REL-008 Give the CI token the least access

**Must:** Default to `contents: read` and add permissions per job.

- Why: A compromised step gets only what that job has.
- Check: Every workflow has a `permissions` block.
- Source: GHSEC

### REL-009 Don't run fork code with secrets

**Must:** Use `pull_request` for untrusted code, and never check it out under `pull_request_target` with secrets.

- Why: A contributor's build script could steal them.
- Check: Search for `pull_request_target` and review each use.
- Source: GHSEC

### REL-010 Pass untrusted text through variables

**Must:** Put event titles, branch names and bodies in `env`, then quote them in the script.

- Why: Direct substitution can turn a title into a command.
- Check: Search `run:` blocks for `github.event`.
- Source: GHSEC

### REL-011 Don't leave git credentials behind

**Should:** Set `persist-credentials: false` on checkout unless a later step pushes.

- Why: Later steps can otherwise read the token.
- Check: Search checkout steps for the setting.
- Source: CDA

### REL-012 Use OIDC for cloud access

**Should:** Exchange the workflow identity for short-lived credentials.

- Why: There is no long-lived cloud key to leak.
- Check: List CI secrets that are static cloud keys.
- Source: GHSEC

### REL-013 Protect workflow files

**Should:** Require review from an owner for workflow and release changes.

- Why: A workflow edit can bypass every other check.
- Check: Does `CODEOWNERS` cover `.github/`?
- Source: GHSEC

### REL-014 Keep self-hosted runners off public repos

**Must:** Use hosted runners for public repositories.

- Why: Anyone can open a pull request that runs code on yours.
- Check: List runner access by repository.
- Source: GHSEC

### REL-029 Scan workflows as code

**Should:** Run `actionlint` and `zizmor` on every workflow change.

- Why: They catch script injection, wide permissions and risky triggers that reviewers miss.
- Check: Add an unquoted pull request title to a test workflow and expect a failure.
- Source: ACTLINT, ZIZMOR

### REL-030 Keep caches out of release jobs

**Must:** Build anything you publish without restoring a shared cache, and never cache credentials.

- Why: A less trusted run may have written the cache, and pull requests can read it.
- Check: Search release workflows for cache steps and `cache:` inputs.
- Source: GHCACHE, ZIZMOR

### REL-031 Distrust files from other workflows

**Must:** In a `workflow_run` job, treat downloaded artefacts as untrusted input and never run them.

- Why: The first workflow may have run a stranger's code.
- Check: Review each artefact download in a job with secrets or write access.
- Source: GHSEC

### REL-032 Keep actions up to date automatically

**Should:** Let a bot propose action updates after a waiting period.

- Why: GitHub raises no vulnerability alerts for actions pinned by SHA. Dependabot waits 3 days by default, except for security fixes.
- Check: Is `github-actions` in the Dependabot or Renovate config?
- Source: GHSEC, GHDEP

### REL-033 Set a time limit on every job

**Should:** Set `timeout-minutes` a little above the normal run time.

- Why: A stuck job otherwise runs for up to 6 hours.
- Check: Search workflows for jobs without it.
- Source: GHWF

### REL-034 Put deploy secrets behind an environment

**Must:** Store them in a protected environment limited to the release branch or tags.

- Why: A job can't read them until the environment's rules pass.
- Check: Run the deploy job from another branch and expect refusal.
- Source: GHENV

## Publishing

### REL-015 Publish through trusted publishing

**Should:** Publish npm packages from CI with OIDC instead of a stored token.

- Why: Each publish uses short-lived credentials.
- Check: No npm write token exists. On the date checked it needed npm 11.5.1 and Node 22.14.0 or later, and a hosted runner.
- Source: NPMTP

### REL-016 Attach provenance people can verify

**Should:** Generate an attestation for released binaries or images and document the verify command.

- Why: It links the artefact to its source and build, but only helps if someone checks it.
- Check: Run the documented verify command on a release.
- Source: GHATT

### REL-017 Version releases by meaning

**Must:** Use semantic versions for anything others depend on, and list breaking changes.

- Why: Users need to know whether an upgrade is safe.
- Check: Does the version match the change list?
- Source: UKART

### REL-018 Never replace a published version

**Must:** Publish a new version instead of changing an old one.

- Why: Copies would differ under one name.
- Check: Do tags and registry settings block overwrites?
- Source: UKART

### REL-019 Inspect the package before release

**Should:** List the files that will ship and test an install in an empty project.

- Why: Private or missing files are easy to overlook.
- Check: Run `npm pack --dry-run` or the equivalent.
- Source: PRACTICE

### REL-035 Lock releases once published

**Should:** Turn on immutable releases, attach every file to a draft, then publish.

- Why: The tag and files can't be changed afterwards, even with a stolen token.
- Check: Try to replace a file on a test release.
- Source: GHIMM

## Deploying

### REL-020 Give each resource one deployer

**Must:** Let one pipeline or tool own each deployed thing, with Workers Builds for Workers.

- Why: Competing deployers undo each other's work.
- Check: Is the owner listed in the repo?
- Source: CSD, CFTF

### REL-021 Deploy production from the main branch

**Must:** Release only reviewed commits that passed every check.

- Why: A deploy from a laptop can't be traced.
- Check: Match the live version to a commit on main.
- Source: CSD

### REL-022 Test in staging first

**Must:** Run the release and its smoke tests in staging with separate data.

- Why: It tests the deployment itself as well as the code.
- Check: Is a staging result linked to the release?
- Source: CSD, CCF

### REL-023 Ask before production changes

**Must:** Get the owner's clear approval before deploys, migrations and data changes.

- Why: They affect real people.
- Check: Is the approval recorded with the change?
- Source: CSD

### REL-024 Release in steps where risk is high

**Should:** Send a small share of traffic to the new version, and set the stop condition beforehand.

- Why: Problems reach fewer people.
- Check: What error rate stops the rollout?
- Source: CFGRAD

### REL-025 Change databases in compatible steps

**Must:** Add first, move the code, then remove old fields in a later release.

- Why: Old and new code run together during a deploy or rollback.
- Check: Run the previous version against the new schema.
- Source: CSD

### REL-036 Give each release flag an end date

**Must:** Record an owner and removal task when you add the flag.

- Why: Old flags add paths nobody tests.
- Check: List flags past their date.
- Source: FLAGS

### REL-037 Test flags on and off

**Must:** Test the state you plan to release and the state you would fall back to.

- Why: Turning a flag off is only a rollback if that path still works.
- Check: Does CI run both states?
- Source: FLAGS

## Recovery

### REL-026 Know the rollback before deploying

**Must:** Write and rehearse the rollback, including data changes that can't be undone.

- Why: An incident is a poor time to work it out.
- Check: Date of the last rehearsal is recorded.
- Source: APISEC, CFGRAD

### REL-027 Check the live result

**Must:** Test the main path and watch errors after each release.

- Why: A finished deploy command doesn't mean the app works.
- Check: Smoke test and error rate are part of the release steps.
- Source: CSD

### REL-028 Record what was released

**Must:** Keep the version, commit, time and person for each release.

- Why: It is the first question in an incident.
- Check: Can you find what was live last Tuesday?
- Source: UKART

## Sources

All checked 2026-12-26.

| Key | Title | Location |
| --- | --- | --- |
| CSD | Courtside development standards | oss-courtside/docs/development-standards.md |
| CCBP | Claude Code: best practices | https://code.claude.com/docs/en/best-practices |
| UKART | UK Home Office: immutable artefacts | https://github.com/UKHomeOffice/engineering-guidance-and-standards/blob/main/docs/patterns/immutable-artefacts.md |
| CDA | cloudflared Ansible role: agent instructions and lint, CI and pre-commit config | cloudflared_ansible/AGENTS.md |
| EOL | endoflife.date support dates | https://endoflife.date/ |
| GHSEC | GitHub Actions: secure use reference | https://docs.github.com/en/actions/reference/security/secure-use |
| NPMTP | npm: trusted publishing | https://docs.npmjs.com/trusted-publishers |
| GHATT | GitHub: artifact attestations | https://docs.github.com/en/actions/concepts/security/artifact-attestations |
| PRACTICE | Author's own project practice, restated in general terms | No public source |
| CFTF | Cloudflare: Terraform best practices | https://developers.cloudflare.com/terraform/best-practices/ |
| CCF | Courtside Cloudflare standards | oss-courtside/docs/cloudflare-standards.md |
| CFGRAD | Cloudflare: gradual deployments | https://developers.cloudflare.com/workers/versions-and-deployments/gradual-deployments/ |
| APISEC | API Security Checklist | https://github.com/shieldfy/API-Security-Checklist (commit e454dbe) |
| GHLOCK | GitHub: workflow dependency lockfiles | https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles |
| ACTLINT | actionlint | https://github.com/rhysd/actionlint |
| ZIZMOR | zizmor: audit rules | https://docs.zizmor.sh/audits/ |
| GHCACHE | GitHub Actions: dependency caching | https://docs.github.com/en/actions/reference/workflows-and-actions/dependency-caching |
| GHDEP | GitHub: Dependabot options | https://docs.github.com/en/code-security/dependabot/working-with-dependabot/dependabot-options-reference |
| GHWF | GitHub Actions: workflow syntax | https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax |
| GHENV | GitHub Actions: deployments and environments | https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments |
| GHIMM | GitHub: immutable releases | https://docs.github.com/en/code-security/supply-chain-security/understanding-your-software-supply-chain/immutable-releases |
| FLAGS | Feature toggles, by Pete Hodgson | https://martinfowler.com/articles/feature-toggles.html |
