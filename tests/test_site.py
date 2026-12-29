"""site.yml from end to end: Ansible, the real Cloudflare provider under Terraform, and a stand-in for Cloudflare."""

from __future__ import annotations

import re
import shutil
from pathlib import Path

import yaml
from conftest import ROOT, TOKEN, Project

WWW: dict[str, object] = {"name": "www.example.com", "type": "A", "content": "192.0.2.10", "proxied": True}
REFUSED: dict[str, object] = {"name": "refused.example.com", "type": "A", "content": "192.0.2.11"}
RECAP = re.compile(r"example\.com : ok=(\d+) changed=(\d+) unreachable=0 failed=(\d+)")


def records(**named: dict[str, object]) -> list[dict[str, object]]:
    """The dns stack, cut down to its records."""
    return [{"name": "dns", "files": ["records.tf"], "variables": {"records": named}}]


def recap(output: str) -> tuple[int, int]:
    """How many tasks changed something and how many failed, from Ansible's last line for the zone."""
    found = RECAP.search(output)
    assert found, output
    return int(found[2]), int(found[3])


def test_check_mode_shows_the_plan_and_sends_nothing_to_cloudflare(project: Project) -> None:
    project.stacks(records(www=WWW))

    done = project.play("--check")

    assert done.returncode == 0, done.stdout
    assert 'cloudflare_dns_record.this["www"] will be created' in done.stdout
    assert "Plan: 2 to add, 0 to change, 0 to destroy." in done.stdout
    assert recap(done.stdout) == (1, 0), "the one change reported is the plan"
    assert project.account.requests == [], "a plan from no state has nothing to read"
    assert project.left_behind() == []


def test_a_run_creates_the_records_and_reports_their_ids(project: Project) -> None:
    project.stacks(records(www=WWW))

    done = project.play()

    assert done.returncode == 0, done.stdout
    assert project.account.created() == ["example.com", "www.example.com"], "the CAA record and www"
    for record_id, record in project.account.records.items():
        assert f"id={record_id}" in done.stdout, record["name"]
    assert 'cloudflare_dns_record.this["www"] id=' in done.stdout
    assert recap(done.stdout) == (1, 0), "only the apply counts as a change"
    assert project.account.tokens == {f"Bearer {TOKEN}"}, "Terraform takes the token from Ansible's own environment"
    assert TOKEN not in done.stdout
    assert TOKEN not in project.events()
    assert project.left_behind() == []


def test_a_second_run_tries_to_create_everything_again(project: Project) -> None:
    project.stacks(records(www=WWW))
    assert project.play().returncode == 0

    again = project.play()

    assert again.returncode != 0, "no state is kept, so Terraform can't know the records exist"
    assert "An identical record already exists." in again.stdout
    assert "Nothing was created." in again.stdout
    assert len(project.account.records) == 2
    assert project.left_behind() == []


def test_a_run_that_fails_half_way_lists_what_it_created(project: Project) -> None:
    project.stacks(records(www=WWW, broken=REFUSED))

    done = project.play()

    assert done.returncode != 0
    assert "The stand-in refuses this record." in done.stdout
    assert "Terraform had already created these" in done.stdout
    created = {record["name"]: record_id for record_id, record in project.account.records.items()}
    assert f'- cloudflare_dns_record.this["www"] id={created["www.example.com"]}' in done.stdout
    assert '- cloudflare_dns_record.this["broken"]' not in done.stdout, "the refused record isn't listed as created"
    assert recap(done.stdout)[1] == 1
    assert project.left_behind() == []


def test_a_failed_account_stops_the_run_before_any_zone(project: Project) -> None:
    accounts: dict[str, dict[str, object]] = {"broken-account": {}, "fine-account": {}}
    groups = {"cloudflare_accounts": {"hosts": accounts}, "cloudflare_zones": {"hosts": {"example.com": {}}}}
    inventory = project.folder / "inventory" / "hosts.yml"
    inventory.write_text(yaml.safe_dump({"cloudflare": {"children": groups}}), encoding="utf-8")
    project.stacks([{"name": "dns", "variables": {"no_such_variable": 1}}], host="broken-account")
    project.stacks(records(www=WWW))

    done = project.play()

    assert done.returncode != 0
    assert "has no variable named no_such_variable" in done.stdout
    assert "PLAY [Create what each Cloudflare zone lists]" not in done.stdout, "one account that works isn't enough"
    assert project.account.requests == []


