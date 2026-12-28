#!/usr/bin/env python3
"""Make Claude Code ask a person before it runs a playbook for real.

`.claude/settings.json` runs this before every shell command an agent proposes. A run of `ansible-playbook` creates
objects that this project can't remove, so one without `--check` needs a yes. It reads the proposed command as JSON
on standard input and answers "ask" for a real run. For anything else it says nothing, and the usual rules apply.

It backs AGENTS.md's first hard rule. It is a prompt, not a wall: it reads only the command line it is shown.
"""

from __future__ import annotations

import json
import re
import shlex
import sys

PROGRAMS = ("ansible-playbook", "ansible-navigator")
# Options that stop a run before it changes anything.
HARMLESS = {"--check", "--syntax-check", "--list-hosts", "--list-tasks", "--list-tags", "--version", "--help", "-h"}
# Words that may come before the program: they start it, and don't decide what it does.
WRAPPERS = {"uv", "uvx", "run", "sudo", "env", "time", "nohup", "exec", "command", "timeout", "nice", "bash", "sh"}
DURATION = re.compile(r"\d+(\.\d+)?[smhd]?")
SEPARATOR = re.compile(r"&&|\|\||[;|\n]")
REASON = (
    "This runs a playbook without --check. A real run creates Cloudflare objects, and this project keeps no state, "
    "so it can't remove them or safely run twice. Show the plan from --check first."
)


def words(part: str) -> list[str]:
    try:
        return shlex.split(part)
    except ValueError:
        return part.split()


def runs_a_playbook(found: list[str]) -> bool:
    """Whether the program these words run is a playbook runner, and not one that only mentions it, such as grep."""
    for word in found:
        if word.rsplit("/", 1)[-1] in PROGRAMS:
            return True
        if not (word.startswith("-") or "=" in word or word in WRAPPERS or DURATION.fullmatch(word)):
            return False
    return False


def needs_a_yes(command: str) -> bool:
    """Whether any part of a shell command runs a playbook for real."""
    for part in SEPARATOR.split(command):
        found = words(part)
        # A command handed to a shell as one quoted word, as in `bash -c "..."`.
        if any(" " in word and needs_a_yes(word) for word in found):
            return True
        if not runs_a_playbook(found):
            continue
        short = {letter for word in found if re.fullmatch(r"-[A-Za-z]+", word) for letter in word[1:]}
        if not (HARMLESS & set(found)) and "C" not in short:
            return True
    return False


def main() -> int:
    try:
        command = json.load(sys.stdin)["tool_input"]["command"]
    except (ValueError, KeyError, TypeError):
        return 0
    if isinstance(command, str) and needs_a_yes(command):
        answer = {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": REASON}
        print(json.dumps({"hookSpecificOutput": answer}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
