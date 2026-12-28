# Terraform

Writing, testing and changing infrastructure with Terraform.

**Load when:** a task touches `.tf` files, Terraform state, plans or providers.

## Layout

### TF-001 Start with one flat root module

**Must:** Keep resources in a flat root, and add a module only when real code is reused.

- Why: Early modules hide the plan and make problems harder to reproduce.
- Check: Is each module called more than once, or published for reuse?
- Source: CFTF, CSD

### TF-002 Split roots by blast radius

**Must:** Give each environment, account or separately owned area its own root and state.

- Why: One apply should only be able to change what its owner expects.
- Check: Can a staging apply touch any production resource?
- Source: CFTF, TFSKILL

### TF-003 Use predictable file names

**Should:** Use `terraform.tf`, `providers.tf`, `variables.tf`, `locals.tf` and `outputs.tf`, with resources split by subject.

- Why: People and agents can find things without searching.
- Check: Compare the root's files with this list.
- Source: HCSTYLE, CSD

### TF-031 Don't separate environments with CLI workspaces

**Must:** Give each environment its own directory and backend, and leave the CLI workspace as `default`.

- Why: Workspaces share one backend and its credentials, and the selected one is easy to get wrong.
- Check: Search for `terraform.workspace` and `workspace select`.
- Source: HCWORK, GCPTF

### TF-004 Avoid dynamic blocks

**Should:** Write nested blocks out unless the repetition is large and stable.

- Why: Logic in HCL makes the plan harder to predict.
- Check: Search for `dynamic` and ask for the reason.
- Source: CFTF, CSD

### TF-005 Keep provisioners as a last resort

**Should:** Use provider resources, images or Ansible before `local-exec` and `remote-exec`.

- Why: Provisioner results aren't tracked in the plan, and output can leak secrets.
- Check: Search for `provisioner` and `null_resource`.
- Source: TFSKILL

### TF-032 Keep provider and backend blocks in the root

**Must:** In a shared module, declare only `required_providers` with a minimum version, and take aliased providers through `configuration_aliases`.

- Why: A module with its own provider block can't use `count`, `for_each` or `depends_on`, and is hard to remove.
- Check: Search module folders for `provider "` and `backend "`.
- Source: HCMOD, GCPTF

### TF-033 Publish modules with a contract

**Should:** Give a shared module semantic version tags, a tested example, and a README with generated inputs and outputs.

- Why: Callers need to know what an upgrade changes without reading the code.
- Check: Does CI test the example and fail when the generated docs are out of date?
- Source: GCPTF, HCSTYLE

### TF-034 Read only the values you need from another root

**Should:** Look values up with a data source or a published setting before using `terraform_remote_state`.

- Why: Reading one output that way needs access to the whole state, secrets included.
- Check: Search for `terraform_remote_state` and ask who can read that state.
- Source: HCREMOTE

## Names and values

### TF-006 Name resources by role

**Must:** Use singular `snake_case` nouns that don't repeat the resource type.

- Why: The address should read clearly in a plan.
- Check: Review new addresses in the plan.
- Source: HCSTYLE, CSD

### TF-007 Use for_each for named things

**Must:** Key repeated resources by a stable name, and keep `count` for none or one.

- Why: Removing an item from an indexed list moves every later address.
- Check: Search for `count.index`.
- Source: HCSTYLE, TFSKILL

### TF-008 Describe and type every variable

**Must:** Give every variable a type and description, and every output a description.

- Why: They are the module's contract.
- Check: Run `tflint` with the documented and typed variable rules.
- Source: HCSTYLE

### TF-009 Validate values that could do harm

**Must:** Add `validation` to ids, hostnames, ranges and environment names.

- Why: A clear early error is better than a wrong resource.
- Check: Test one bad value for each rule.
- Source: HCSTYLE, REMOTE

### TF-010 Keep each fact in one place

**Should:** Read shared rules or records from one file or local, not repeated literals.

- Why: Copies drift.
- Check: Search for repeated ids, hosts and expressions.
- Source: CSD

### TF-011 Keep ids and personal details out of code

