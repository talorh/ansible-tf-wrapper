# Getting started

This is for someone who knows Ansible and is running this project for the first time. It takes you from a clone to
one DNS record in Cloudflare, then shows how to add more. [How it works](how-it-works.md) explains what happens
underneath.

Nothing here changes Cloudflare until step 6. Everything a real run creates stays until you delete it yourself, so use
a zone that isn't production.

## 1. Install what it needs

| Needs | Version | Check with |
|---|---|---|
| Terraform | 1.11 or later | `terraform version` |
| ansible-core | 2.18 or later | `ansible --version` |
| Git | Any | `git --version` |

```bash
git clone https://github.com/talorh/ansible-tf-wrapper.git
cd ansible-tf-wrapper
ansible-galaxy collection install -r collections/requirements.yml -p collections   # the module that runs Terraform
```

Run every command from this folder. `ansible.cfg` here tells Ansible where the inventory, the role and the collection
are.

## 2. Set the token

Make a token as [Tokens](tokens.md) describes. For this walk-through it needs **DNS Write** on your zone.

```bash
export CLOUDFLARE_API_TOKEN='your-token'
```

The run stops before it starts Terraform if the variable isn't set.

## 3. Name your account and zone

| File | Change |
|---|---|
| `group_vars/cloudflare.yml` | `cloudflare_account_id`, to your account's ID |
| `inventory/hosts.yml` | `example.com`, to your zone's name |
| `host_vars/example.com.yml` | Rename it after your zone, and set `cloudflare_zone_id` |

Both IDs are 32 characters, and are on the right of the account's and the zone's overview pages in the dashboard.

Check that Ansible sees them:

```bash
ansible-inventory --host your-zone.com   # shows cloudflare_zone_id and terraform_oneshot_stacks
```

## 4. Say what to create

`host_vars/<zone>.yml` lists the stacks for that zone. The file you renamed has one:

```yaml
terraform_oneshot_stacks:
  - name: dns
    files: [records.tf]
    variables:
      records:
        www:
          name: www.example.com
          type: A
          content: 192.0.2.10
          proxied: true
          comment: Public website
```

| Key | What it does |
|---|---|
| `name` | The stack: a folder under `terraform/` |
| `files` | Which of the stack's `.tf` files to use. Without it, the whole stack runs |
| `variables` | Values for the stack's Terraform variables |

Change the record to one of your own. Leave `files` as it is: without that line the `dns` stack also turns on DNSSEC
and sets DNS defaults for the whole account. `records.tf` itself adds one more record, a CAA record that lets
Let's Encrypt issue certificates for the domain.

`account_id`, `zone_id` and `domain` aren't listed, because `group_vars` gives them to every stack that has a variable
of that name.

## 5. Look at the plan

```bash
ansible-playbook site.yml --limit your-zone.com --check
```

This prints Terraform's plan and creates nothing. For this stack it sends nothing to Cloudflare at all. Read it. It
should say `Plan: 2 to add, 0 to change, 0 to destroy.`

A plan is what Terraform would send. It can't tell you whether Cloudflare will accept it, or whether the record is
already there, because a run with no state doesn't read Cloudflare first.

## 6. Create it

```bash
ansible-playbook site.yml --limit your-zone.com
```

The run ends with a report like this:

```text
TASK [terraform_oneshot : Report what Terraform created]
ok: [your-zone.com] =>
    msg:
        created:
        - cloudflare_dns_record.certificate_authority id=<32 characters>
        - cloudflare_dns_record.this["www"] id=<32 characters>
        note: No state is kept. Keep this list if you may need to find or remove these by hand.
        outputs: {}
        stack: dns
```

**Keep that list.** It is the only record of what was made. In AAP, the job's output keeps it for you, and
[Run it from AAP](aap.md) covers the rest of a job.

Don't run the same thing again. No state was kept, so a second run tries to create both records a second time, and
Cloudflare refuses them. [What a second run does](how-it-works.md#what-a-second-run-does) explains.

## Run a stack

To use any other stack:

1. Find it in [Stacks](stacks.md), and read its README for what it makes, the plan it needs and the token permissions.
2. Copy its entry from `examples/<stack>.yml` into `terraform_oneshot_stacks`, in the `host_vars` file of the zone or
   account that the page names.
3. Put in your own values. Add `files` if you want only part of the stack.
4. Run with `--check`, read the plan, then run without it.

Stacks run in the order you list them, and accounts run before zones.

### Choose part of a stack

A stack builds everything in its folder, and some of it costs money or needs an add-on. `files` cuts it down:

```yaml
  - name: waf
    files: [custom-rules.tf, lists.tf]
```

`terraform.tf`, `providers.tf` and `variables.tf` are always used, and so are files in the stack's subfolders. If one
file you list reads from one you left out, the plan stops and names what is missing. List `outputs.tf` only when every
resource it reads is in a file you listed.

### Keep a secret variable in Ansible Vault

Some stacks have a secret variable, such as the pre-shared key in `network-services`. Its example reads it from a
variable that starts with `vault_`:

```yaml
    variables:
      ipsec_psk: "{{ vault_ipsec_psk }}"
```

Encrypt the value and put the result in the same `host_vars` file:

```bash
ansible-vault encrypt_string --stdin-name vault_ipsec_psk   # type the value, then Ctrl-D twice
```

Then add `--ask-vault-pass` when you run the playbook. The value reaches Terraform in a file that only you can read, and
that file is deleted with the rest of the working folder.

### Add a stack of your own

Put a folder in `terraform/` with at least `terraform.tf`, `providers.tf` and `variables.tf`. Commit its
`.terraform.lock.hcl` too. The role won't run a stack that has a `backend` or `cloud` block, because Terraform would then
keep state where the role can't delete it. [The role's README](../roles/terraform_oneshot/README.md) lists the rules a
stack must keep.

## Limits

- The walk-through's commands were run against a stand-in for Cloudflare's API, not a real account.
- One host plans at a time, so a run over many zones is slower than plain Ansible.
  [Decisions](decisions.md#6-one-host-plans-at-a-time) says why.
