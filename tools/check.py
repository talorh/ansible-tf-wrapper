#!/usr/bin/env python3
"""The checks that no other tool does. `make check` runs them with the linters and the tests.

check.py                 run all four
check.py links private   run only these: layout, links, private or terraform

layout     the project keeps the standard Ansible layout
links      every link between the documents leads somewhere
private    no token, key, real account ID or real email address is in a file
terraform  every stack is formatted, and valid against the provider version in its lock file
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "terraform-plugins"
SKIP = {".git", ".venv", ".cache", ".ansible", ".terraform", "ansible_collections", "__pycache__", ".mypy_cache"}
SKIP |= {".pytest_cache", ".ruff_cache"}
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
HEADING = re.compile(r"^#{1,6} +(.+?) *$", re.M)
FENCE = re.compile(r"^ *```.*?^ *```", re.M | re.S)
SECRET = re.compile(
    r"(cfut|cfat|cfk)_[A-Za-z0-9_-]{20,}|eyJhIjoi[A-Za-z0-9+/=]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)
LONG_ID = re.compile(r"(?<![0-9a-f])[0-9a-f]{32}(?![0-9a-f])")
EMAIL = re.compile(r"[\w.+-]+@((?:[\w-]+\.)+[a-zA-Z]{2,})")
MADE_UP_DOMAINS = re.compile(r"(^|\.)(example\.(com|net|org)|example|test|invalid)$")
# The stacks are checked for private details upstream, and hold IDs that Cloudflare gives every account.
# The standards are copies of a catalogue, and the lock file is hashes.
NOT_OURS = ("terraform/", "docs/standards/", "uv.lock")


class Failed(Exception):
    """A check found something."""


def files(*suffixes: str) -> Iterator[Path]:
    for folder, names, found in os.walk(ROOT):
        names[:] = sorted(name for name in names if name not in SKIP)
        yield from (Path(folder) / name for name in sorted(found) if not suffixes or name.endswith(suffixes))


def layout() -> None:
    needed = ("site.yml", "ansible.cfg", "inventory/hosts.yml", "collections/requirements.yml")
    misplaced = ("inventory/group_vars", "inventory/host_vars", "playbooks")
    problems = [f"{path} is missing" for path in needed if not (ROOT / path).is_file()]
    problems += [f"move {path} to the project's root" for path in misplaced if (ROOT / path).exists()]
    if problems:
        raise Failed("\n".join(problems))


def anchor(heading: str) -> str:
    """The address GitHub gives a heading."""
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def links() -> None:
    problems = []
    for page in files(".md"):
        text = FENCE.sub("", page.read_text(encoding="utf-8"))
        for link in LINK.findall(text):
            if re.match(r"[a-z]+:", link):
                continue
            path, _, fragment = link.partition("#")
            target = (page.parent / path).resolve() if path else page
            if not target.exists():
                problems.append(f"{page.relative_to(ROOT)}: {link} leads nowhere")
            elif fragment and target.suffix == ".md":
                headings = HEADING.findall(FENCE.sub("", target.read_text(encoding="utf-8")))
                if fragment not in {anchor(heading) for heading in headings}:
                    problems.append(f"{page.relative_to(ROOT)}: {link} has no such heading")
    if problems:
        raise Failed("\n".join(problems))


def private() -> None:
    problems = []
    for path in files():
        name = path.relative_to(ROOT).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        if SECRET.search(text) and name != "tools/check.py":
            problems.append(f"{name}: holds a token or a private key. Revoke it first, then take it out.")
        if name.startswith(NOT_OURS):
            continue
        # An ID of one repeated character is plainly made up. Anything else may be someone's account or zone.
        real_ids = sorted(found for found in set(LONG_ID.findall(text)) if len(set(found)) > 1)
        problems += [f"{name}: {found} isn't a made-up ID" for found in real_ids]
        real = {found.group(0) for found in EMAIL.finditer(text) if not MADE_UP_DOMAINS.search(found.group(1))}
        problems += [f"{name}: {address} isn't on an example domain" for address in sorted(real - {"git@github.com"})]
    if problems:
        raise Failed("\n".join(sorted(problems)))


def run(program: str, *words: str, folder: Path) -> None:
    env = {**os.environ, "TF_IN_AUTOMATION": "1", "TF_PLUGIN_CACHE_DIR": str(CACHE), "CHECKPOINT_DISABLE": "1"}
    done = subprocess.run(  # noqa: S603 - arguments as a list, and no shell
        [program, *words], cwd=folder, env=env, check=False, timeout=600, encoding="utf-8",
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )  # fmt: skip
    if done.returncode:
        raise Failed(f"{folder.name}: terraform {' '.join(words)}\n{done.stdout.strip()}")


def terraform() -> None:
    program = shutil.which("terraform")
    if not program:
        raise Failed("terraform isn't installed.")
    fixtures = ROOT / "roles" / "terraform_oneshot" / "molecule"
    for folder in (ROOT / "terraform", fixtures):
        run(program, "fmt", "-check", "-recursive", "-diff", folder=folder)
    stacks = sorted(path.parent for path in (ROOT / "terraform").glob("*/terraform.tf"))
    CACHE.mkdir(parents=True, exist_ok=True)

    def validate(stack: Path) -> None:
        # In a copy, so that the stack's own folder never gains a .terraform folder for a run to trip over.
        with tempfile.TemporaryDirectory() as scratch:
            copy = Path(scratch) / stack.name
            shutil.copytree(stack, copy, ignore=shutil.ignore_patterns(".terraform", "*.tfstate*"))
            run(program, "init", "-input=false", "-backend=false", "-lockfile=readonly", folder=copy)
            run(program, "validate", folder=copy)

    # The first stack fills the provider cache alone. Terraform's cache isn't safe to fill from two runs at once.
    validate(stacks[0])
    with ThreadPoolExecutor(max_workers=6) as pool:
        list(pool.map(validate, stacks[1:]))


CHECKS: dict[str, Callable[[], None]] = {"layout": layout, "links": links, "private": private, "terraform": terraform}


def main() -> int:
    parser = argparse.ArgumentParser(description="The checks that no other tool does.")
    parser.add_argument("checks", nargs="*", choices=[*CHECKS, []], help="which to run; all of them if none is named")
    failed = 0
    for name in parser.parse_args().checks or CHECKS:
        try:
            CHECKS[name]()
            print(f"ok      {name}")
        except Failed as problem:
            failed += 1
            print(f"FAILED  {name}\n{problem}", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
