# Security

## Report a problem

Please don't open a public issue. On GitHub, open the **Security** tab of this repository and choose **Report a
vulnerability**. Say what could go wrong, and how to make it happen. Leave out real tokens, account IDs and domains.

One person looks after this project in their own time. You should hear back within a week.

If a Cloudflare API token has leaked, delete it in the [dashboard](https://dash.cloudflare.com/profile/api-tokens)
first, and report it afterwards.

| A problem in | Goes to |
|---|---|
| Cloudflare itself | [Cloudflare's bug bounty program](https://www.cloudflare.com/disclosure/) |
| The Cloudflare provider | [Its repository](https://github.com/cloudflare/terraform-provider-cloudflare/security) |
| The `cloud.terraform` collection | [Its repository](https://github.com/ansible-collections/cloud.terraform/security) |
| A stack in `terraform/` | [cloudflare-terraform](https://github.com/talorh/cloudflare-terraform/security), where the stacks come from |

## What's supported

Only the newest version of this repository gets fixes.

## What this project protects, and what it can't

| It does | It can't |
|---|---|
| Keep the API token out of files, variables, task arguments and output | Protect the token from someone who can read the environment of your shell or job |
| Keep Terraform's variables, plan and state in a folder that only you can open, and delete it after every run | Delete that folder when Ansible itself is killed. [Troubleshooting](docs/troubleshooting.md#clear-a-working-folder-that-was-left-behind) says how to clear it |
| Leave sensitive outputs out of what it prints | Stop a later task of yours printing `sensitive_outputs` |
| Refuse a plan that would change or destroy anything | Tell whether Cloudflare already has what a run is about to create |
| Print Terraform's own errors, which hide values Terraform knows are sensitive | Hide what Cloudflare's API quotes back in an error |

[How it works](docs/how-it-works.md#where-secrets-go) has the detail.