**Must:** Pass account ids, zone ids, emails and addresses as inputs.

- Why: The code can then be shared and reused safely.
- Check: Scan `.tf` files for ids and email addresses.
- Source: CSD

### TF-035 Take outputs from resources

**Should:** Build outputs from resource attributes, not by passing an input variable through.

- Why: Only a resource reference makes the caller wait until the resource exists.
- Check: Search output values for `var.`.
- Source: GCPTF, AWSTF

### TF-036 Let references set the order

**Should:** Use `depends_on` only for a dependency Terraform can't see, with a comment that names it.

- Why: It makes plans more cautious, with more values unknown until apply.
- Check: Does each `depends_on` have a comment?
- Source: HCDEP, GCPTF

## Versions

### TF-012 Bound Terraform and provider versions

**Must:** Set `required_version` and constrain each provider to a tested range.

- Why: An unplanned upgrade can change or replace resources.
- Check: Are both present in every root?
- Source: HCSTYLE, TFSKILL

### TF-013 Commit the dependency lock file

**Must:** Commit `.terraform.lock.hcl` with checksums for every platform in use.

- Why: It keeps CI and local runs on the same provider builds.
- Check: Run `terraform init -lockfile=readonly` in CI.
- Source: HCSTYLE, CSD

### TF-037 Pin remote modules exactly

**Must:** Use an exact version for registry modules and a full commit hash for Git sources.

- Why: The lock file covers providers, not modules, so a range or branch can change under you.
- Check: Run `tflint` with `terraform_module_pinned_source` and `terraform_module_version` set to `exact`. Read Git refs by eye, as tags also pass.
- Source: HCLOCK, TFLINT

### TF-014 Upgrade in a separate change

**Should:** Read the changelog and change providers apart from feature work.

- Why: A mixed plan hides which change caused what.
- Check: Does the upgrade change contain only version files and needed fixes?
- Source: TFSKILL, CSD

### TF-015 Run a supported release

**Must:** Check Terraform's support dates when planning and leave ended releases.

- Why: Ended releases get no fixes. On the date checked, 1.17 and 1.16 were supported.
- Check: Compare `terraform version` with the support table.
- Source: EOL

### TF-038 Rehearse major provider upgrades

**Must:** Back up state, follow the provider's upgrade guide, and reach a plan with no unexplained change before applying.

- Why: Renamed resources and attributes can show as replacements. Moving Cloudflare from v4 to v5 goes through v4.52.5 first, then its `tf-migrate` tool.
- Check: Is the backup's location recorded, and does the plan show no destroys?
- Source: CFV5

### TF-039 Use one of Terraform or OpenTofu per state

**Must:** Name the tool and version in the README and CI, and treat a switch as a migration with a state backup.

- Why: The two have drifted apart in features and state handling, so mixing them can leave state one can't read.
- Check: Do CI, the README and `required_version` agree?
- Source: OTMIG

## State and secrets

### TF-016 Use remote state with locking

**Must:** Store shared state in an access-controlled remote backend with locking on.

- Why: Two applies at once can corrupt state.
- Check: Read the backend block. For S3-compatible storage, set `use_lockfile` (Terraform 1.10 or later).
- Source: CFSTATE, TFSKILL

### TF-017 Treat state and plans as secret

**Must:** Keep state, plan files and `.terraform/` out of git, and limit who can read them.

- Why: They can hold passwords and tokens in plain text.
- Check: `git ls-files` shows none of these files.
- Source: HCSENS, HCSTYLE

### TF-018 Keep secret values out of state

**Must:** Use ephemeral values or write-only arguments where supported, or set the secret outside Terraform.

- Why: `sensitive = true` only hides the display; the value is still stored.
- Check: Search the plan for secret attributes, and for `data` blocks that read a secret, which also store it. Ephemeral values need 1.10 and write-only arguments 1.11.
- Source: HCSENS

### TF-019 Pass credentials through the environment

**Must:** Give the provider and backend their credentials by environment or workload identity.

