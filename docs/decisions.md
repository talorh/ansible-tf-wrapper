# Decisions

Why this project is built the way it is. Each one was made on 28 December 2026 by the project's owner. If one changes,
add a new entry that replaces it, and leave the old one as the record.

Every choice follows from one constraint: **Ansible is the front door, Terraform does the work and nobody looks after
state.** Where a choice was between a safer run and a faster or shorter one, the safer run won.

## 1. Keep no state

Each run starts in an empty folder, and deletes the folder when it ends. The teams this is for run everything from
Ansible, and don't want a state bucket, a lock or a backup to look after.

| Chosen | Turned down | Why |
|---|---|---|
| No state, said plainly | State in a backend | That is [cloudflare-terraform](https://github.com/talorh/cloudflare-terraform), which already exists and does it properly |
| | Look up what exists and import it before each plan | It needs a lookup for every resource type, and only works for types that can be imported. The [Ansible collection](https://github.com/talorh/ansible-collection-cloudflare) already compares and changes only what differs |
| | An option to hand the state file to the user | A state file on someone's laptop is the problem this project exists to avoid |

**What it costs:** no update, no delete and no drift detection. A second run creates everything again.
**What would change it:** nothing. A version that keeps state is a different project.

## 2. Run Terraform through `cloud.terraform.terraform`

It is Red Hat's certified module for running the Terraform CLI, and Ansible people already know it.

| Chosen | Turned down | Why |
|---|---|---|
| `cloud.terraform.terraform` 5.0.0 | A module of our own inside the role | More Python to own, and one more thing that only this project uses |
| | `ansible.builtin.command` for every Terraform command | About ten tasks for each stack, with the JSON handling written in YAML |

**What it costs:** In a test on 28 December 2026, the module returned a sensitive output in plain text and the whole
state under `diff`. So both calls have `no_log`, and a `rescue` shows Terraform's error instead. It runs about a dozen
Terraform commands for each stack, and it is one collection to install.
**What would change it:** the module hiding sensitive values in its result, which would let the `no_log` go.

## 3. Copy the stacks in

The 38 stacks in `terraform/` are copies of `examples/` in cloudflare-terraform, at the commit in
`terraform/UPSTREAM.json`. A clone of this repository is all a user needs.

| Chosen | Turned down | Why |
|---|---|---|
| Copies in this repository | Fetch a pinned commit at run time | A run would need GitHub, and a job in AAP may not reach it |
| | A path to the user's own checkout | Two steps for a new user, and nothing fixes the version |

**What it costs:** two copies that can drift apart. `tools/sync_stacks.py --check` compares them byte for byte, and
`make check` and CI run it.
**What would change it:** cloudflare-terraform publishing its examples as versioned modules.

## 4. Report what was made, then delete the state, even after a failure

When an apply fails half-way, the state is the only record of what exists. The role reads the address and ID of each
resource into the failure message, then deletes the folder as usual.

| Chosen | Turned down | Why |
|---|---|---|
| Report, then delete | Keep the folder after a failure | State holds secrets in plain text, and a folder kept "for now" stays |

**What it costs:** you can't run `terraform destroy` to clean up a failed run. You delete by hand, from the list.

## 5. Take the token from the environment only

Terraform's provider reads `CLOUDFLARE_API_TOKEN` from the environment that Ansible runs in. There is no variable for
it.

Ansible puts a task's `environment` on the command line of the module it starts, where other users of the machine can
read it. Checked on ansible-core 2.22.1: the value was in the `EXEC` line at `-vvv`, with `no_log` set.

**What it costs:** the token can't live in Ansible Vault. It comes from a shell, a password manager's command or an
AAP credential.

## 6. One host plans at a time

The task that runs `terraform init` and `plan` has `throttle: 1`. Terraform's documentation says of its provider
cache: "The plugin cache directory is not guaranteed to be concurrency safe." Without the cache, every run would
download the provider again, which is over 100 MB.

**What it costs:** a run over many zones takes about 6 seconds a stack, one after another.
**What would change it:** a cache that Terraform says is safe, or filling it once before the hosts start.

## 7. Refuse a plan that does more than add, and a stack that keeps state

A run with no state can only add. If a plan would import, change or destroy, then state reached the working folder or
the stack has an `import`, `moved` or `removed` block. The role stops before the apply. It also stops at a stack
with a `backend` or `cloud` block.

The role chooses which files to copy, and never copies a state file, a plan, a variables file or a `.terraform`
folder. A stack that someone has run by hand would otherwise bring its old state along.

**What it costs:** a stack of your own can't use those blocks.

## 8. Apply the saved plan

The plan step saves a plan file, and the apply step applies that file. What runs is what was planned.

**What it costs:** the plan file holds secrets in plain text. It lives only in the working folder, for seconds.

## 9. Terraform only

Everything is tested with HashiCorp Terraform 1.17. OpenTofu may work, and isn't tested.

## 10. The MIT licence

The stacks come from cloudflare-terraform, which is MIT, so the copies keep the licence they came with.

## 11. One image for AAP, with Ansible and Terraform and nothing else

Made on 30 December 2026. A job in AAP runs in a container, and the images that come with AAP have no Terraform. So
the project defines an image of its own in `execution-environment.yml`, and `make ee` runs the playbook in it.

| Chosen | Turned down | Why |
|---|---|---|
| The collection comes with the project | A copy in the image | AAP installs `collections/requirements.yml` whenever it syncs the project. A copy in the image would be a second version to keep in step |
| Each job downloads the provider | A mirror of the provider in the image | Terraform would then use the mirror and nothing else, so a stack whose lock file moved to a newer provider would fail until someone rebuilt the image |
| ansible-core 2.18 | 2.16, AAP's default | Version 5 of `cloud.terraform` needs 2.18. Red Hat supports 2.18 for the life of AAP 2.5, 2.6 and 2.7 |
| Red Hat's UBI 9 as the base, with ansible-core from PyPI | Red Hat's minimal execution environment image | That image needs a Red Hat login to pull, so nobody without one could build or test this project's image |

**What it costs:** every job downloads the provider, so a job needs a way out to `registry.terraform.io` and GitHub.
The image's Ansible is the community's build, not Red Hat's.
**What would change it:** jobs that can't reach the registry. Then the provider goes into the image as a mirror, and
the image is rebuilt with every copy of the stacks.
