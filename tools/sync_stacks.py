#!/usr/bin/env python3
"""Copy the stacks in from a checkout of cloudflare-terraform, or check that the copies still match it.

  sync_stacks.py <checkout>           copy examples/ into terraform/, and write examples/ and docs/stacks.md
  sync_stacks.py <checkout> --check   change nothing, and fail if anything here differs from what a copy would write

The checkout must have no uncommitted changes under examples/, because its commit is recorded in
terraform/UPSTREAM.json. Stacks of your own in terraform/ are left alone: only the names in that file are replaced.
"""

from __future__ import annotations

import argparse
import filecmp
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import stack_docs

ROOT = Path(__file__).resolve().parent.parent
REPOSITORY = "https://github.com/talorh/cloudflare-terraform"
RECORD = "terraform/UPSTREAM.json"
# What stays behind: upstream's own tests, and anything a run of Terraform by hand leaves in a folder.
LEFT_OUT = shutil.ignore_patterns(
    ".terraform", "tests", "*.tfstate", "*.tfstate.*", "*.tfplan", "*.tfvars", "crash*.log"
)
LINK = re.compile(r"\]\((\.\./[^)#\s]*)(#[^)\s]*)?\)")
# Upstream sends readers to its own guide for running Terraform by hand. Here a stack is run by the playbook.
RUN_GUIDE = {"examples/README.md#run-one": "../../docs/getting-started.md#run-a-stack"}


class Failed(Exception):
    """The copy can't be made, or the check found a difference."""


def git(checkout: Path, *words: str) -> str:
    program = shutil.which("git")
    if not program:
        raise Failed("git isn't installed, and the copy records the commit it came from.")
    done = subprocess.run(  # noqa: S603 - arguments as a list, and no shell
        [program, "-C", str(checkout), *words], check=True, timeout=60, capture_output=True, encoding="utf-8"
    )
    return done.stdout.strip()


def rewrite_links(text: str, stack: str, commit: str, names: set[str]) -> str:
    """Point a copied README's links at places that exist here, or at upstream's file at the recorded commit."""

    def replace(found: re.Match[str]) -> str:
        anchor = found.group(2) or ""
        parts: list[str] = []
        for part in f"examples/{stack}/{found.group(1)}".split("/"):
            if part == "..":
                parts.pop()
            elif part not in ("", "."):
                parts.append(part)
        target = "/".join(parts)
        if target + anchor in RUN_GUIDE:
            return f"]({RUN_GUIDE[target + anchor]})"
        if len(parts) > 1 and parts[0] == "examples" and parts[1] in names:
            return found.group(0)
        return f"]({REPOSITORY}/blob/{commit}/{target}{anchor})"

    return LINK.sub(replace, text)


def build(checkout: Path, out: Path) -> list[str]:
    """Write everything a copy consists of under `out`, and return the names of the stacks."""
    examples = checkout / "examples"
    if not examples.is_dir():
        raise Failed(f"{checkout} has no examples folder. Give the path to a checkout of {REPOSITORY}.")
    if git(checkout, "status", "--porcelain", "--", "examples"):
        raise Failed(f"{examples} has uncommitted changes. Commit or stash them, so the recorded commit is true.")
    commit = git(checkout, "rev-parse", "HEAD")
    names = sorted(folder.name for folder in examples.iterdir() if (folder / "terraform.tf").is_file())
    for name in names:
        target = out / "terraform" / name
        shutil.copytree(examples / name, target, ignore=LEFT_OUT)
        readme = target / "README.md"
        readme.write_text(rewrite_links(readme.read_text(encoding="utf-8"), name, commit, set(names)), encoding="utf-8")
    record = {"repository": REPOSITORY, "commit": commit, "stacks": names}
    (out / RECORD).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    stack_docs.write(ROOT, out, names)
    return names


def differences(built: Path, names: list[str]) -> list[str]:
    """Paths that differ between what was built and this repository."""
    found: list[str] = []

    def compare(pair: filecmp.dircmp[str], prefix: str) -> None:
        found.extend(f"{prefix}/{name}" for name in [*pair.left_only, *pair.right_only, *pair.diff_files])
        for name, inner in pair.subdirs.items():
            compare(inner, f"{prefix}/{name}")

    for name in names:
        here = ROOT / "terraform" / name
        if not here.is_dir():
            found.append(f"terraform/{name}")
            continue
        compare(
            filecmp.dircmp(built / "terraform" / name, here, ignore=[".terraform"], shallow=False), f"terraform/{name}"
        )
    single = [RECORD, "docs/stacks.md", *(f"examples/{name}.yml" for name in names)]
    for path in single:
        if not (ROOT / path).is_file() or (ROOT / path).read_bytes() != (built / path).read_bytes():
            found.append(path)
    # An example left behind by a stack that upstream has dropped. Examples for stacks of your own are left alone.
    record = ROOT / RECORD
    earlier = json.loads(record.read_text(encoding="utf-8"))["stacks"] if record.is_file() else []
    stale = [name for name in earlier if name not in names and (ROOT / "examples" / f"{name}.yml").is_file()]
    return sorted([*found, *(f"examples/{name}.yml" for name in stale)])


def install(built: Path, names: list[str]) -> None:
    """Replace the copies here with what was built."""
    record = ROOT / RECORD
    earlier = json.loads(record.read_text(encoding="utf-8"))["stacks"] if record.is_file() else []
    for name in {*earlier, *names}:
        shutil.rmtree(ROOT / "terraform" / name, ignore_errors=True)
        (ROOT / "examples" / f"{name}.yml").unlink(missing_ok=True)
    shutil.copytree(built, ROOT, dirs_exist_ok=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Copy the stacks in from cloudflare-terraform, or check the copies.")
    parser.add_argument("checkout", type=Path, help="a checkout of cloudflare-terraform")
    parser.add_argument("--check", action="store_true", help="change nothing; fail if the copies differ")
    args = parser.parse_args()
    try:
        with tempfile.TemporaryDirectory() as scratch:
            built = Path(scratch)
            names = build(args.checkout.resolve(), built)
            if not args.check:
                install(built, names)
                print(f"Copied {len(names)} stacks into terraform/.")
                return 0
            changed = differences(built, names)
            if changed:
                raise Failed("These differ from upstream's copy. Run without --check:\n  " + "\n  ".join(changed))
            print(f"{len(names)} stacks match upstream.")
            return 0
    except Failed as problem:
        print(problem, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