- Why: Values in HCL or backend config can end up in files.
- Check: Search for tokens in `.tf`, `.hcl` and `.tfvars` files.
- Source: CFSTATE, CSD

### TF-020 Give planning a read-only credential

**Should:** Use separate credentials for plan and apply.

- Why: A pull request job shouldn't be able to change anything. A read-only state token can't lock, so that plan needs `-lock=false`.
- Check: Try a write with the plan credential and expect refusal.
- Source: CFSTATE

### TF-040 Back up state and practise restoring it

**Must:** Turn on versioning for the state bucket, or save a `terraform state pull` copy to a protected place before each apply.

- Why: Lost or damaged state means importing everything again. R2 has no object versioning, so state there needs a separate copy.
- Check: Restore a copy to a scratch backend and run a plan against it.
- Source: HCS3, R2S3

### TF-041 Find the lock holder before unlocking

**Must:** Confirm that the run holding a lock has ended before using `force-unlock`, and never use `-lock=false` to apply.

- Why: Unlocking under a live apply lets two runs write the same state.
- Check: Search pipelines for `force-unlock` and `-lock=false`; only a read-only plan (TF-020) may skip the lock.
- Source: HCRECOVER

### TF-042 Guard against the wrong account

**Must:** Use credentials that reach only one environment, and set the provider's account check where it has one.

- Why: A correct plan run against the wrong account still does damage. AWS has `allowed_account_ids`.
- Check: Plan staging with another environment's credentials and expect refusal.
- Source: AWSPROV, CFTF

## Changes

### TF-021 Apply the plan that was reviewed

**Must:** Save the plan, review it, and apply that same file.

- Why: A fresh plan can include changes nobody read. If state has moved on, plan again and review the new plan.
- Check: The apply command names a saved plan file.
- Source: TFSKILL, CSD, CFTFFLOW

### TF-022 Get approval for every apply

**Must:** Have the owner approve production applies, and never use `-auto-approve` on an unreviewed plan.

- Why: An apply can delete live data.
- Check: Does the pipeline stop for approval?
- Source: TFSKILL, CSD

### TF-023 Explain every replace and delete

**Must:** List each destroy or replacement with its reason and rollback before approval.

- Why: These are where outages and data loss happen.
- Check: `terraform show` on the plan; count destroys.
- Source: TFSKILL

### TF-024 Protect stateful resources

**Must:** Set `prevent_destroy` on databases, buckets and other data stores, and turn on the provider's own deletion protection where it has one.

- Why: A small rename or edit can otherwise delete data. `prevent_destroy` goes away with the block, so deleting the block still destroys the resource.
- Check: Plan a destroy in a test and expect an error. Read every deleted resource block in the diff.
- Source: CSD, HCLIFE

### TF-025 Move, import and remove with blocks

**Must:** Use `moved`, `import` and `removed` blocks, not state commands typed by hand.

- Why: The change can be reviewed and repeated. `removed` needs 1.7 or later, and destroys the object unless it sets `destroy = false`.
- Check: A rename or adoption plan shows no destroys.
- Source: TFSKILL, CSD

### TF-043 Import until the plan is empty

**Must:** Import with nothing added, changed or destroyed, then plan again and expect no changes.

- Why: A difference at import means the code doesn't describe the real thing, and the apply would change it. Generated configuration is only a draft.
- Check: The plan summary reads `0 to add, 0 to change, 0 to destroy` beside the import count.
- Source: CFIMPORT, HCIMPORT

### TF-026 Avoid targeted applies

**Should:** Keep `-target` for recovery and follow it with a full plan.

- Why: It leaves the rest of the configuration unapplied.
- Check: Search pipelines and runbooks for `-target`.
- Source: TFSKILL

### TF-027 Manage a resource with one tool

**Must:** Don't change Terraform-managed resources in a dashboard or another tool.

- Why: The next apply reverts the change.
- Check: Does each difference found by the drift job (TF-044) have an owner?
- Source: CFTF

### TF-044 Look for drift on a schedule

**Should:** Run `terraform plan -detailed-exitcode` on a schedule with the read-only credential, and alert on exit code 2.

