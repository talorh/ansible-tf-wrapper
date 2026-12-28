# Example variables

One file for each stack, with the variables that stack takes. Copy the entry under `terraform_oneshot_stacks` into the
`host_vars` file of a zone or an account, then put in your own values. The comment at the top of each file says which
kind of host it belongs to.

[Stacks](../docs/stacks.md) lists them with what each one does, and
[Run a stack](../docs/getting-started.md#run-a-stack) shows the steps.

| In an example | Means |
|---|---|
| `"{{ vault_<name> }}"` | A secret. [Keep it in Ansible Vault](../docs/getting-started.md#keep-a-secret-variable-in-ansible-vault) |
| An ID of one repeated character, such as `2222...` | A made-up ID. Put your own in |
| `example.com`, and addresses in `192.0.2.0/24`, `198.51.100.0/24` and `203.0.113.0/24` | Made-up names and addresses |
| No `account_id`, `zone_id` or `domain` | `group_vars` gives those to every stack that uses them |

These files are generated from each stack's `terraform.tfvars.example` by `tools/sync_stacks.py`, so don't edit them
here. An example runs the whole stack. Add `files` to
[choose part of it](../docs/getting-started.md#choose-part-of-a-stack), because some parts cost money or need an
add-on.

36 of the 38 are planned through the playbook by `make site`. `account` and `zero-trust-casb-and-risk` aren't, because
they look things up in a real account. None has been applied to one.
