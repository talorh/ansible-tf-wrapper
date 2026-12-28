# Contributing

Issues and pull requests are welcome. This page is for anyone changing the project: how it is put together and how to
check a change. To use the project, start with the [README](README.md).

## Set up

You need Terraform 1.11 or later, Git, `make` and [uv](https://docs.astral.sh/uv/). uv installs Python 3.13 and the
pinned tools into `.venv`.

```bash
make setup    # the tools, and the cloud.terraform collection into collections/
make help     # every target
```

## Where things are

| Path | What it is | Written by |
|---|---|---|
| `site.yml`, `inventory/`, `group_vars/`, `host_vars/` | The project a user runs | Hand |
| `roles/terraform_oneshot/tasks` | The role. `main.yml` only imports | Hand |
| `roles/terraform_oneshot/filter_plugins` | Which files of a stack are copied, and how Terraform's output is read | Hand |
| `roles/terraform_oneshot/molecule` | The role's tests, and a stack that needs no provider | Hand |
| `terraform/<stack>` | The stacks | `tools/sync_stacks.py`, from cloudflare-terraform |
| `examples/*.yml`, `docs/stacks.md` | Example variables and the list of stacks | `tools/sync_stacks.py` |
| `tools/check.py` | The checks no other tool does | Hand |
| `tools/ask_before_real_run.py`, `.claude/settings.json` | Makes Claude Code ask a person before it runs a playbook without `--check`. It asks whenever it is unsure, or can't start | Hand |
| `tests/` | Unit tests, a stand-in for Cloudflare's API and `site.yml` run end to end | Hand |
| `docs/standards/` | Copies of the standards this project keeps. [STANDARDS.md](STANDARDS.md) lists them | Copied in. Don't edit |

## Check a change

| Command | What it checks | Takes about |
|---|---|---|
| `make lint` | yamllint, ansible-lint with the production profile, ruff, mypy and `tools/check.py`: the layout, the links, no secret or real ID in a file and every stack valid | 1 minute |
| `make stacks` | The stacks, examples and `docs/stacks.md` are what a copy from upstream would write. Needs a checkout of cloudflare-terraform at `../terraform-examples`, or `UPSTREAM=<path>` | 5 seconds |
| `make units` | The filters, the copy tool and the hook for Claude Code | 1 second |
| `make role` | The role, with Molecule | 1 minute |
| `make site` | `site.yml` against the stand-in, and a plan of every example | 5 minutes |
| `make check` | All of them | 7 minutes |

No Cloudflare account is needed. CI runs `make check`.

The first run downloads the Cloudflare provider into `.cache/terraform-plugins`, so it needs to reach
`registry.terraform.io`. If Ansible Galaxy can't be reached, `make setup` installs the collection from its commit on
GitHub instead.

## Rules for this work

- Write the failing test first. A change to the role comes with a case in `molecule/default/verify.yml` or
  `tests/test_site.py`.
- Break a new check once and watch it fail before you trust it.
- Never weaken the three guards: the files that are never copied, the refusal of a plan that does more than add, and
  the refusal of a stack that keeps state.
- Keep every task that calls `cloud.terraform.terraform` at `no_log: true`. Its result holds the state.
- Never loop over `terraform_oneshot_stacks` itself. What a task loops over reaches every callback plugin.
- Don't pass a secret through a task's `environment`. Ansible puts it on a command line.
- Use made-up values: `example.com`, and IDs of one repeated character. `tools/check.py private` enforces it.
- Say in the README's [What has been tested](README.md#what-has-been-tested) what you ran, and what you couldn't.

## Move to a newer copy of the stacks

1. Update your checkout of cloudflare-terraform, and read what changed in `examples/`.
2. Run `make sync`. It replaces the stacks named in `terraform/UPSTREAM.json`, and writes the examples and the list.
3. Run `make check`. A stack with a new required variable shows up in `make site`.
4. Update the versions and the date in the README's test table.

## Change the standards

[STANDARDS.md](STANDARDS.md) lists the standards, and [AGENTS.md](AGENTS.md) has this project's own rules and its
recorded exceptions. Don't edit the copies in `docs/standards/`.
