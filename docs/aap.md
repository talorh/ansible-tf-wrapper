# Run it from Ansible Automation Platform

The same project runs from `ansible-playbook` on a command line and as a job in Ansible Automation Platform (AAP). AAP
needs three things the command line doesn't: an execution environment image with Terraform in it, a credential that
puts the token in the job's environment and job templates set so that nothing runs twice.

This is for someone who administers AAP and has read [Getting started](getting-started.md).

**What this page rests on.** On 30 December 2026 the image below was built, and `site.yml` was run in it by
ansible-runner 2.4.3, the program AAP starts every job with, against a stand-in for Cloudflare. `make ee` repeats
that. AAP itself wasn't used, so its own screens, the project sync and the credential type are from Red Hat's
documentation and weren't run here.

## What AAP needs

| Need | Why | How |
|---|---|---|
| An image with Terraform and ansible-core 2.18 or later | The images that come with AAP have no Terraform, and carry ansible-core 2.16 | [Build the image](#build-the-image) |
| The `cloud.terraform` collection | It holds the module that runs Terraform | Nothing to do. AAP installs `collections/requirements.yml` when it syncs the project |
| `CLOUDFLARE_API_TOKEN` in the job's environment | Terraform reads the token from there, and the role stops early without it | [A credential type](#give-the-job-the-token) |
| A way out to the internet from where jobs run | Terraform downloads the Cloudflare provider, then calls Cloudflare | [What a job has to reach](#what-a-job-has-to-reach) |

## Build the image

[`execution-environment.yml`](../execution-environment.yml) defines it: Red Hat's UBI 9, Python 3.12, ansible-core
2.18.20, ansible-runner 2.4.3 and Terraform 1.17.3, which is checked against the SHA-256 that HashiCorp publishes.

```bash
make ee                                                # build it, then run the playbook in it as AAP would
podman tag ansible-tf-wrapper-ee:latest registry.example.com/automation/ansible-tf-wrapper-ee:1
podman push --digestfile image.digest registry.example.com/automation/ansible-tf-wrapper-ee:1
```

`make ee` needs podman and [uv](https://docs.astral.sh/uv/). Without uv, `ansible-builder build --tag
ansible-tf-wrapper-ee:latest` builds the same image and runs no tests. Push it to a registry AAP can pull from, such
as your private automation hub, and add it in AAP as an execution environment. Name it there by the digest that the
push wrote to `image.digest`, as `...ansible-tf-wrapper-ee@sha256:...`, so that a job can't pick up a different build
under the same tag.

The collection and the Cloudflare provider are left out on purpose. The collection comes with the project, so the
image and the project can't disagree about its version. Terraform downloads the provider build that each stack's lock
file names.

### Which ansible-core

Version 5 of `cloud.terraform` needs ansible-core 2.18 or later. Red Hat's
[life cycle page](https://access.redhat.com/support/policy/updates/ansible-automation-platform), read on 29 December
2026, says this about AAP 2.5, 2.6 and 2.7:

| ansible-core | In AAP | Red Hat's images |
|---|---|---|
| 2.16 | The default | `ee-minimal` and `ee-supported` |
| 2.18 | Supported for the life of all three | `ee-minimal` only |

What was run here:

| ansible-core | `cloud.terraform` | Result |
|---|---|---|
| 2.18.20, in the image | 5.0.0 | `make ee` passes |
| 2.22.1, on the command line | 5.0.0 | `make check` passes |
| 2.16.14, on the command line | 5.0.0 | The eleven end-to-end tests passed on 30 December 2026. Ansible warns that the collection doesn't support 2.16. No check here runs this pair, so don't rely on it |

### On Red Hat's own image

The image above takes ansible-core from PyPI. To take it from Red Hat, change the base image to Red Hat's minimal
image that carries ansible-core 2.18, and take out the three entries under `dependencies`, because that image has
Python, ansible-core and ansible-runner already. Red Hat's minimal images install packages with `microdnf`, so also
set `options.package_manager_path` to `/usr/bin/microdnf`. The life cycle page lists the image and doesn't give its
tag, so find it in the [Red Hat Ecosystem Catalog](https://catalog.redhat.com/). This wasn't built here: it needs a
Red Hat login.

## Set up AAP

Make these once, in this order.

| Make | With |
|---|---|
| Execution environment | The image you pushed |
| Credential type and credential | [The token](#give-the-job-the-token) |
| Vault credential | The vault password, if any Terraform variable is encrypted with Ansible Vault |
| Project | This repository, or your fork of it. Turn on the option that updates the revision on launch |
| Inventory | A source that reads `inventory/hosts.yml` from the project |
| Job template to plan | `site.yml`, job type Check, the image and the credentials. Ask for the limit on launch |
| Job template to create | The same, with job type Run |

Keep your account ID, zone IDs and `terraform_oneshot_stacks` in the project's `group_vars` and `host_vars`, as on
the command line. A job reads them from the project, whatever AAP's own copy of the inventory holds. The test job's
inventory held host names and nothing else.

An inventory made by hand in AAP works too. Name each host as its `host_vars` file is named, and keep the three
groups: `cloudflare_accounts` and `cloudflare_zones` inside `cloudflare`. Without the `cloudflare` group a job still
logs in nowhere, because the plays say so themselves. But the account ID and the check for the token come from that
group's variables, so they go missing.

### Give the job the token

Make a custom credential type. The input configuration:

```yaml
fields:
  - id: api_token
    type: string
    label: API token
    secret: true
required:
  - api_token
```

The injector configuration:

```yaml
env:
  CLOUDFLARE_API_TOKEN: "{{ api_token }}"
```

Make a credential of that type, paste the token into it and add it to both job templates. [Tokens](tokens.md) says
how to make a token that lasts only as long as the run.

Don't give the token as an extra variable or a survey answer. The role has no way to take it from a variable, and AAP
shows a job's extra variables to everyone who can see the job.

### What a job has to reach

| Host | For |
|---|---|
| `api.cloudflare.com` | Every change, and the dry runs that some plans send |
| `registry.terraform.io` | Finding the Cloudflare provider |
| `github.com`, and where it redirects downloads | Downloading the provider. The registry pointed there on 30 December 2026 |

A job gets its own copy of the project, so expect every job to download the provider, which is about 200 MB once
unpacked. If jobs go out through a proxy, set `HTTPS_PROXY` in the job's environment. To download from a mirror of
your own, see Terraform's
[provider installation](https://developer.hashicorp.com/terraform/cli/config/config-file#provider-installation)
settings.

## Run a job

1. Add the stack to the host's file in `host_vars`, and commit and push it.
2. Launch the template that plans, with the limit set to that account or zone. Read the plan in the job's output.
3. Launch the template that creates, with the same limit.
4. Take the stack out of `host_vars` again, and commit and push that.

The job's output lists the address and ID of everything that was made. AAP keeps it, and it is the only record.

## Settings that create things twice

No state is kept, so anything that runs a stack a second time creates a second copy of whatever Cloudflare will
accept twice. AAP has several ways to run a job again without anyone meaning to.

| In AAP | What goes wrong | Do this |
|---|---|---|
| Relaunch, on all hosts or on failed hosts | The same stacks run again. A host that failed may already have made part of its stack | Never relaunch a job that created anything. Read what it made, fix the variables, then launch a new job |
| A schedule | Every run creates again | Put no schedule on the template that creates |
| A project that isn't updated on launch | The job runs the revision AAP synced last, where a stack you took out is still listed | Turn on the option that updates the revision on launch |
| `terraform_oneshot_stacks` as an extra variable or survey answer | An extra variable beats `host_vars` and applies to every host, so every account and zone in the limit runs those stacks | Keep the stacks in `host_vars` |
| Concurrent jobs | Two jobs at once both create | Leave it off, which is the default |
| Job slicing | The hosts are split across jobs. Zones no longer wait for accounts, and a failed account no longer stops them | Leave it at 1, which is the default |
| Cancel, or a timeout | A job stopped while Terraform applies never prints its report. The objects exist and nothing lists them | Set no timeout, and don't cancel a job that creates once it has reached **Apply the plan** |

## What AAP stores about a job

AAP keeps every event of a job, which is more than the output shows: each task's result, and what each loop ran over.

- The role keeps secret Terraform variables and outputs out of both. `make ee` checks the job's events and output
  for the token and for a secret variable, at verbosity 3 and with changes shown.
- The token is only in the job's environment. It is in no event and no line of output.
- The state, the plan and the variables file live in the job's container, and go when the container does.
- An error from Cloudflare is printed as it arrived, and can quote the request that failed.

## Hosts and your subscription

Each account and zone is a host in the inventory, so AAP records each one as a host it automated. Red Hat's
[subscription rules](https://docs.redhat.com/en/documentation/red_hat_ansible_automation_platform/2.6/html/configuring_automation_execution/assembly-controller-subscription-management)
count what is managed through an API as well as what is logged in to. Ask Red Hat how zones and accounts count before
you add hundreds of them.

## Try the image on your own machine

[Ansible Navigator](https://docs.ansible.com/projects/navigator/) runs the playbook in the image without AAP.
[`ansible-navigator.yml`](../ansible-navigator.yml) names the image and passes the token through.

```bash
make setup                                                       # the collection, into collections/
export CLOUDFLARE_API_TOKEN='your-token'
ansible-navigator run site.yml --limit your-zone.com --check
```

Checked on 30 December 2026 with Navigator 26.11.1, with `--check` only.

## When a job fails

| Message | What to do |
|---|---|
| `Terraform isn't installed where Ansible runs` | The job template uses an image without Terraform. Choose the image you built |
| `Collection cloud.terraform does not support Ansible version 2.16` | The image carries AAP's default ansible-core. Build it with 2.18. [Which ansible-core](#which-ansible-core) |
| `CLOUDFLARE_API_TOKEN isn't set` | Add the credential to the job template |
| `couldn't resolve module/action 'cloud.terraform.terraform'` | The project sync didn't install the collection. Check that AAP can reach Ansible Galaxy or your automation hub, and sync the project again |
| `Failed to query available provider packages` | The job can't reach `registry.terraform.io`. [What a job has to reach](#what-a-job-has-to-reach) |
| A deprecation warning that starts `Using a mapping for` | Nothing. ansible-core 2.18.20 prints it about one of its own tasks, the one that checks a role's arguments |

[Troubleshooting](troubleshooting.md) has every other message.
