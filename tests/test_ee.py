"""site.yml as a job in Ansible Automation Platform: in the execution environment image, started by ansible-runner.

AAP starts every job with ansible-runner, in a container made from the job template's image. These tests lay a job
out the way AAP does and start it the same way, with the real Cloudflare provider and the stand-in for Cloudflare:

  /runner/project                   the project, as a sync leaves it
  /runner/requirements_collections  what the sync installed from collections/requirements.yml
  /runner/inventory/hosts           the inventory, as a script that prints JSON
  the job's environment             where a credential puts CLOUDFLARE_API_TOKEN

`make ee` builds the image first. AAP itself isn't here, so its own parts aren't tested: the project sync, the
credential type and the job template.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import uuid
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml
from conftest import ROOT, TOKEN, ZONE, ZONE_ID
from fake_cloudflare import Account, running

IMAGE = os.environ.get("TERRAFORM_ONESHOT_EE", "ansible-tf-wrapper-ee:latest")
# What AAP runs job containers with.
RUNTIME = "podman"
ACCOUNT = "my-account"
SECRET = "a-secret-that-is-not-real"  # noqa: S105 - made up for these tests
WWW = {"name": "www.example.com", "type": "A", "content": "192.0.2.10", "proxied": True}
FROM_THE_PROJECT = {"cloudflare": {"children": ["cloudflare_accounts", "cloudflare_zones"]}}
# AAP on a server starts the container as root, inside a container runtime that has no root on the server itself.
AAP_ON_A_SERVER = ("--user=root",)
# OpenShift starts it as a user ID of its own choosing, in group 0, and that user owns the job's folder.
OPENSHIFT = ("--user=12345:0", "--userns=keep-id:uid=12345,gid=0")


@dataclass
class Done:
    """What AAP keeps of a job: whether it worked, its output and its events."""

    returncode: int
    stdout: str
    events: str


@dataclass
class Job:
    """A job's folder, laid out as AAP lays it out."""

    folder: Path
    cache: Path
    account: Account

    def inventory(self, groups: dict[str, Any], **hostvars: dict[str, Any]) -> None:
        """Write the inventory the way AAP hands it to a job: a script that prints JSON."""
        listing = {"_meta": {"hostvars": hostvars}, **groups}
        script = self.folder / "inventory" / "hosts"
        script.write_text(f"#!/usr/bin/env python3\nprint({json.dumps(json.dumps(listing))})\n", encoding="utf-8")
        script.chmod(0o755)

    def host_vars(self, host: str, **values: Any) -> None:
        """Set a host's variables in the project, where this project keeps them."""
        path = self.folder / "project" / "host_vars" / f"{host}.yml"
        path.write_text(yaml.safe_dump(values), encoding="utf-8")

    def run(self, *options: str, user: tuple[str, ...] = AAP_ON_A_SERVER, shared_cache: bool = True) -> Done:
        """Start the job with ansible-runner, and return what AAP would keep of it."""
        ident = uuid.uuid4().hex
        command = [
            str(Path(sys.executable).parent / "ansible-runner"), "run", str(self.folder),
            "--playbook", "site.yml", "--ident", ident,
            "--process-isolation", "--process-isolation-executable", RUNTIME, "--container-image", IMAGE,
            # The stand-in for Cloudflare listens on this machine, so the job shares its network.
            "--container-option=--network=host", *(f"--container-option={option}" for option in user),
        ]  # fmt: skip
        if shared_cache:
            # A job downloads the provider into its own copy of the project. Most of the tests share one download.
            command.append(f"--container-volume-mount={self.cache}:/runner/project/.cache/terraform-plugins:z")
        if options:
            command.append(f"--cmdline={' '.join(options)}")
        done = subprocess.run(
            command, check=False, timeout=900, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8"
        )
        kept = self.folder / "artifacts" / ident
        assert (kept / "stdout").is_file(), f"ansible-runner didn't start the job:\n{done.stdout[-3000:]}"
        events = "\n".join(path.read_text(encoding="utf-8") for path in sorted((kept / "job_events").glob("*.json")))
        stdout = " ".join((kept / "stdout").read_text(encoding="utf-8").split())
        return Done(done.returncode, stdout, events)


@pytest.fixture(scope="session")
def image() -> str:
    """The image, which `make ee` builds before it runs these tests."""
    found = subprocess.run([RUNTIME, "image", "exists", IMAGE], check=False)
    assert found.returncode == 0, f"There is no image named {IMAGE}. `make ee` builds it and then runs these tests."
    return IMAGE


