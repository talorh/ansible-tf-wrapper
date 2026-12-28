"""The role's filters: which files of a stack are copied, and what is read from Terraform's output."""

from __future__ import annotations

import pytest
from terraform_oneshot import (
    created,
    declared_variables,
    keeps_state,
    plan_counts,
    resource_lines,
    stack_files,
    without_variables,
)

STACK = [
    "terraform.tf", "providers.tf", "variables.tf", "records.tf", "settings.tf", "outputs.tf", ".terraform.lock.hcl",
    "src/worker.js", "README.md", "terraform.tfvars.example", "tests/plan.tftest.hcl",
]  # fmt: skip


def test_every_terraform_file_is_copied_when_none_are_named() -> None:
    assert stack_files(STACK) == [
        ".terraform.lock.hcl", "outputs.tf", "providers.tf", "records.tf", "settings.tf", "src/worker.js",
        "terraform.tf", "variables.tf",
    ]  # fmt: skip


def test_naming_files_keeps_those_and_what_every_stack_needs() -> None:
    assert stack_files(STACK, ["records.tf"]) == [
        ".terraform.lock.hcl", "providers.tf", "records.tf", "src/worker.js", "terraform.tf", "variables.tf",
    ]  # fmt: skip


@pytest.mark.parametrize(
    "left_by_hand",
    [
        "terraform.tfstate", "terraform.tfstate.backup", "terraform.tfstate.1700000000.backup", "saved.tfplan",
        "terraform.tfvars", "secrets.auto.tfvars", "terraform.tfvars.json", ".terraform/terraform.tfstate",
        ".terraform/providers/registry.terraform.io/x", ".terraform.tfstate.lock.info", "crash.log",
    ],
)  # fmt: skip
def test_what_a_run_by_hand_leaves_in_a_stack_is_never_copied(left_by_hand: str) -> None:
    assert stack_files(["terraform.tf", left_by_hand]) == ["terraform.tf"]


def test_variables_are_found_in_every_file_given() -> None:
    files = [
        'variable "zone_id" {\n  type = string\n}\n',
        '# variable "old" {}\nvariable "records" {}\n  variable "indented" {}',
    ]

    assert declared_variables(files) == ["indented", "records", "zone_id"]


@pytest.mark.parametrize(
    ("text", "kept"),
    [
        ('terraform {\n  backend "s3" {\n    key = "state"\n  }\n}\n', True),
        ('terraform {\n  cloud {\n    organization = "example"\n  }\n}\n', True),
        ('terraform {\n  required_version = ">= 1.11"\n}\n', False),
        ('# backend "s3" {\nresource "cloudflare_r2_bucket" "backend" {\n  name = "cloud"\n}\n', False),
    ],
)
def test_a_stack_that_keeps_state_somewhere_is_spotted(text: str, kept: bool) -> None:
    assert keeps_state(["", text]) is kept


@pytest.mark.parametrize(
    ("stdout", "counts"),
    [
        ("Plan: 2 to add, 0 to change, 0 to destroy.", {"imported": 0, "add": 2, "change": 0, "destroy": 0}),
        (
            "x\nPlan: 1 to import, 3 to add, 4 to change, 5 to destroy.\n",
            {"imported": 1, "add": 3, "change": 4, "destroy": 5},
        ),
        (
            "No changes. Your infrastructure matches the configuration.",
            {"imported": 0, "add": 0, "change": 0, "destroy": 0},
        ),
        ("", {"imported": 0, "add": 0, "change": 0, "destroy": 0}),
    ],
)
def test_a_plan_is_counted_from_its_summary_line(stdout: str, counts: dict[str, int]) -> None:
    assert plan_counts(stdout) == counts


def shown() -> dict[str, object]:
    """What `terraform show -json` gives for a state with a module, a half-made resource and two outputs."""
    return {
        "values": {
            "outputs": {
                "ds_record": {"sensitive": False, "value": "example.com. 3600 IN DS 2371 13 2 abc"},
                "tunnel_token": {"sensitive": True, "value": "not-a-real-token"},
            },
            "root_module": {
                "resources": [
                    {
                        "address": 'cloudflare_dns_record.this["www"]',
                        "mode": "managed",
                        "type": "cloudflare_dns_record",
                        "values": {"id": "abc"},
                    },
                    {
                        "address": "data.cloudflare_zone.this",
                        "mode": "data",
                        "type": "cloudflare_zone",
                        "values": {"id": "zzz"},
                    },
                    {
                        "address": "cloudflare_ruleset.waf",
                        "mode": "managed",
                        "type": "cloudflare_ruleset",
                        "values": {"id": "def"},
                        "tainted": True,
                    },
                ],
                "child_modules": [
                    {
                        "resources": [
                            {
                                "address": "module.zone.cloudflare_zone_setting.tls",
                                "mode": "managed",
                                "type": "cloudflare_zone_setting",
                                "values": {},
                            }
                        ]
                    }
                ],
            },
        }
    }


def test_created_lists_managed_resources_from_every_module() -> None:
    assert created(shown())["resources"] == [
        {
            "address": 'cloudflare_dns_record.this["www"]',
            "type": "cloudflare_dns_record",
            "id": "abc",
            "tainted": False,
        },
        {"address": "cloudflare_ruleset.waf", "type": "cloudflare_ruleset", "id": "def", "tainted": True},
        {
            "address": "module.zone.cloudflare_zone_setting.tls",
            "type": "cloudflare_zone_setting",
            "id": None,
            "tainted": False,
        },
    ]


def test_sensitive_outputs_are_kept_apart_from_the_ones_that_get_printed() -> None:
    result = created(shown())

    assert result["outputs"] == {"ds_record": "example.com. 3600 IN DS 2371 13 2 abc"}
    assert result["sensitive_outputs"] == {"tunnel_token": "not-a-real-token"}


def test_an_empty_state_has_created_nothing() -> None:
    assert created({}) == {"resources": [], "outputs": {}, "sensitive_outputs": {}}


def test_each_resource_gets_a_line_a_person_can_act_on() -> None:
    assert resource_lines(created(shown())["resources"]) == [
        'cloudflare_dns_record.this["www"] id=abc',
        "cloudflare_ruleset.waf id=def (created, then failed part-way)",
        "module.zone.cloudflare_zone_setting.tls",
    ]


def test_a_loop_over_the_stacks_is_given_no_variables_to_print() -> None:
    stacks: list[dict[str, object]] = [
        {"name": "dns", "files": ["records.tf"], "variables": {"tsig_secret": "not-real"}},
        {"name": "waf", "variables": {}},
    ]

    assert without_variables(stacks) == [
        {"name": "dns", "files": ["records.tf"], "blank": []},
        {"name": "waf", "files": [], "blank": []},
    ]


def test_a_key_left_with_nothing_in_it_is_reported_and_not_read_as_everything() -> None:
    stacks: list[dict[str, object]] = [{"name": "dns", "files": None, "variables": None}, {"name": "waf", "files": []}]

    assert [stack["blank"] for stack in without_variables(stacks)] == [["files", "variables"], ["files"]]
