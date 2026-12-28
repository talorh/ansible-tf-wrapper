"""The tool that copies stacks in: where a copied README's links point, and how a tfvars file becomes YAML."""

from __future__ import annotations

from pathlib import Path

import pytest
from stack_docs import example_values
from sync_stacks import REPOSITORY, rewrite_links

COMMIT = "0" * 40
NAMES = {"dns", "zone"}


@pytest.mark.parametrize(
    ("link", "expected"),
    [
        ("[zone](../zone/README.md)", "[zone](../zone/README.md)"),
        ("[run it](../README.md#run-one)", "[run it](../../docs/getting-started.md#run-a-stack)"),
        ("[all](../README.md)", f"[all]({REPOSITORY}/blob/{COMMIT}/examples/README.md)"),
        ("[state](../../docs/02-state.md#in-r2)", f"[state]({REPOSITORY}/blob/{COMMIT}/docs/02-state.md#in-r2)"),
        ("[gone](../removed/README.md)", f"[gone]({REPOSITORY}/blob/{COMMIT}/examples/removed/README.md)"),
        ("[docs](https://developers.cloudflare.com/dns/)", "[docs](https://developers.cloudflare.com/dns/)"),
    ],
)
def test_a_copied_readme_links_to_what_exists_here_or_to_upstream(link: str, expected: str) -> None:
    assert rewrite_links(link, "dns", COMMIT, NAMES) == expected


def test_a_tfvars_file_is_read_as_the_values_it_sets(tmp_path: Path) -> None:
    example = tmp_path / "terraform.tfvars.example"
    example.write_text(
        'zone_id = "11111111111111111111111111111111"\n'
        "records = {\n"
        '  www = { name = "www.example.com", proxied = true, ttl = 1 }\n'
        "}\n"
        'modes = ["on", "off"]\n',
        encoding="utf-8",
    )

    assert example_values(example) == {
        "modes": ["on", "off"],
        "records": {"www": {"name": "www.example.com", "proxied": True, "ttl": 1}},
        "zone_id": "11111111111111111111111111111111",
    }