- Why: Changes made by hand otherwise surface in someone else's plan. Exit code 1 is an error, not drift.
- Check: Change a test resource by hand and confirm the alert.
- Source: HCPLAN, CFDRIFT

### TF-045 Run one apply at a time

**Must:** Queue applies for each root in merge order, and never cancel one that is running.

- Why: An interrupted apply can leave resources out of state, and applies out of order can undo newer work.
- Check: The apply job has a concurrency group with `cancel-in-progress: false`.
- Source: CFTFFLOW

### TF-046 Look inside updates for removed items

**Must:** List the rules dropped from any resource that holds a list, such as `cloudflare_ruleset`, and keep each rule's `ref` stable.

- Why: A deleted firewall rule shows as an update, so counting destroys misses it. A changed `ref` replaces the rule and its id.
- Check: Compare `before` and `after` rules in the plan JSON.
- Source: CFREMOVES, CFRULEID

### TF-047 Keep moved blocks until every state has them

**Should:** Leave `moved` blocks in place until every state has applied them, and treat removing one from a shared module as a breaking change.

- Why: A state that missed the move plans a destroy and a create.
- Check: Does the change that removes a block list the states already updated?
- Source: HCMOVED

### TF-048 Ignore changes narrowly

**Should:** Name single attributes in `ignore_changes`, with a comment saying what else sets them.

- Why: `all` hides drift and stops every later update.
- Check: Search for `ignore_changes` and read each reason.
- Source: HCLIFE

### TF-049 Plan within the provider's rate limits

**Should:** Split a root whose refresh nears the API limit, and don't run several large plans on one user's token.

- Why: Cloudflare allows 1,200 requests in 5 minutes for each user, and the provider's own limiter covers only one provider instance.
- Check: Search plan logs for status 429 and retries.
- Source: CFPROV, GCPTF

### TF-050 Name the cost of a change

**Should:** List new, resized and removed billable resources in the review, with an estimate for the large ones.

- Why: The plan shows no prices.
- Check: Does the change description mention cost when billable resources change?
- Source: TFSKILL

## Checks

### TF-028 Run static checks on every change

**Must:** Run `terraform fmt -check`, `terraform validate` and a linter in CI.

- Why: They catch simple mistakes without credentials.
- Check: CI fails on a badly formatted file.
- Source: HCSTYLE

### TF-029 Test logic with mock providers

**Should:** Write `terraform test` cases for conditions, validation and naming with mocks.

- Why: They run quickly and touch no real account. Mocks need 1.7 or later.
- Check: Break a condition and confirm a test fails.
- Source: TFSKILL, CSD

### TF-030 Scan configuration for security

**Should:** Run a scanner such as Trivy or Checkov and record accepted exceptions.

- Why: Open access and missing encryption are easy to miss by eye.
- Check: Does each ignored finding give a reason?
- Source: TFSKILL, HCSTYLE

### TF-051 Block with conditions, warn with checks

**Must:** Use variable validation, `precondition` or `postcondition` for anything that must stop an apply.

- Why: A failing `check` block only prints a warning, and the run still succeeds.
- Check: Break each condition in a test and expect it with `expect_failures`.
- Source: HCVALID

### TF-052 Enforce hard limits on the plan

**Should:** Write rules that must never be broken as tested policy, and run it on the plan JSON before apply.

- Why: Source scans miss values that come from variables and modules. Conftest works with any backend; the plan JSON is as secret as state.
- Check: Does each policy have one passing and one failing test?
- Source: CONFTEST

## Sources

All checked 2026-12-26.

