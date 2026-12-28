"""Filters for the terraform_oneshot role. They choose a stack's files and read what Terraform printed."""

from __future__ import annotations

import fnmatch
import re
from collections.abc import Iterable, Iterator
from typing import Any

# Folders and files of a stack that never reach the working folder. State and plans from an earlier run by hand would
# make Terraform believe it already manages something, and variables come from Ansible.
SKIPPED_FOLDERS = (".terraform", "tests")
SKIPPED_FILES = (
    "*.tfstate",
    "*.tfstate.*",
    "*.tfplan",
    "*.tfvars",
    "*.tfvars.json",
    "*.tfvars.example",
    "*.tftest.hcl",
    ".terraform.tfstate.lock.info",
    "crash.log",
    "crash.*.log",
    "README.md",
)
# What a stack needs whichever of its other files are chosen.
ALWAYS = ("terraform.tf", "providers.tf", "variables.tf")
VARIABLE = re.compile(r'^\s*variable\s+"([^"]+)"', re.M)
# A backend or cloud block makes Terraform keep state outside the working folder, where the role can't delete it.
BACKEND = re.compile(r'^\s*(backend\s+"[^"]+"|cloud)\s*\{', re.M)
PLAN = re.compile(r"^Plan: (?:(\d+) to import, )?(\d+) to add, (\d+) to change, (\d+) to destroy\.", re.M)


def without_variables(stacks: Iterable[dict[str, Any]]) -> list[dict[str, Any]]:
    """Each stack's name and files only. Ansible prints what a task loops over, and variables can be secret.

    `blank` names the keys that are there with nothing in them. A `files:` left empty would otherwise mean every
    file, which is the opposite of what someone who emptied it meant.
    """
    return [
        {
            "name": stack.get("name"),
            "files": stack.get("files") or [],
            "blank": [key for key in ("files", "variables") if key in stack and not stack[key] and stack[key] != {}],
        }
        for stack in stacks
    ]


def stack_files(paths: Iterable[str], only: Iterable[str] | None = None) -> list[str]:
    """Choose which of a stack's files to copy. Paths are relative to the stack's folder.

    Without `only`, every Terraform file is kept. With it, the top-level .tf files are cut down to those named, plus
    the ones every stack needs. Files in subfolders, such as scripts that the Terraform reads, are always kept.
    """
    wanted = None if only is None else {*ALWAYS, *only}
    kept = []
    for path in paths:
        parts = path.split("/")
        name = parts[-1]
        if any(part in SKIPPED_FOLDERS for part in parts[:-1]):
            continue
        if any(fnmatch.fnmatchcase(name, pattern) for pattern in SKIPPED_FILES):
            continue
        if wanted is not None and len(parts) == 1 and name.endswith(".tf") and name not in wanted:
            continue
        kept.append(path)
    return sorted(kept)


def declared_variables(texts: Iterable[str]) -> list[str]:
    """Names of the variables that the given Terraform files declare. Each item is the text of one file."""
    return sorted({name for text in texts for name in VARIABLE.findall(text)})


def keeps_state(texts: Iterable[str]) -> bool:
    """Whether any of the given Terraform files tells Terraform to keep its state somewhere."""
    return any(BACKEND.search(text) for text in texts)


def plan_counts(stdout: str) -> dict[str, int]:
    """What a plan would do, read from the summary line that Terraform prints. A plan with no line changes nothing."""
    found = PLAN.search(stdout)
    if not found:
        return {"imported": 0, "add": 0, "change": 0, "destroy": 0}
    imported, add, change, destroy = (int(number or 0) for number in found.groups())
    return {"imported": imported, "add": add, "change": change, "destroy": destroy}


def _resources(module: dict[str, Any]) -> Iterator[dict[str, Any]]:
    for resource in module.get("resources") or []:
        if resource.get("mode") != "managed":
            continue
        yield {
            "address": resource["address"],
            "type": resource["type"],
            "id": (resource.get("values") or {}).get("id"),
            # Terraform taints a resource that it created and then failed to finish. It still exists.
            "tainted": bool(resource.get("tainted")),
        }
    for child in module.get("child_modules") or []:
        yield from _resources(child)


def created(show: dict[str, Any]) -> dict[str, Any]:
    """What a state holds, from `terraform show -json`: each resource's address and ID, and the outputs.

    Sensitive outputs are kept apart, so that printing `outputs` is always safe.
    """
    values = show.get("values") or {}
    outputs = values.get("outputs") or {}
    return {
        "resources": sorted(_resources(values.get("root_module") or {}), key=lambda resource: resource["address"]),
        "outputs": {name: output.get("value") for name, output in outputs.items() if not output.get("sensitive")},
        "sensitive_outputs": {name: output.get("value") for name, output in outputs.items() if output.get("sensitive")},
    }


def resource_lines(resources: Iterable[dict[str, Any]]) -> list[str]:
    """One line of text for each resource, for a report that a person reads."""
    lines = []
    for resource in resources:
        line = resource["address"]
        if resource.get("id") is not None:
            line += f" id={resource['id']}"
        if resource.get("tainted"):
            line += " (created, then failed part-way)"
        lines.append(line)
    return lines


class FilterModule:
    """Makes the filters available to the role's tasks."""

    def filters(self) -> dict[str, Any]:
        return {
            "terraform_oneshot_without_variables": without_variables,
            "terraform_oneshot_files": stack_files,
            "terraform_oneshot_declared": declared_variables,
            "terraform_oneshot_keeps_state": keeps_state,
            "terraform_oneshot_plan_counts": plan_counts,
            "terraform_oneshot_created": created,
            "terraform_oneshot_lines": resource_lines,
        }
