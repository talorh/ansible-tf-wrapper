# Tokens

This is for whoever makes the Cloudflare API token that a run uses. It covers what the token needs, where to keep it
and when to delete it. Cloudflare's own guide is
[Create an API token](https://developers.cloudflare.com/fundamentals/api/get-started/create-token/).

## Make one

1. In the Cloudflare dashboard, open **My Profile**, then **API Tokens**. Choose **Create Token**, then
   **Create Custom Token**.
2. Add the permissions that your stacks need. Each stack's README has a table of them:
   [Stacks](stacks.md) links to every one. The table uses the API's names, so where it says **Write**, choose **Edit**
   in the dashboard.
3. Under **Account Resources** and **Zone Resources**, choose only the account and the zones this run is for.
4. Set an end date. A one-shot run needs its token for minutes, so a day is plenty.
5. Create the token and copy it. Cloudflare shows it once.

Delete the token when the run is done. Nothing here needs it again, because nothing here runs twice.

## Give it to a run

Terraform reads the token from `CLOUDFLARE_API_TOKEN`, in the environment that Ansible runs in.

| Where you run | How |
|---|---|
| A shell | `export CLOUDFLARE_API_TOKEN='your-token'`, or have your password manager's command print it: `export CLOUDFLARE_API_TOKEN="$(<your command>)"` |
| Ansible Automation Platform | A custom credential type that injects the environment variable. [Run it from AAP](aap.md#give-the-job-the-token) has both halves of it |
| Ansible Navigator | Export it as for a shell. `ansible-navigator.yml` passes it into the image |

The run stops before it starts Terraform if the variable is missing or empty.

## Where not to keep it

| Not here | Why |
|---|---|
| A vars file, even encrypted with Ansible Vault | The role has no way to hand a variable to Terraform's provider without putting it on a command line. [How it works](how-it-works.md#where-secrets-go) explains |
| `-e` on the command line | Your shell history and the process list both keep it |
| A file in this repository | `make lint` looks for Cloudflare tokens and private keys, and fails if it finds one |

If a token reaches Git or a log, delete it in the dashboard first. Then clean up.

## What `--check` needs

`CLOUDFLARE_API_TOKEN` must be set, because the provider won't start without it. Most stacks then plan without
calling Cloudflare. Eleven do call it, to read or to check a ruleset without making it.
[How it works](how-it-works.md#what---check-can-and-cant-tell-you) lists them. Use the same token as the run, so the
plan tests what the run will use.
