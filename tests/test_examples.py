"""The generated examples: every stack has one, and each one makes a plan when it is run through the playbook."""

from __future__ import annotations

import json
import re
from pathlib import Path

import yaml
from conftest import ROOT, Project

# These stacks look things up in the account while planning, and the stand-in for Cloudflare has nothing to find.
NEEDS_AN_ACCOUNT = {"account", "zero-trust-casb-and-risk"}
VAULT = re.compile(r"vault_[a-z0-9_]+")


def example_files() -> list[Path]:
    return sorted((ROOT / "examples").glob("*.yml"))


def test_every_copied_stack_has_an_example() -> None:
    # Only the stacks that were copied in. A stack of your own needs no example.
    copied = set(json.loads((ROOT / "terraform" / "UPSTREAM.json").read_text(encoding="utf-8"))["stacks"])

    assert copied <= {folder.name for folder in (ROOT / "terraform").iterdir() if folder.is_dir()}
    assert copied <= {path.stem for path in example_files()}


def test_every_example_plans_through_the_playbook(project: Project) -> None:
    stacks = []
    secrets = {}
    for path in example_files():
        text = path.read_text(encoding="utf-8")
        secrets.update(dict.fromkeys(VAULT.findall(text), "test-only"))
        if path.stem not in NEEDS_AN_ACCOUNT:
            stacks.extend(yaml.safe_load(text)["terraform_oneshot_stacks"])
    shared = project.folder / "group_vars" / "all.yml"
    shared.write_text(shared.read_text(encoding="utf-8") + yaml.safe_dump(secrets), encoding="utf-8")
    project.stacks(stacks)

    done = project.play("--check")

    failed = re.findall(r'Stack ([a-z0-9-]+) failed at "[^"]+"\. .{0,400}', done.stdout)
    assert done.returncode == 0, failed or done.stdout[-2000:]
    assert len(re.findall(r"Plan: \d+ to add, 0 to change, 0 to destroy\.", done.stdout)) == len(stacks)
    assert project.account.writes() == 0
    assert project.account.dry_runs() == {"rulesets"}, (
        "the provider asks Cloudflare to check each ruleset, and only that"
    )
    assert project.left_behind() == []
