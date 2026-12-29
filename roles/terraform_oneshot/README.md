# terraform_oneshot

Applies Terraform stacks once from Ansible and keeps no state. For each stack it makes a private working folder,
plans, applies the saved plan, reports the address and ID of everything Terraform created, and deletes the folder with
the state in it.

It knows nothing about Cloudflare. It runs any Terraform root module that keeps the [rules below](#what-a-stack-must-keep).
[How it works](../../docs/how-it-works.md) follows one run step by step.

Every run starts with no state, so it can only create. To update, delete or detect drift, use Terraform with state.

## Requirements

- ansible-core 2.18 or later, and the `cloud.terraform` collection, version 5.
- Terraform on the `PATH` of the machine that runs Ansible. In Ansible Automation Platform that is the job's
  execution environment image. The role checks for it before it makes anything.
- A play with `connection: local`, or hosts with `ansible_connection: local`. Terraform runs where Ansible runs.

## Variables

| Variable | Default | Effect |
|---|---|---|
| `terraform_oneshot_stacks` | `[]` | The stacks to run for this host, in order. Each is a mapping, described below |
| `terraform_oneshot_variables` | `{}` | Values given to every stack that declares a variable of the same name. A stack's own `variables` win |
| `terraform_oneshot_stacks_path` | `terraform` beside the playbook | The folder that holds the stacks |
| `terraform_oneshot_plugin_cache` | `.cache/terraform-plugins` beside the playbook | Where Terraform keeps downloaded providers. The role makes it |
| `terraform_oneshot_required_env` | `[]` | Environment variables that must be set where Ansible runs. The role stops early if one is missing or empty |
| `terraform_oneshot_temp_path` | `""`, the system's temporary folder | Where each working folder is made. A memory-backed folder such as `/dev/shm` keeps state off disk |

Each entry in `terraform_oneshot_stacks`:

| Key | Default | Effect |
|---|---|---|
| `name` | (required) | The stack's folder under `terraform_oneshot_stacks_path`. Lower case letters, digits, `-` and `_` |
| `files` | Every `.tf` file | The stack's own `.tf` files to use. `terraform.tf`, `providers.tf`, `variables.tf` and files in subfolders are always used. A `files` key with nothing in it is refused |
| `variables` | `{}` | Values for the stack's Terraform variables. A name the stack doesn't declare stops the run |

`meta/argument_specs.yml` has the types, and Ansible checks them before the role starts.

## Example

```yaml
- name: Create DNS records
  hosts: example.com
  gather_facts: false
  vars:
    terraform_oneshot_required_env: [CLOUDFLARE_API_TOKEN]
    terraform_oneshot_variables:
      zone_id: "11111111111111111111111111111111"
      domain: example.com
    terraform_oneshot_stacks:
      - name: dns
        files: [records.tf]
        variables:
          records:
            www: { name: www.example.com, type: A, content: 192.0.2.10, proxied: true }
  roles:
    - role: terraform_oneshot
```

## What it gives back

After a run the host has `terraform_oneshot_results`, keyed by stack name:

| Key | Holds |
|---|---|
| `planned` | Counts from the plan: `add`, `change`, `destroy` and `imported`. Only `add` can be above zero |
| `applied` | `true` after an apply, `false` in check mode |
| `resources` | A list of `address`, `type`, `id` and `tainted` for each resource Terraform created |
| `outputs` | The stack's outputs that aren't sensitive |
| `sensitive_outputs` | The ones that are, such as a tunnel token. Use them in later tasks with `no_log: true`, and never print them |

## Check mode

With `--check` the role plans, prints the plan and stops. It writes only to the working folder and the provider
cache. Nothing is created. Whether the provider calls its API during a plan is up to the provider: a data source
reads, and the Cloudflare provider sends each ruleset as a dry run.

## What a stack must keep

| Rule | Why |
|---|---|
| No `backend` or `cloud` block | Terraform would keep state where the role can't delete it. The role refuses the stack |
| No `import`, `moved` or `removed` block | A run with no state can only add. The role refuses a plan that does anything else |
| A committed `.terraform.lock.hcl`, if it uses a provider | `terraform init` runs with `-lockfile=readonly`, so every run uses the provider build that was tested |
| Credentials from the environment | The role has no safe way to pass one. Name each variable in `terraform_oneshot_required_env` |
| Variables in `.tf` files at the top of the folder | The role reads their names from there, to check what it was given |
| Terraform in `.tf` files, with none written as `.tf.json` | The checks for variables and for a backend read `.tf` files only. The role refuses a stack with a `.tf.json` file |
| No links | A link may lead outside the stack. The role refuses a stack that has one |

## What is never copied into a run

State files, plan files, `*.tfvars` files, the `.terraform` folder, the `tests` folder and `README.md`. So a stack
that someone has run by hand can't bring its old state or variables into a one-shot run.

## Tests

`molecule test` in this folder runs the role against `molecule/default/stacks/fixture`, a stack that uses only what is
built into Terraform. It needs no provider, no network and no container, because Terraform runs on the machine that
runs Ansible.

There is no idempotence step. A second run creating everything again is the role's defined behaviour, and
`verify.yml` tests for it. Tested on Linux with ansible-core 2.22.1 and Terraform 1.17.3. macOS isn't tested.

## Licence

MIT.