def test_a_missing_token_stops_the_run_before_terraform(project: Project) -> None:
    project.stacks(records(www=WWW))

    done = project.play(token=None)

    assert done.returncode != 0
    assert "CLOUDFLARE_API_TOKEN isn't set" in done.stdout
    assert "Initialise and plan" not in done.stdout
    assert project.account.requests == []


def test_a_machine_without_terraform_is_told_so_before_anything_runs(project: Project, tmp_path: Path) -> None:
    # The first thing that goes wrong in Ansible Automation Platform: a job in an image that has no Terraform.
    # The path here has only what Ansible itself needs to run a task.
    project.stacks(records(www=WWW))
    tools = tmp_path / "tools"
    tools.mkdir()
    for name in ("chmod", "mkdir", "rm", "sh", "sleep"):
        (tools / name).symlink_to(shutil.which(name) or name)

    done = project.play("--check", PATH=str(tools))

    assert done.returncode != 0
    # Without the apostrophe, which older versions of Ansible print doubled.
    assert "installed where Ansible runs" in done.stdout, done.stdout[-2000:]
    assert "docs/aap.md" in done.stdout
    assert "Make a private working folder" not in done.stdout
    assert project.left_behind() == []


def test_an_inventory_without_the_cloudflare_group_logs_in_nowhere(project: Project) -> None:
    # An inventory made by hand, in AAP or anywhere else, can leave out the group whose variables say that hosts
    # are never logged in to. The name can't be looked up, so a login attempt would show as unreachable at once.
    zone = "zone.invalid"
    inventory = project.folder / "inventory" / "hosts.yml"
    inventory.write_text(yaml.safe_dump({"cloudflare_zones": {"hosts": {zone: {}}}}), encoding="utf-8")
    project.stacks(records(www=WWW), host=zone, cloudflare_account_id="0" * 32)

    done = project.play("--check")

    assert "UNREACHABLE" not in done.stdout, done.stdout[-2000:]
    assert done.returncode == 0, done.stdout[-2000:]
    assert "Plan: 2 to add, 0 to change, 0 to destroy." in done.stdout
    assert project.account.requests == []


def test_a_variable_the_stack_does_not_have_stops_the_run_and_is_named(project: Project) -> None:
    stacks = records(www=WWW)
    stacks[0]["variables"]["recrods"] = {}  # type: ignore[index]
    project.stacks(stacks)

    done = project.play()

    assert done.returncode != 0
    assert "has no variable named recrods" in done.stdout
    assert "It declares: account_id, domain, records, zone_id." in done.stdout
    assert project.account.requests == []
    assert project.left_behind() == []


def test_nothing_secret_is_printed_at_the_highest_verbosity(project: Project) -> None:
    project.stacks(records(www=WWW))

    done = project.play("-vvv")

    assert done.returncode == 0, done.stdout
    assert TOKEN not in done.stdout


def test_a_secret_variable_and_a_secret_output_never_reach_the_screen(project: Project) -> None:
    # The role's own test stack has a sensitive variable that comes back as a sensitive output.
    secret = "a-secret-that-is-not-real"  # noqa: S105 - made up for this test
    made = project.folder / "made"
    made.mkdir()
    fixture = [
        {"name": "fixture", "variables": {"folder": str(made), "secret": secret, "things": {"a": {"label": "alpha"}}}}
    ]
    project.stacks(fixture, terraform_oneshot_stacks_path=str(ROOT / "roles/terraform_oneshot/molecule/default/stacks"))

    # With --diff as well, which AAP calls "Show changes": Ansible then prints what each task changed in a file.
    planned = project.play("--check", "--diff", "-vvv")
    done = project.play("--diff", "-vvv")

    assert planned.returncode == 0, planned.stdout[-2000:]
    assert done.returncode == 0, done.stdout[-2000:]
    assert (made / "a.txt").read_text(encoding="utf-8") == "alpha by nobody", "Terraform ran, and only on the real run"
    assert secret not in planned.stdout
    assert secret not in done.stdout
    assert secret not in project.events(), "callback plugins, such as the one that feeds a job log, never get it"
    assert project.left_behind() == []
