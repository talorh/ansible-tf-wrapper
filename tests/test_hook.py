"""The hook that makes Claude Code ask before a playbook runs for real. It asks whenever it is unsure."""

from __future__ import annotations

import json
import subprocess
import sys

import pytest
from ask_before_real_run import needs_a_yes
from conftest import ROOT

REAL_RUNS = [
    "ansible-playbook site.yml",
    "ansible-playbook site.yml --limit example.com -v --diff",
    "cd /tmp/project && ansible-playbook site.yml",
    "ansible-playbook site.yml --check && ansible-playbook site.yml",
    "CLOUDFLARE_API_TOKEN=x .venv/bin/ansible-playbook own.yml",
    # Started by something else.
    "uv run --locked ansible-playbook site.yml",
    "uv run --env-file .env ansible-playbook site.yml",
    "uv run --project . ansible-playbook site.yml",
    "uvx --from ansible-core ansible-playbook site.yml",
    "sudo -u deploy ansible-playbook site.yml",
    "timeout -s KILL 600 ansible-playbook site.yml",
    "stdbuf -oL ansible-playbook site.yml",
    "eval ansible-playbook site.yml",
    "echo site.yml | xargs ansible-playbook",
    ".venv/bin/python .venv/bin/ansible-playbook site.yml",
    "python -m ansible playbook site.yml",
    'bash -c "cd project && ansible-playbook site.yml"',
    "op run -- ansible-playbook site.yml",
    "uv run --directory /x ansible-playbook site.yml",
    "xargs ansible-playbook < list",
    # As a quoted command line that another program runs.
    'script -qc "ansible-playbook site.yml" /dev/null',
    "tmux new-session -d 'ansible-playbook site.yml'",
    'flock /tmp/l -c "ansible-playbook site.yml"',
    'nix-shell --run "ansible-playbook site.yml"',
    # In a command substitution, which runs wherever it sits.
    'OUT="$(ansible-playbook site.yml 2>&1)"; echo "$OUT"',
    'echo "$(ansible-playbook site.yml)"',
    'echo "`ansible-playbook site.yml`"',
    'if [ -n "$(ansible-playbook site.yml | grep failed)" ]; then echo bad; fi',
    'git commit -m "$(ansible-playbook site.yml)"',
    # Inside a shell construct.
    "if true; then ansible-playbook site.yml; fi",
    'for z in a b; do ansible-playbook site.yml --limit "$z"; done',
    "if ansible-playbook site.yml --check; then ansible-playbook site.yml; fi",
    'OUT=$(ansible-playbook site.yml 2>&1); echo "$OUT"',
    "echo `ansible-playbook site.yml`",
    "(ansible-playbook site.yml)",
    "{ ansible-playbook site.yml; }",
    "! ansible-playbook site.yml",
    "sleep 5 & ansible-playbook site.yml",
    "ansible-playbook site.yml --check > plan.txt & ansible-playbook site.yml",
    "make lint\nansible-playbook site.yml",
    # Words that look like --check and aren't.
    "ansible-playbook site.yml --limit example.com  # real run, --check passed above",
    "ansible-playbook site.yml # no -C this time",
    "echo a#b; ansible-playbook site.yml",
    "ansible-playbook site.yml -e 'note=ran --check first; now for real'",
    'ansible-playbook site.yml -e "note=plan from --check looked right | go"',
    "ansible-playbook site.yml -e note=--check",
    "ansible-playbook site.yml -e '--check'",
    # For ansible-pull, -C names a branch.
    "ansible-pull -U https://example.com/repo.git -C main site.yml",
    "ansible-playbook site.yml -lCloudflare",
    "ansible-playbook site.yml -tCDN",
    "ansible-playbook site.yml -uCI",
    "ansible-playbook site.yml --tags -C",
    "ansible-playbook site.yml --tags --check",
    "sudo -C 3 ansible-playbook site.yml",
    "ansible-playbook site.yml -e 'never closed --check",
    # Other ways to run a playbook or the role.
    "ansible-navigator run site.yml",
    "ansible-pull -U https://example.com/repo.git site.yml",
    "ansible-runner run . -p site.yml",
    "ansible example.com -m include_role -a name=terraform_oneshot",
    "ansible example.com -m ansible.builtin.import_role -a name=terraform_oneshot",
]

LEFT_ALONE = [
    "ansible-playbook site.yml --check",
    "ansible-playbook site.yml --limit example.com --check --diff",
    "ansible-playbook site.yml --diff --check",
    "ansible-playbook site.yml -C",
    "ansible-playbook site.yml -vC",
    "ansible-playbook site.yml \\\n  --limit example.com \\\n  --check",
    "ansible-playbook site.yml -e 'a=1;b=2' --check",
    "ansible-playbook --syntax-check site.yml",
    "ansible-playbook site.yml --list-hosts",
    "ansible-playbook --version",
    'bash -c "ansible-playbook site.yml --check"',
    "ansible-navigator run site.yml --check",
    "ansible-navigator doc cloud.terraform.terraform",
    "ansible example.com -m include_role -a name=terraform_oneshot --check",
    "ansible example.com -m ansible.builtin.ping",
    "ansible-inventory --graph",
    "make check",
    "grep -rn ansible-playbook docs; ls",
    "which ansible-playbook",
    "git commit -m 'Run ansible-playbook site.yml in the docs'",
    "gh pr create --title Docs --body 'Run ansible-playbook site.yml --limit example.com'",
    'echo "run ansible-playbook site.yml next"',
    "ansible-pull -U https://example.com/repo.git --check site.yml",
]


@pytest.mark.parametrize("command", REAL_RUNS)
def test_a_real_run_needs_a_yes(command: str) -> None:
    assert needs_a_yes(command)


@pytest.mark.parametrize("command", LEFT_ALONE)
def test_a_check_and_anything_else_is_left_alone(command: str) -> None:
    assert not needs_a_yes(command)


def decision(payload: str) -> str:
    """What the hook answers for one payload: "ask", or nothing."""
    program = str(ROOT / "tools" / "ask_before_real_run.py")
    done = subprocess.run(
        [sys.executable, program], input=payload, capture_output=True, encoding="utf-8", check=True, timeout=30
    )
    return str(json.loads(done.stdout)["hookSpecificOutput"]["permissionDecision"]) if done.stdout else ""


def test_the_hook_asks_about_a_real_run_and_says_nothing_about_a_check() -> None:
    real = {"tool_name": "Bash", "tool_input": {"command": "ansible-playbook site.yml", "description": "Run it"}}
    check = {"tool_name": "Bash", "tool_input": {"command": "ansible-playbook site.yml --check"}}

    assert decision(json.dumps(real)) == "ask"
    assert decision(json.dumps(check)) == ""


def test_the_hook_reads_a_command_whatever_the_tool_calls_it() -> None:
    typed = {"tool_name": "interact_with_process", "tool_input": {"pid": 1, "input": "ansible-playbook site.yml"}}
    other = {"tool_name": "start", "tool_input": {"argv": {"line": "ansible-playbook site.yml"}}}
    harmless = {"tool_name": "start", "tool_input": {"argv": {"line": "make check"}}}

    assert decision(json.dumps(typed)) == "ask"
    assert decision(json.dumps(other)) == "ask"
    assert decision(json.dumps(harmless)) == ""


@pytest.mark.parametrize("payload", ["not json", "{}", '{"tool_input": null}', '{"tool_input": {"timeout": 5}}'])
def test_the_hook_asks_when_it_cannot_read_the_command(payload: str) -> None:
    assert decision(payload) == "ask"
