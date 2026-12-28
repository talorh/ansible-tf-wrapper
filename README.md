# Terraform for Cloudflare, run once from Ansible

Create Cloudflare objects from an Ansible playbook, with Terraform doing the work underneath. You list what you want in
Ansible variables. Each run plans it, creates it, tells you the ID of everything it made and keeps no Terraform state.

It is for teams who run everything through Ansible or Ansible Automation Platform (AAP), and want Cloudflare's Terraform
provider without looking after state.

> **Not a Cloudflare product, and not supported by Cloudflare.** This is a community project. Try it on an account or
> zone that isn't production first. Cloudflare Support can't help with it. Use the
> [issue tracker](https://github.com/talorh/ansible-tf-wrapper/issues).

## Is this the right project?

A run here only creates. It can't update, delete or notice a change made by hand, because Terraform needs state for
all three and this project keeps none.

| You want | Use |
|---|---|
| Terraform's provider, run from Ansible, to create things once | This project |
| State, updates, deletes, drift detection and approvals | Terraform itself, with [cloudflare-terraform](https://github.com/talorh/cloudflare-terraform). The stacks here are copied from it |
| Plain Ansible, with no Terraform, that can run again and change only what differs | The [Ansible collection for Cloudflare](https://github.com/talorh/ansible-collection-cloudflare) |

## What a run does

```mermaid
flowchart LR
    vars["Your variables<br/>host_vars"] --> copy["Copy the stack<br/>to a private folder"]
    copy --> plan["terraform plan"]
    plan --> apply["terraform apply<br/>the saved plan"]
    apply --> report["Report each<br/>address and ID"]
    report --> delete["Delete the folder<br/>and its state"]
```

*One stack on one host. `--check` stops after the plan and prints it.*

- **Accounts and zones are inventory hosts.** `host_vars/example.com.yml` lists the stacks for `example.com`. Nothing
  is logged in to: Terraform calls Cloudflare's API from the machine that runs Ansible.
- **A stack is a folder of Terraform for one Cloudflare product**, such as `dns` or `waf`. There are 38, copied from
  [cloudflare-terraform](https://github.com/talorh/cloudflare-terraform). You can add your own.
- **`--check` shows Terraform's plan** and creates nothing.
- **The state is deleted after every run**, whether it worked or not. A run that fails half-way first lists what it had
  already created.

## What it doesn't do

| It doesn't | What happens | If you need it |
|---|---|---|
| Update | Changing a value and running again tries to create a second object | Terraform with state |
| Delete | Nothing is ever removed. Delete in the dashboard, or with the API | Terraform with state |
| Run twice safely | A second run creates everything again. Cloudflare refuses some repeats and accepts others | The Ansible collection |
| Notice drift | It never reads what is in Cloudflare | Terraform with state |
| Roll back | A run that fails half-way leaves what it made, and tells you what that was | Terraform with state |
| Take over what exists | It can't import. Anything already in Cloudflare is left alone, or collides | cloudflare-terraform's discovery tool |

[How it works](docs/how-it-works.md#what-a-second-run-does) has the detail.

## Requirements

- Linux or macOS, with [Terraform](https://developer.hashicorp.com/terraform/install) 1.11 or later on the `PATH`.
- ansible-core 2.18 or later, which version 5 of the `cloud.terraform` collection needs.
- A Cloudflare API token. [Tokens](docs/tokens.md) shows how to make one and where to keep it.

## Quick start

1. Clone the repository and install the collection that runs Terraform.

   ```bash
   git clone https://github.com/talorh/ansible-tf-wrapper.git
   cd ansible-tf-wrapper
   ansible-galaxy collection install -r collections/requirements.yml -p collections
   ```

2. Give Terraform the token. It reads it from the environment.

   ```bash
   export CLOUDFLARE_API_TOKEN='your-token'
   ```

3. Put your account ID in `group_vars/cloudflare.yml`. In `inventory/hosts.yml`, put your zone in place of
   `example.com`. Rename `host_vars/example.com.yml` to match, and put the zone's ID and your own DNS record in it.

4. Look at the plan, then create it.

   ```bash
   ansible-playbook site.yml --limit your-zone.com --check
   ansible-playbook site.yml --limit your-zone.com
   ```

5. Keep the list of IDs that the run prints. It is the only record of what was made.

[Getting started](docs/getting-started.md) walks through each step, and shows how to add more stacks.

## Where to go next

| To | Read |
|---|---|
| Follow the first run step by step | [Getting started](docs/getting-started.md) |
| Find a stack for a product, and its variables | [Stacks](docs/stacks.md) and [examples](examples/README.md) |
| Make a token and keep it safe | [Tokens](docs/tokens.md) |
| See how a run works, and what a second run does | [How it works](docs/how-it-works.md) |
| Fix a failed run | [Troubleshooting](docs/troubleshooting.md) |
| Use the role in your own playbook | [The role's README](roles/terraform_oneshot/README.md) |
| Know why it's built this way | [Decisions](docs/decisions.md) |
| Change this project | [Contributing](CONTRIBUTING.md) |
| Use an AI coding agent here | [AGENTS.md](AGENTS.md) |

## Security

- The API token comes from the environment and is never written to a file, a variable or a command line.
- Terraform's variables go into a file that only you can read, in a folder that only you can open. That folder also
  holds the plan and the state for the length of a run, then it is deleted.
- Secrets never appear in Ansible's output, and never reach a callback plugin such as the one behind a job log. The
  tests check both, at the highest verbosity.
- Give each token only the permissions its stacks need. Each stack's README lists them.
- Report a vulnerability privately. [SECURITY.md](SECURITY.md) says how.

## What has been tested

Tested on 28 December 2026 on Linux, with Terraform 1.17.3, ansible-core 2.22.1, `cloud.terraform` 5.0.0 and version
5.30.0 of the Cloudflare provider.

| Part | Checked | Not checked |
|---|---|---|
| The role | A Molecule scenario with a stack that needs no provider: a run, a second run, a failure half-way, a misspelt variable, a stack with old state in its folder, a stack that would keep state, a stack with a link or a `.tf.json` file and an empty `files` key | macOS |
| `site.yml` | End to end with the real Cloudflare provider against a stand-in for Cloudflare's API: `--check`, a run, a second run, a failure half-way, a failed account stopping the run before any zone, a missing token and that no secret is printed or handed to a callback plugin | **A real Cloudflare account. Nothing here has been applied to one** |
| The 38 stacks | Each is valid against the provider, and identical to its upstream copy. 36 make a plan through the playbook from their example variables | `account` and `zero-trust-casb-and-risk` aren't planned, because they look things up in a real account. [Upstream's own list](https://github.com/talorh/cloudflare-terraform/blob/main/docs/coverage.md) says which resource types have been applied for real |
| Ansible Automation Platform and Ansible Navigator | Nothing | Both. [How it works](docs/how-it-works.md#run-it-from-aap-or-navigator) says what they would need |

The stand-in models DNS records only. What Cloudflare does with a repeat of any other object is from its documentation
and the provider's, not from a test here.

## Licence

[MIT](LICENSE). This project is unofficial, and is provided as is. "Cloudflare" is a trademark of Cloudflare, Inc.,
"Terraform" is a trademark of HashiCorp, Inc. and "Ansible" is a trademark of Red Hat, Inc. None of them endorses this
project.
