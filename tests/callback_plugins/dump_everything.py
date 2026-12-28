"""A callback plugin for the tests. It writes down everything Ansible hands a callback plugin.

What reaches the screen is only part of what a run gives away. Ansible Automation Platform and other callback plugins
store each task's result and what each loop ran over, so a secret there is a leak even when the screen is clean.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from ansible.plugins.callback import CallbackBase


class CallbackModule(CallbackBase):
    CALLBACK_VERSION = 2.0
    CALLBACK_TYPE = "notification"
    CALLBACK_NAME = "dump_everything"
    CALLBACK_NEEDS_ENABLED = True

    def _write(self, kind, data):
        with Path(os.environ["DUMP_EVERYTHING_TO"]).open("a", encoding="utf-8") as events:
            events.write(json.dumps({"kind": kind, "data": data}, default=str) + "\n")

    def _result(self, kind, result):
        self._write(kind, getattr(result, "result", None) or result._result)

    def v2_runner_on_ok(self, result):
        self._result("ok", result)

    def v2_runner_on_failed(self, result, ignore_errors=False):
        self._result("failed", result)

    def v2_runner_on_skipped(self, result):
        self._result("skipped", result)

    def v2_runner_item_on_ok(self, result):
        self._result("item ok", result)

    def v2_runner_item_on_failed(self, result):
        self._result("item failed", result)

    def v2_runner_item_on_skipped(self, result):
        self._result("item skipped", result)

    def v2_playbook_on_include(self, included_file):
        self._write("include", {"vars": included_file._vars, "args": included_file._args})
