"""Shared set-up: a copy of the project to run in, and the stand-in for Cloudflare."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml
from fake_cloudflare import Account, running

ROOT = Path(__file__).resolve().parent.parent
TOKEN = "test-token-that-is-not-real"  # noqa: S105 - made up, and only the stand-in ever sees it
ZONE = "example.com"
ZONE_ID = "1" * 32


@dataclass
class Project:
    """A copy of the project with its own host_vars, pointed at the stand-in."""

    folder: Path
    work: Path
    account: Account

    def stacks(self, stacks: list[dict[str, Any]], host: str = ZONE, **more: Any) -> None:
        """Say which stacks the zone runs, and set any other variables for it."""
        values = {"cloudflare_zone_id": ZONE_ID, "terraform_oneshot_stacks": stacks, **more}
        (self.folder / "host_vars" / f"{host}.yml").write_text(yaml.safe_dump(values), encoding="utf-8")

    def play(self, *options: str, token: str | None = TOKEN, **more: str) -> subprocess.CompletedProcess[str]:
        """Run site.yml the way a person would, and return what they would see. `more` is added to the environment."""
        env = {
            **os.environ,
            "CLOUDFLARE_BASE_URL": self.account.url,
            "ANSIBLE_NOCOLOR": "1",
            "ANSIBLE_FORCE_COLOR": "0",
            # Record what every callback plugin is given, which is more than the screen shows.
            "ANSIBLE_CALLBACK_PLUGINS": str(ROOT / "tests" / "callback_plugins"),
            "ANSIBLE_CALLBACKS_ENABLED": "dump_everything",
            "DUMP_EVERYTHING_TO": str(self.events_file),
            **more,
        }
        env.pop("CLOUDFLARE_API_TOKEN", None)
        if token is not None:
            env["CLOUDFLARE_API_TOKEN"] = token
        program = str(Path(sys.executable).parent / "ansible-playbook")
        done = subprocess.run(
            [program, "site.yml", *options], cwd=self.folder, env=env, check=False, timeout=600,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
        )  # fmt: skip
        # Terraform and Ansible both wrap long lines, so a test looks for its words on one line of single spaces.
        done.stdout = " ".join(done.stdout.split())
        return done

    @property
    def events_file(self) -> Path:
        return self.folder.parent / "events.jsonl"

    def events(self) -> str:
        """Everything Ansible handed to callback plugins: each task's result, and what each loop ran over."""
        return self.events_file.read_text(encoding="utf-8")

    def left_behind(self) -> list[str]:
        """Anything still in the folder that working folders are made in."""
        return sorted(path.name for path in self.work.iterdir())


@pytest.fixture
def project(tmp_path: Path) -> Iterator[Project]:
    folder = tmp_path / "project"
    folder.mkdir()
    for name in ("site.yml", "ansible.cfg"):
        shutil.copy(ROOT / name, folder / name)
    for name in ("roles", "terraform", "collections"):
        (folder / name).symlink_to(ROOT / name)
    shutil.copytree(ROOT / "group_vars", folder / "group_vars")
    (folder / "host_vars").mkdir()
    (folder / "inventory").mkdir()
    inventory = {
        "cloudflare": {"children": {"cloudflare_accounts": {"hosts": {}}, "cloudflare_zones": {"hosts": {ZONE: {}}}}}
    }
    (folder / "inventory" / "hosts.yml").write_text(yaml.safe_dump(inventory), encoding="utf-8")
    work = tmp_path / "work"
    work.mkdir()
    # The providers are downloaded once into the project's own cache, and every test reuses them.
    shared = {
        "terraform_oneshot_temp_path": str(work),
        "terraform_oneshot_plugin_cache": str(ROOT / ".cache" / "terraform-plugins"),
    }
    (folder / "group_vars" / "all.yml").write_text(yaml.safe_dump(shared), encoding="utf-8")
    with running() as account:
        yield Project(folder, work, account)
