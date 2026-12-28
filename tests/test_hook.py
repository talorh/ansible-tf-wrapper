"""The hook that makes Claude Code ask before a playbook runs for real."""

from __future__ import annotations

import json
import subprocess
import sys

import pytest
from ask_before_real_run import needs_a_yes
from conftest import ROOT


@pytest.mark.parametrize(
    "command",
    [
        "ansible-playbook site.yml",
        "ansible-playbook site.yml --limit example.com",
        "ansible-playbook site.yml --limit example.com -v --diff",
        "cd /tmp/project && ansible-playbook site.yml",
        "ansible-playbook site.yml --check && ansible-playbook site.yml",
        "CLOUDFLARE_API_TOKEN=x .venv/bin/ansible-playbook own.yml",
        "uv run --locked ansible-playbook site.yml",
        "ansible-navigator run site.yml",
        "timeout 600 ansible-playbook site.yml",
        'bash -c "cd project && ansible-playbook site.yml"',
    ],
)
def test_a_real_run_needs_a_yes(command: str) -> None:
    assert needs_a_yes(command)


@pytest.mark.parametrize(
    "command",
    [
        "ansible-playbook site.yml --check",
        "ansible-playbook site.yml --limit example.com --check --diff",
        "ansible-playbook site.yml -C",
        "ansible-playbook site.yml -vC",
        "ansible-playbook --syntax-check site.yml",
        "ansible-playbook site.yml --list-hosts",
        "ansible-playbook --version",
        "make check",
        "ansible-inventory --graph",
        "grep -rn ansible-playbook docs; ls",
        "git commit -m 'Run ansible-playbook site.yml in the docs'",
        'bash -c "ansible-playbook site.yml --check"',
    ],
)
def test_a_check_and_anything_else_is_left_alone(command: str) -> None:
    assert not needs_a_yes(command)


def answer(payload: str) -> str:
    program = str(ROOT / "tools" / "ask_before_real_run.py")
    done = subprocess.run(
        [sys.executable, program], input=payload, capture_output=True, encoding="utf-8", check=True, timeout=30
    )
    return done.stdout


def test_the_hook_answers_ask_for_a_real_run_and_nothing_for_a_check() -> None:
    real = json.dumps({"tool_name": "Bash", "tool_input": {"command": "ansible-playbook site.yml"}})
    check = json.dumps({"tool_name": "Bash", "tool_input": {"command": "ansible-playbook site.yml --check"}})

    assert json.loads(answer(real))["hookSpecificOutput"]["permissionDecision"] == "ask"
    assert answer(check) == ""
    assert answer("not json") == "", "a payload it can't read is left to the usual rules"
