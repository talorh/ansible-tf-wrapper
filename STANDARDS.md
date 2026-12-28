# Standards

The standards this project follows. Read `core.md` first, then only the files that match the work in hand.

| Standard | Load when |
|---|---|
| [core](docs/standards/core.md) | Always. Read this file first, then the ones for the work in hand. |
| [ansible](docs/standards/ansible.md) | A task touches Ansible roles, playbooks, inventories, collections or Molecule tests. |
| [build-release](docs/standards/build-release.md) | A task touches CI workflows, packages, artefacts, deployments or release steps. |
| [cloudflare](docs/standards/cloudflare.md) | The project uses Workers, D1, R2, KV, Queues, Durable Objects, Workflows, Access, WAF or DNS on Cloudflare. |
| [coding](docs/standards/coding.md) | Writing or reviewing application code. Add the language file as well. |
| [docs](docs/standards/docs.md) | Changing behaviour, setting up a project, or writing a README, runbook, decision record or agent file. |
| [git-review](docs/standards/git-review.md) | Committing, opening a pull request or reviewing a change. |
| [linux](docs/standards/linux.md) | A task changes or diagnoses a Linux host, a systemd unit, a host firewall, SSH, SELinux, AppArmor or a web server behind Cloudflare. |
| [networking](docs/standards/networking.md) | A task touches IP addressing, firewalls between networks, BGP, GRE, IPsec or WireGuard tunnels, Magic Transit, Cloudflare WAN, DNS zones, load balancing, remote access or network devices. |
| [planning](docs/standards/planning.md) | A task needs more than one step, touches data or infrastructure, or has an unclear outcome. |
| [python](docs/standards/python.md) | Writing or reviewing `.py` files or a `pyproject.toml`. Read coding.md as well. |
| [security](docs/standards/security.md) | Writing or reviewing code that takes input, authenticates people, calls other services, adds dependencies or handles secrets. |
| [terraform](docs/standards/terraform.md) | A task touches `.tf` files, Terraform state, plans or providers. |
| [testing](docs/standards/testing.md) | Adding or changing behaviour, fixing a bug or reviewing tests. |

- **Must**: follow it, or record the exception and who accepted it. **Should**: follow it, or say why not.
- Cite rule ids, such as `CORE-001`, in plans and reviews. Run each rule's check where you can.
- This project's own rules go in [AGENTS.md](AGENTS.md), and they win. Don't edit the copies in `docs/standards`.
- An id that isn't in these files belongs to a standard this project doesn't use.
