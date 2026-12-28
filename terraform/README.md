# Stacks

Each folder here is a stack: the Terraform for one Cloudflare product. [The list](../docs/stacks.md) says what each one
does and where its example variables are.

## Where they come from

The folders named in `UPSTREAM.json` are copies of `examples/` in
[cloudflare-terraform](https://github.com/talorh/cloudflare-terraform), at the commit that file records. Don't edit
them here. Change them upstream, then copy them in again:

```bash
make sync     # copy from a checkout at ../terraform-examples
make stacks   # check that the copies still match
```

Each stack's README is upstream's, written for people who run Terraform by hand. Where it says to run `terraform` or
to set `TF_VAR_<name>`, use the playbook and Ansible variables instead.
[Run a stack](../docs/getting-started.md#run-a-stack) shows how.

Upstream's tests aren't copied. They test the stacks there, and `make stacks` proves the copies are the same.

## Add one of your own

Make a folder beside these, with a name that isn't in `UPSTREAM.json`, and `make sync` will leave it alone.
[The role's README](../roles/terraform_oneshot/README.md#what-a-stack-must-keep) lists what a stack must keep.