| Key | Title | Location |
| --- | --- | --- |
| CFTF | Cloudflare: Terraform best practices | https://developers.cloudflare.com/terraform/best-practices/ |
| CSD | Courtside development standards | oss-courtside/docs/development-standards.md |
| TFSKILL | Terraform skill by Anton Babenko | https://github.com/antonbabenko/terraform-skill (commit f5a1959) |
| HCSTYLE | HashiCorp Terraform style guide, read through its agent skill | https://github.com/hashicorp/agent-skills (commit 5e30fa5) |
| REMOTE | Remote access Terraform: variable validation | remote-access/terraform/variables.tf |
| EOL | endoflife.date support dates | https://endoflife.date/ |
| CFSTATE | Cloudflare: store Terraform state in R2 | https://developers.cloudflare.com/terraform/versioning-with-git/store-state-remotely/ |
| HCSENS | HashiCorp: manage sensitive data | https://developer.hashicorp.com/terraform/language/manage-sensitive-data |
| CFTFFLOW | Cloudflare: recommended Terraform workflow | https://developers.cloudflare.com/terraform/versioning-with-git/recommended-workflow/ |
| CFREMOVES | Cloudflare: see what a change removes | https://developers.cloudflare.com/terraform/versioning-with-git/see-what-a-change-removes/ |
| CFDRIFT | Cloudflare: spot changes made in the dashboard | https://developers.cloudflare.com/terraform/versioning-with-git/spot-changes-made-in-the-dashboard/ |
| CFIMPORT | Cloudflare: import and verify | https://developers.cloudflare.com/terraform/configure-resources/bring-existing-configuration-into-terraform/import-and-verify/ |
| CFRULEID | Cloudflare: rule id changes in Terraform | https://developers.cloudflare.com/terraform/troubleshooting/rule-id-changes/ |
| CFPROV | Cloudflare Terraform provider documentation | https://github.com/cloudflare/terraform-provider-cloudflare/blob/main/docs/index.md |
| CFV5 | Cloudflare Terraform provider: version 5 migration guide | https://github.com/cloudflare/terraform-provider-cloudflare/blob/main/docs/guides/version-5-migration.md |
| R2S3 | Cloudflare: R2 S3 API compatibility | https://developers.cloudflare.com/r2/api/s3/api/ |
| HCWORK | HashiCorp: manage CLI workspaces | https://developer.hashicorp.com/terraform/cli/workspaces |
| HCMOD | HashiCorp: providers within modules | https://developer.hashicorp.com/terraform/language/modules/develop/providers |
| HCREMOTE | HashiCorp: remote state data | https://developer.hashicorp.com/terraform/language/state/remote-state-data |
| HCDEP | HashiCorp: depends_on | https://developer.hashicorp.com/terraform/language/meta-arguments/depends_on |
| HCLOCK | HashiCorp: dependency lock file | https://developer.hashicorp.com/terraform/language/files/dependency-lock |
| HCLIFE | HashiCorp: lifecycle | https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle |
| HCS3 | HashiCorp: S3 backend | https://developer.hashicorp.com/terraform/language/backend/s3 |
| HCRECOVER | HashiCorp: recover state | https://developer.hashicorp.com/terraform/cli/state/recover |
| HCPLAN | HashiCorp: plan command | https://developer.hashicorp.com/terraform/cli/commands/plan |
| HCIMPORT | HashiCorp: import resources | https://developer.hashicorp.com/terraform/language/import |
| HCMOVED | HashiCorp: refactor modules | https://developer.hashicorp.com/terraform/language/modules/develop/refactoring |
| HCVALID | HashiCorp: validate configuration | https://developer.hashicorp.com/terraform/language/validate |
| GCPTF | Google Cloud: Terraform best practices | https://docs.cloud.google.com/docs/terraform/best-practices/general-style-structure |
| AWSTF | AWS Prescriptive Guidance: Terraform AWS provider best practices | https://docs.aws.amazon.com/prescriptive-guidance/latest/terraform-aws-provider-best-practices/introduction.html |
| AWSPROV | Terraform AWS provider documentation | https://registry.terraform.io/providers/hashicorp/aws/latest/docs |
| OTMIG | OpenTofu: migrate from Terraform | https://opentofu.org/docs/intro/migration/ |
| TFLINT | TFLint bundled Terraform rules | https://github.com/terraform-linters/tflint-ruleset-terraform/tree/v0.17.0/docs/rules |
| CONFTEST | Conftest documentation | https://www.conftest.dev/ |