@pytest.fixture(scope="session")
def cache(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """One provider cache for the jobs that share one. It starts empty, so the first of them fills it in the image."""
    return tmp_path_factory.mktemp("provider-cache")


@pytest.fixture
def job(tmp_path: Path, cache: Path, image: str) -> Iterator[Job]:
    folder = tmp_path / "job"
    project = folder / "project"
    unwanted = shutil.ignore_patterns("__pycache__", ".terraform", "*.tfstate*")
    for name in ("site.yml", "ansible.cfg"):
        project.mkdir(parents=True, exist_ok=True)
        shutil.copy(ROOT / name, project / name)
    for name in ("group_vars", "roles", "terraform"):
        shutil.copytree(ROOT / name, project / name, ignore=unwanted)
    (project / "host_vars").mkdir()
    shutil.copytree(
        ROOT / "collections" / "ansible_collections", folder / "requirements_collections/ansible_collections"
    )
    (folder / "inventory").mkdir()
    with running() as account:
        environment = {
            "CLOUDFLARE_API_TOKEN": TOKEN,
            "CLOUDFLARE_BASE_URL": account.url,
            # AAP points Ansible at the collections it installed for the project, ahead of the image's own.
            "ANSIBLE_COLLECTIONS_PATH": "/runner/requirements_collections:/usr/share/ansible/collections",
            "ANSIBLE_NOCOLOR": "1",
        }
        (folder / "env").mkdir()
        (folder / "env" / "envvars").write_text(yaml.safe_dump(environment), encoding="utf-8")
        yield Job(folder, cache, account)


def dns(**named: dict[str, object]) -> list[dict[str, object]]:
    """The dns stack, cut down to its records."""
    return [{"name": "dns", "files": ["records.tf"], "variables": {"records": named}}]


def test_the_image_has_the_versions_its_definition_pins(image: str) -> None:
    definition = yaml.safe_load((ROOT / "execution-environment.yml").read_text(encoding="utf-8"))
    steps = definition["additional_build_steps"]["append_final"]
    terraform = next(step.split("=")[1] for step in steps if step.startswith("ARG TERRAFORM_VERSION="))
    ansible_core = definition["dependencies"]["ansible_core"]["package_pip"].split("==")[1]

    done = subprocess.run(
        [RUNTIME, "run", "--rm", image, "sh", "-c", "terraform version && ansible --version"],
        check=True, stdout=subprocess.PIPE, encoding="utf-8",
    )  # fmt: skip

    assert f"Terraform v{terraform}\n" in done.stdout, "build the image again after changing its definition"
    assert f"ansible [core {ansible_core}]" in done.stdout


def test_a_check_job_shows_the_plan_and_creates_nothing(job: Job) -> None:
    job.inventory({**FROM_THE_PROJECT, "cloudflare_zones": {"hosts": [ZONE]}})
    job.host_vars(ZONE, cloudflare_zone_id=ZONE_ID, terraform_oneshot_stacks=dns(www=WWW))

    # As a job in AAP does, this one makes the provider cache in its own copy of the project and fills it.
    done = job.run("--check", "--diff", shared_cache=False)

    assert done.returncode == 0, done.stdout[-3000:]
    assert any((job.folder / "project/.cache/terraform-plugins").iterdir()), "Terraform downloaded the provider"
    assert 'cloudflare_dns_record.this["www"] will be created' in done.stdout
    assert "Plan: 2 to add, 0 to change, 0 to destroy." in done.stdout
    assert f"{ZONE} : ok=" in done.stdout
    assert job.account.requests == []


def test_a_run_job_creates_once_and_keeps_secrets_out_of_what_aap_stores(job: Job) -> None:
    # The account runs the role's own test stack, which has a sensitive variable that comes back as a sensitive
    # output. The zone runs the dns stack against the stand-in.
    job.inventory(
        {**FROM_THE_PROJECT, "cloudflare_accounts": {"hosts": [ACCOUNT]}, "cloudflare_zones": {"hosts": [ZONE]}}
    )
    (job.folder / "made").mkdir()
    fixture = {"folder": "/runner/made", "secret": SECRET, "things": {"a": {"label": "alpha"}}}
    job.host_vars(
        ACCOUNT,
        terraform_oneshot_stacks=[{"name": "fixture", "variables": fixture}],
        terraform_oneshot_stacks_path="/runner/project/roles/terraform_oneshot/molecule/default/stacks",
    )
    job.host_vars(ZONE, cloudflare_zone_id=ZONE_ID, terraform_oneshot_stacks=dns(www=WWW))

    done = job.run("--diff", "-vvv")

    assert done.returncode == 0, done.stdout[-3000:]
    assert (job.folder / "made" / "a.txt").read_text(encoding="utf-8") == "alpha by nobody"
    assert job.account.created() == ["example.com", "www.example.com"], "the CAA record and www"
    for record_id in job.account.records:
        assert f"id={record_id}" in done.stdout, "the job's output is the only record of what was made"
    assert job.account.tokens == {f"Bearer {TOKEN}"}, "Terraform takes the token from the job's environment"
    for secret in (TOKEN, SECRET):
        assert secret not in done.stdout
        assert secret not in done.events, "AAP stores every event of a job"


def test_a_job_runs_as_the_user_openshift_gives_it_from_an_inventory_made_by_hand(job: Job) -> None:
    # No cloudflare group, so nothing from group_vars/cloudflare.yml applies: the plays alone keep Ansible from
    # logging in to the zone, and choose the Python that modules run under.
    job.inventory({"cloudflare_zones": {"hosts": [ZONE]}}, **{ZONE: {"cloudflare_account_id": "0" * 32}})
    job.host_vars(ZONE, cloudflare_zone_id=ZONE_ID, terraform_oneshot_stacks=dns(www=WWW))

    done = job.run("--check", "-vvv", user=OPENSHIFT)

    assert done.returncode == 0, done.stdout[-3000:]
    assert "Plan: 2 to add, 0 to change, 0 to destroy." in done.stdout
    assert "UNREACHABLE" not in done.stdout
    assert "EXEC /bin/sh -c '/usr/bin/python3.12 " in done.stdout, "modules run under the Python that runs Ansible"
    assert "EXEC /bin/sh -c '/usr/bin/python3 " not in done.stdout, "the image's other Python is too old"
    assert job.account.requests == []
