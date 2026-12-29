# Troubleshooting

This is for someone whose run has just failed. Find the message, then do what the row says. Everything in the first
table stops a run before it changes anything.

When a stack fails, the last failed task is **Stop, and say what failed and what was already made**. Its message
holds Terraform's own error, and a list of anything that was created first.

## Before Terraform runs

| Message | What to do |
|---|---|
| `CLOUDFLARE_API_TOKEN isn't set` | Export the token in the shell that runs Ansible. [Tokens](tokens.md) |
| `couldn't resolve module/action 'cloud.terraform.terraform'` | Install the collection: `ansible-galaxy collection install -r collections/requirements.yml -p collections`. Run from the project's root, where `ansible.cfg` is |
| `ansible-galaxy` says `Service Unavailable`, or can't reach `galaxy.ansible.com` | Galaxy is down. Install the same release from its tag on GitHub: `ansible-galaxy collection install "git+https://github.com/ansible-collections/cloud.terraform.git,5.0.0" -p collections`. This happened on 28 December 2026, and `make setup` falls back to it by itself |
| `Terraform isn't installed where Ansible runs` | Install Terraform 1.11 or later and put it on the `PATH`. In AAP, give the job template an image that has Terraform. [Run it from AAP](aap.md#build-the-image) |
| `Stack <name> needs a folder at ...` | The name isn't a folder under `terraform/`, or a file in `files` isn't in that folder. [Stacks](stacks.md) lists the names |
| `names a stack more than once` | Put everything for one stack in one entry of `terraform_oneshot_stacks` |
| `Stack <name> has no variable named ...` | A key under `variables` is misspelt, or belongs to a file you left out of `files`. The message lists the variables the stack declares |
| `has nothing under files` | A `files:` or `variables:` key is there with no value. Give it one, or take the key out. An empty `files` isn't read as the whole stack |
| `has files this role won't run` | A stack of your own has a link, or Terraform written as `.tf.json`. Put the file itself in place of the link, and write the Terraform as `.tf` |
| `has a backend or cloud block` | The stack is set up to keep state. Take the block out, or run that stack with Terraform itself |

## While Terraform plans

| Message | What to do |
|---|---|
| `Failed to query available provider packages` or `Failed to install provider` | Terraform can't reach `registry.terraform.io`. Check the network or proxy, or [set a mirror](https://developer.hashicorp.com/terraform/cli/config/config-file#provider-installation) |
| `Provider dependency changes detected`, or the lock file can't be changed | A stack of your own has no `.terraform.lock.hcl`, or it lacks your platform. Run `terraform providers lock` in the stack's folder and commit the file |
| `Reference to undeclared resource` | A file you listed in `files` reads from one you left out. Add that file, or leave out the one that reads from it. `outputs.tf` is the usual cause |
| `No value for required variable` | Add the variable under `variables`. `examples/<stack>.yml` shows every one |
| `Invalid value for variable` | The value broke one of the stack's own rules, and the message says which. IDs are 32 lower case hexadecimal characters |
| `The plan for <name> would import ... change ... destroy` | A stack of your own has an `import`, `moved` or `removed` block. A one-shot run only creates, so take it out |

## While Terraform applies

These fail after the run has started to change Cloudflare. Read the list of what was created before you do anything.

| Message | What to do |
|---|---|
| `An identical record already exists`, or another "already exists" | The object is in Cloudflare already, from the dashboard or from an earlier run. Take it out of the variables. [What a second run does](how-it-works.md#what-a-second-run-does) |
| `Authentication error` or status 403 | The token lacks a permission, or doesn't cover this zone or account. The stack's README lists what it needs |
| Status 429 | Cloudflare's limit is 1,200 API requests in five minutes for each user. Wait five minutes. What was created is listed |
| An error naming a plan or an add-on | The product isn't on your plan. Use `files` to leave that part of the stack out |

## After a run

| Problem | What to do |
|---|---|
| The run failed half-way | Delete what the message lists and run again, or take those objects out of the variables and run for the rest |
| You ran a stack twice | Compare the two reports. Delete the second copy of anything Cloudflare accepted twice |
| You need to remove what a run made | Use the IDs from the run's report, in the dashboard or with Cloudflare's API. This project can't delete |
| You lost the report | Look for the objects in the dashboard, by the names in your variables |
| Ansible was stopped with Ctrl-C or a kill | The working folder may still exist, with state and variables in plain text. See below |
| A run over many zones is slow | One host plans at a time. [Decisions](decisions.md#6-one-host-plans-at-a-time) says why |

### Clear a working folder that was left behind

The role deletes its working folder at the end of every run, but not when Ansible itself is stopped. Check that no
run is going, then delete what is left:

```bash
ls -d "${TMPDIR:-/tmp}"/terraform_oneshot.*      # what is there
rm -rf "${TMPDIR:-/tmp}"/terraform_oneshot.*     # delete it
```

If you set `terraform_oneshot_temp_path`, look there instead.

A job in AAP has its own messages. [When a job fails](aap.md#when-a-job-fails) lists them.

## Still stuck

Run again with `-v` to see each task's result. The two tasks that call Terraform stay hidden at every verbosity,
because their results hold the state.

Then open an [issue](https://github.com/talorh/ansible-tf-wrapper/issues) with the failure message. Take out real
domains, account IDs and anything that looks like a token first.
