# How it works

This is for someone deciding whether to trust this project with an account, or changing how it runs.
[Getting started](getting-started.md) is the walk-through, and [Decisions](decisions.md) says why each choice was made.
When the code and this page disagree, one of them is wrong.

## The parts

| Part | Where | Its job |
|---|---|---|
| Playbook | `site.yml` | Runs the role for each account, then for each zone |
| Inventory | `inventory/hosts.yml` | Names the accounts and zones. Each one is a host that Ansible never logs in to |
| Variables | `group_vars/`, `host_vars/` | The account and zone IDs and the stacks each host runs |
| Role | `roles/terraform_oneshot/` | Runs one stack from an empty folder to a deleted one |
| Module | `cloud.terraform.terraform`, from Red Hat's `cloud.terraform` collection | Runs `terraform init`, `plan` and `apply` |
| Stacks | `terraform/<product>/` | The Terraform, copied from [cloudflare-terraform](https://github.com/talorh/cloudflare-terraform) |
| Terraform and the Cloudflare provider | On the machine that runs Ansible | Call Cloudflare's API |

Ansible decides what runs, where and in which order. Terraform decides how to create it.

Accounts run before zones. If any account fails, the run stops there and no zone is touched.

## One run of one stack

| Step | What the role does | Where to read it |
|---|---|---|
| 1 | Checks the inputs: the token is in the environment, Terraform is installed, each stack has a folder and each file asked for exists | `tasks/preflight.yml` |
| 2 | Makes a private working folder that only you can open | `tasks/stack.yml` |
| 3 | Copies the stack's files into it. State, plans, variables files, `.terraform` and tests are never copied | `tasks/prepare.yml` |
| 4 | Stops if the stack has a link, a `.tf.json` file or a `backend` or `cloud` block, or was given a variable it doesn't declare | `tasks/prepare.yml` |
| 5 | Writes the variables to `terraform.tfvars.json`, which only you can read | `tasks/prepare.yml` |
| 6 | Runs `terraform init` with the stack's lock file, then `terraform plan`. Saves the plan | `tasks/plan.yml` |
| 7 | Stops if the plan would import, change or destroy anything | `tasks/plan.yml` |
| 8 | With `--check`: prints the plan and goes to step 11 | `tasks/plan.yml` |
| 9 | Applies the saved plan, so what runs is what was planned | `tasks/apply.yml` |
| 10 | Reads the state with `terraform show -json` and reports each resource's address and ID, and the outputs | `tasks/created.yml` |
| 11 | Deletes the working folder, on success or failure | `tasks/stack.yml` |

If any step from 3 to 10 fails, the role reads the state first and puts what was already created in the failure
message. Then it deletes the folder and fails.

## What a second run does

Terraform uses state to know that an object in Cloudflare is the one in your code. With no state, every run believes
nothing exists yet, and tries to create all of it.

| What the stack makes | A second run |
|---|---|
| Something Cloudflare allows only one of, such as an identical DNS record or a second ruleset for one phase of a zone | Fails. Cloudflare refuses the repeat |
| A setting that exists once, such as a zone setting or DNSSEC | Sets it again to the same value, and reports it as created |
| Something Cloudflare allows two of | Makes a second copy |

So treat each stack on each host as something you run once. After a run that worked, take the stack out of
`terraform_oneshot_stacks`, or you will run it again the next time you run the playbook.

The first row was tested against a stand-in for Cloudflare's API, for DNS records. The ruleset limit comes from
[cloudflare-terraform's notes](https://github.com/talorh/cloudflare-terraform/blob/main/AGENTS.md#traps). The other
two rows follow from how Terraform works and weren't tested here.

### What is already in your account

A run can't take over something that exists. Three cases matter.

| Case | Example | What to do |
|---|---|---|
| The stack creates the thing itself | The `zone` stack adds a new domain. The `account` stack includes the account | Use these stacks only for something new, or use `files` to leave that part out |
| A setting already has a value | `cloudflare_zone_dns_settings` in the `dns` stack | The run overwrites it. Copy your current values into the variables first, or leave the file out |
| An object of the same name exists | A DNS record you made in the dashboard | The run fails on it. Take it out of the variables |

To bring an existing account into code, use
[cloudflare-terraform's discovery tool](https://github.com/talorh/cloudflare-terraform/tree/main/discover) or the
[Ansible collection's export](https://github.com/talorh/ansible-collection-cloudflare).

## When a run fails half-way

Terraform doesn't roll back. What it created before the failure stays in Cloudflare. The failure message lists each
one:

```text
Stack dns failed at "Apply the plan".

Error: failed to make http request
  with cloudflare_dns_record.this["broken"], ...

Terraform had already created these. They aren't rolled back, and no state is kept:
  - cloudflare_dns_record.certificate_authority id=<32 characters>
  - cloudflare_dns_record.this["www"] id=<32 characters>
Running this stack again will try to create them a second time.
```

A resource marked `(created, then failed part-way)` exists but may be incomplete.

Then either delete what was made and run again, or take what was made out of the variables and run for the rest.

## What is on disk, and for how long

| Thing | Where | Holds secrets | Goes |
|---|---|---|---|
| Working folder | `terraform_oneshot.<random>` in the system's temporary folder, or in `terraform_oneshot_temp_path` | Yes: variables, plan and state, in plain text | At the end of every run of the stack |
| Provider cache | `.cache/terraform-plugins` in the project | No | Never. Delete it whenever you like |
| The report of what was made | Ansible's output | No. Sensitive outputs are left out | When your terminal or job log does |

The working folder is not deleted if Ansible itself is stopped, by Ctrl-C or a kill.
[Troubleshooting](troubleshooting.md) says how to clear one.

To keep state off disk altogether, point `terraform_oneshot_temp_path` at a memory-backed folder such as `/dev/shm`.

## Where secrets go

| Secret | How it reaches Terraform | Where it could be seen |
|---|---|---|
| The API token | Terraform inherits `CLOUDFLARE_API_TOKEN` from the environment Ansible runs in | That environment only. It is never a variable or a task argument |
| A secret Terraform variable | From Ansible Vault, into `terraform.tfvars.json` in the working folder | The working folder, until it is deleted |
| A secret that Cloudflare returns, such as a tunnel token | Into the state, then into `terraform_oneshot_results[stack].sensitive_outputs` for later tasks | Memory, for the rest of the play. It is never printed |

Ansible hands every callback plugin what each task loops over, and Ansible Automation Platform keeps that in its job
events. So the role loops over the stacks' names and never over the stacks themselves, whose variables can be
secret. A test records everything a callback plugin is given, and looks for the secrets in it.

The role doesn't pass the token through a task's `environment`, because Ansible puts those values on a command line
that other users of the machine can read. That was checked on ansible-core 2.22.1 on 28 December 2026.

The module's own result holds the whole state and every output, so both calls to it have `no_log`. What you see comes
from Terraform's own text, which hides the values it knows are sensitive. An error from Cloudflare is printed as it
arrived, and can quote the request that failed.

## What `--check` can and can't tell you

`--check` runs steps 1 to 8. It proves that the variables fit the stack and that Terraform can build a plan. It
creates nothing. For most stacks it doesn't call Cloudflare at all, so it can't tell you that Cloudflare will accept
the change, that the token has the right permissions or that an object already exists.

Some stacks do call Cloudflare while they plan. Seen with version 5.30.0 of the provider on 28 December 2026:

| Stacks | What the plan sends | What that means |
|---|---|---|
| The nine with rulesets: `bots-and-turnstile`, `cache-and-performance`, `logs`, `mtls`, `network-services`, `organization`, `rules`, `waf` and `waf-account` | A dry run of each ruleset, as `POST .../rulesets?dry_run=true` | Cloudflare checks the ruleset without making it. If the dry run fails, Terraform prints a warning and the plan carries on. The token needs the ruleset's permission for the check to work |
| `account` and `zero-trust-casb-and-risk` | Reads, for their data sources | The plan fails without a token that can read |

The dry run was seen against a stand-in, which answered that it had no such route. What Cloudflare itself answers
wasn't tested.

## Speed

One host plans at a time, because Terraform's provider cache isn't safe to fill from two runs at once. On the machine
this was built on, planning 36 stacks one after another through the playbook took 3 minutes 32 seconds, or about
6 seconds a stack.

## Run it from AAP or Navigator

Nothing in the playbook or the role changes. Both plays set a local connection themselves, so no inventory can make
Ansible log in to a zone's domain. A job needs an execution environment image with Terraform in it, and the token in
its environment from a credential. [Run it from AAP](aap.md) has the image, the credential type, the job templates
and the settings that would create things twice.

`make ee` builds the image and runs `site.yml` in it with ansible-runner, which is how AAP starts a job. AAP itself
wasn't used.

## Limits

- Nothing here has been applied to a real Cloudflare account.
- Linux only has been tested.
- AAP itself wasn't used. The playbook was run in the image by ansible-runner, the program AAP starts jobs with.
- The role can't tell which objects Cloudflare will refuse a second time. Only a run can.
