#!/usr/bin/env python3
"""Make Claude Code ask a person before it runs a playbook for real.

`.claude/settings.json` runs this before each command an agent proposes. A real run creates objects that this
project can't remove, so one without `--check` needs a yes. The proposed command arrives as JSON on standard input.
The answer is "ask" for a real run, and for anything this can't read. For the rest it says nothing.

It backs the first hard rule in AGENTS.md. It is a prompt, not a wall: it reads only the command line it is shown,
so a script that runs a playbook gets past it. When it is unsure, it asks.
"""

from __future__ import annotations

import json
import re
import shlex
import sys
from collections.abc import Iterator
from typing import Any

# Subcommands of ansible-navigator that only read.
NAVIGATOR_READS = {"doc", "inventory", "config", "collections", "images", "settings", "lint", "welcome"}
# In an ad-hoc `ansible` command, these words mean it runs the role.
ROLE = re.compile(r"include_role|import_role|terraform_oneshot")
# Options that stop a run before it changes anything, and the short options that take no value.
HARMLESS = {"--check", "--syntax-check", "--list-hosts", "--list-tasks", "--list-tags", "--version", "--help"}
VALUELESS = HARMLESS | {"--diff", "--become", "--ask-pass", "--ask-become-pass", "--ask-vault-pass", "--verbose"}
CLUSTER = re.compile(r"-[CDvKkbJh]+")
# Commands that mention a program without running it.
READS = {"grep", "egrep", "fgrep", "rg", "echo", "printf", "which", "type", "whereis", "man", "ls", "cat", "head"}
READS |= {"tail", "wc", "less"}
# Commands whose quoted arguments are prose, such as a commit message.
PROSE = {"git", "gh"}
# Any of the programs above, for a command line that can't be split into words.
MENTIONED = re.compile(r"ansible(-playbook|-pull|-runner|-navigator|\s)")
SKIPPED = {"if", "then", "else", "elif", "fi", "for", "while", "until", "do", "done", "case", "esac", "time", "!"}
ASSIGNMENT = re.compile(r"[A-Za-z_][A-Za-z0-9_]*=.*", re.S)
NEW_LINE = "\x1e"
BACKTICK = "\x1f"
REAL_RUN = (
    "This runs a playbook without --check. A real run creates Cloudflare objects, and this project keeps no state, "
    "so it can't remove them or safely run twice. Show the plan from --check first."
)
UNREADABLE = "The check for real playbook runs couldn't read this command, so it needs a yes."


def simple_commands(command: str) -> list[list[str]]:
    """Split a command line into its simple commands, as words, the way a shell would."""
    text = command.replace("\\\n", " ").replace("\n", f"\n{NEW_LINE}\n").replace("`", f" {BACKTICK} ")
    lexer = shlex.shlex(text, posix=True, punctuation_chars=True)
    lexer.whitespace_split = True
    # shlex takes a # in the middle of a word as a comment, and a shell doesn't. Comments are handled in harmless().
    lexer.commenters = ""
    parts: list[list[str]] = [[]]
    for word in lexer:
        if word in (NEW_LINE, BACKTICK, "{", "}") or (word and set(word) <= set(";|&()")):
            parts.append([])
        else:
            parts[-1].append(word)
    return [part for part in parts if part]


def harmless(options: list[str], short_check: bool = True) -> bool:
    """Whether the options after a program stop it before it changes anything.

    `short_check` says whether -C means --check for this program. For ansible-pull it names a branch.
    """
    letters = {"C", "h"} if short_check else {"h"}
    for index, word in enumerate(options):
        if word.startswith("#"):
            return False  # the rest may be a comment, so nothing after this counts
        named = word in HARMLESS or (CLUSTER.fullmatch(word) and set(word) & letters)
        before = options[index - 1] if index else ""
        # An option just before it that may take a value could be taking this word as that value.
        takes_it = before.startswith("-") and before not in VALUELESS and not CLUSTER.fullmatch(before)
        if named and not takes_it:
            return True
    return False


def real_run(part: list[str]) -> bool:
    """Whether one simple command runs a playbook, or the role, for real."""
    names = [word.rsplit("/", 1)[-1] for word in part]
    # A command substitution runs wherever it sits, even inside a quoted word given to echo.
    if any(("$(" in word or BACKTICK in word) and needs_a_yes(word) for word in part):
        return True
    first = next((name for name in names if name not in SKIPPED and not ASSIGNMENT.fullmatch(name)), "")
    if first in READS | PROSE:
        return False
    # A quoted word may be a command line that this program runs, as in `bash -c "..."` or `tmux new '...'`.
    if any(" " in word and needs_a_yes(word) for word in part):
        return True
    for index, name in enumerate(names):
        rest = part[index + 1 :]
        module = names[index - 1 : index] == ["-m"]  # as in `python -m ansible playbook site.yml`
        if name == "ansible-pull" or (name == "ansible" and module and rest[:1] == ["pull"]):
            return not harmless(rest, short_check=False)
        if name == "ansible-playbook" or (name == "ansible" and module and rest[:1] == ["playbook"]):
            return not harmless(rest)
        if name == "ansible-runner":
            return not ({"--help", "-h", "--version"} & set(rest))
        if name == "ansible-navigator":
            subcommand = next((word for word in rest if not word.startswith("-")), "")
            return subcommand not in NAVIGATOR_READS and not harmless(rest)
        if name == "ansible" and not module and any(ROLE.search(word) for word in rest):
            return not harmless(rest)
    return False


def needs_a_yes(command: str) -> bool:
    """Whether any part of a command line runs a playbook for real. Unsure counts as yes."""
    try:
        return any(real_run(part) for part in simple_commands(command))
    except ValueError:
        # A quote that never closes. It can't be read as a shell would, so a mention of a program is enough.
        return bool(MENTIONED.search(command))


def strings(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for inner in value.values():
            yield from strings(inner)
    elif isinstance(value, list):
        for inner in value:
            yield from strings(inner)


def command_lines(tool_input: Any) -> list[str]:
    """The text a tool would run. Tools name it differently, so an unknown shape gives every string it holds."""
    if not isinstance(tool_input, dict):
        return []
    named = [tool_input[key] for key in ("command", "input") if isinstance(tool_input.get(key), str)]
    return named or list(strings(tool_input))


def ask(reason: str) -> None:
    answer = {"hookEventName": "PreToolUse", "permissionDecision": "ask", "permissionDecisionReason": reason}
    print(json.dumps({"hookSpecificOutput": answer}))


def main() -> int:
    try:
        lines = command_lines(json.load(sys.stdin)["tool_input"])
        if not lines:
            ask(UNREADABLE)
        elif any(needs_a_yes(line) for line in lines):
            ask(REAL_RUN)
    except Exception:  # anything going wrong here must end in a question, never in silence
        ask(UNREADABLE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
