# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Cross-module, end-to-end idempotency and check/diff-mode parity tests for
the syslog_server / syslog_server_info / syslog_rule / syslog_rule_info
modules (Story-22840-part4, AC-010, AC-013, AC-018).

This simulates the ER's UC-1 ServiceNow-style scenario -- one syslog server
and three routing rules at distinct severities -- end to end across all four
modules together, against an in-memory fake of the OneFS PAPI surface. A real
multi-node/live-cluster run is out of scope for this environment (see
Part 4's plan.md Notes); this test is the automated substitute that exercises
the same module code paths that an `ansible-playbook` run of
`playbooks/modules/syslog_server.yml` + `syslog_rule.yml` would exercise.
"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import copy
import pytest
from mock.mock import MagicMock

# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock import (
    utils,
)
from ansible.module_utils import basic

basic.AnsibleModule = MagicMock()

from ansible_collections.dellemc.powerscale.plugins.modules.syslog_server import (
    SyslogServerHandler,
)
from ansible_collections.dellemc.powerscale.plugins.modules.syslog_rule import (
    SyslogRuleHandler,
)


class FakeSyslogApi:
    """An in-memory stand-in for `SyslogApi` that actually mutates state,
    so that create/re-run/check-mode sequences can be verified end to end
    without a live cluster."""

    def __init__(self):
        self.servers = {}
        self.rules = {}

    def assert_onefs_915_or_later(self):
        return None

    # -- Servers ---------------------------------------------------------

    def list_servers(self):
        """The real collection endpoint returns plain server-name strings,
        not full objects -- confirmed against a live OneFS 9.15.0.0
        cluster."""
        return list(self.servers.keys())

    def get_server(self, name):
        if name not in self.servers:
            return None
        return self._server_view(name)

    def create_server(self, body):
        self.servers[body["name"]] = {
            "host": body["host"], "port": body.get("port"), "rules": [],
        }
        return {}

    def delete_server(self, name):
        self.servers.pop(name, None)
        return {}

    def delete_server_rules(self, name):
        for rule_name in list(self.servers.get(name, {}).get("rules", [])):
            self.rules.pop(rule_name, None)
        if name in self.servers:
            self.servers[name]["rules"] = []
        return {}

    def _server_view(self, name):
        data = self.servers[name]
        view = {"name": name, "host": data["host"], "rules": list(data["rules"])}
        if data.get("port") is not None:
            view["port"] = data["port"]
        return view

    # -- Rules -------------------------------------------------------------

    def list_rules(self):
        """The real collection endpoint returns plain rule-name strings,
        not full objects -- confirmed against a live OneFS 9.15.0.0
        cluster."""
        return list(self.rules.keys())

    def get_rule(self, name):
        if name not in self.rules:
            return None
        return self._rule_view(name)

    def create_rule(self, body):
        """`body` is the platform's nested wire format produced by
        `syslog_rule.py`'s `_rule_body()`/`_restore_body()`:
        ``{"rule_name", "destination", "rule_definition": {"selector",
        "tag"}}`` -- confirmed against a live OneFS 9.15.0.0 cluster."""
        name = body["rule_name"]
        definition = body.get("rule_definition", {})
        self.rules[name] = {
            "selector": definition.get("selector"),
            "tag": definition.get("tag"),
            "destination": body["destination"],
        }
        destination = body["destination"]
        if destination in self.servers and \
                name not in self.servers[destination]["rules"]:
            self.servers[destination]["rules"].append(name)
        return {}

    def delete_rule(self, name):
        rule = self.rules.pop(name, None)
        if rule:
            destination = rule["destination"]
            if destination in self.servers:
                rules = self.servers[destination]["rules"]
                if name in rules:
                    rules.remove(name)
        return {}

    def _rule_view(self, name):
        data = self.rules[name]
        return {
            "rule_name": name,
            "destination": data["destination"],
            "rule_definition": {
                "selector": data["selector"],
                "tag": data["tag"],
            },
        }


def _make_module(params, check_mode=False, diff=False):
    module = MagicMock()
    module.params = copy.deepcopy(params)
    module.check_mode = check_mode
    module._diff = diff
    module.fail_json = MagicMock(side_effect=SystemExit)
    return module


def _server_obj(api, params, **module_kwargs):
    obj = MagicMock()
    obj.module = _make_module(params, **module_kwargs)
    obj.syslog_api = api
    obj.result = {"changed": False, "syslog_server_details": {}}
    obj.fail_with_exception = MagicMock(
        side_effect=lambda exc, context: obj.module.fail_json(msg=f"{context}: {exc}"))
    return obj


def _rule_obj(api, params, **module_kwargs):
    obj = MagicMock()
    obj.module = _make_module(params, **module_kwargs)
    obj.syslog_api = api
    obj.result = {"changed": False, "syslog_rule_details": {}}
    obj.fail_with_exception = MagicMock(
        side_effect=lambda exc, context: obj.module.fail_json(msg=f"{context}: {exc}"))
    return obj


SERVER_PARAMS = {
    "name": "splunk", "host": "192.0.2.1", "port": 514,
    "remove_rules": False, "state": "present",
}

RULE_PARAMS = [
    {"name": "rule_err", "selectors": [{"facility": "*", "severity": "error"}],
     "tag": None, "destination": "splunk", "state": "present"},
    {"name": "rule_warn", "selectors": [{"facility": "*", "severity": "warning"}],
     "tag": None, "destination": "splunk", "state": "present"},
    {"name": "rule_crit", "selectors": [{"facility": "*", "severity": "crit"}],
     "tag": None, "destination": "splunk", "state": "present"},
]


class TestCrossModuleUC1EndToEnd:
    """AC-018: UC-1 completes from one playbook (server + three rules at
    distinct severities); a second run reports zero changed tasks."""

    def _apply_uc1(self, api):
        changed_flags = []

        server_obj = _server_obj(api, SERVER_PARAMS)
        SyslogServerHandler().handle(server_obj)
        changed_flags.append(server_obj.module.exit_json.call_args[1]["changed"])

        for rule_params in RULE_PARAMS:
            rule_obj = _rule_obj(api, rule_params)
            SyslogRuleHandler().handle(rule_obj)
            changed_flags.append(rule_obj.module.exit_json.call_args[1]["changed"])

        return changed_flags

    def test_first_run_reports_all_four_changed(self):
        api = FakeSyslogApi()
        changed_flags = self._apply_uc1(api)
        assert changed_flags == [True, True, True, True]
        assert set(api.servers.keys()) == {"splunk"}
        assert set(api.rules.keys()) == {"rule_err", "rule_warn", "rule_crit"}
        assert sorted(api.servers["splunk"]["rules"]) == \
            ["rule_crit", "rule_err", "rule_warn"]

    def test_rerun_is_a_noop_zero_changed(self):
        """AC-010 / AC-018: a second consecutive run with identical settings
        reports no change and does not modify the cluster."""
        api = FakeSyslogApi()
        self._apply_uc1(api)
        servers_before = copy.deepcopy(api.servers)
        rules_before = copy.deepcopy(api.rules)

        changed_flags = self._apply_uc1(api)

        assert changed_flags == [False, False, False, False]
        assert api.servers == servers_before
        assert api.rules == rules_before


class TestCrossModuleCheckModeParity:
    """AC-013: check mode with a pending change reports the change and shows
    before/after in the diff for both server and rule modules, leaving the
    cluster unchanged; with no pending change it reports none."""

    def test_check_mode_server_prediction_matches_real_run_on_empty_state(self):
        """The server task has no cross-task dependency, so its check-mode
        prediction against an empty cluster matches a real run exactly."""
        check_api = FakeSyslogApi()
        server_obj = _server_obj(check_api, SERVER_PARAMS, check_mode=True, diff=True)
        SyslogServerHandler().handle(server_obj)
        check_changed = server_obj.module.exit_json.call_args[1]["changed"]
        server_diff = server_obj.module.exit_json.call_args[1]["diff"]

        assert check_api.servers == {}  # check mode made no real change
        assert server_diff["before"] == {}
        assert server_diff["after"]["name"] == "splunk"

        real_api = FakeSyslogApi()
        server_obj = _server_obj(real_api, SERVER_PARAMS)
        SyslogServerHandler().handle(server_obj)
        real_changed = server_obj.module.exit_json.call_args[1]["changed"]

        assert check_changed is True
        assert real_changed is True

    def test_check_mode_rule_prediction_matches_real_run_once_server_exists(self):
        """Once the destination server is real (materialized by a prior real
        run, as a UC-1 playbook's first task would do), a check-mode preview
        of each rule task predicts exactly what a real run of that same task
        would do."""
        api = FakeSyslogApi()
        server_obj = _server_obj(api, SERVER_PARAMS)
        SyslogServerHandler().handle(server_obj)

        for rule_params in RULE_PARAMS:
            check_rule_obj = _rule_obj(api, rule_params, check_mode=True, diff=True)
            SyslogRuleHandler().handle(check_rule_obj)
            check_changed = check_rule_obj.module.exit_json.call_args[1]["changed"]
            check_diff = check_rule_obj.module.exit_json.call_args[1]["diff"]
            assert check_changed is True
            assert check_diff["before"] == {}
            assert check_diff["after"]["name"] == rule_params["name"]
            assert rule_params["name"] not in api.rules  # still untouched

            real_rule_obj = _rule_obj(api, rule_params)
            SyslogRuleHandler().handle(real_rule_obj)
            real_changed = real_rule_obj.module.exit_json.call_args[1]["changed"]
            assert real_changed is True

    def test_check_mode_against_fully_unapplied_dependency_fails_like_a_real_run_would(self):
        """Documents an inherent (not a defect) cross-task check-mode
        limitation: when a whole interdependent sequence is previewed in a
        single check-mode pass starting from an empty cluster, a rule task
        correctly fails its destination-existence check, because the
        preceding server task's check-mode preview never actually created
        the server -- exactly as a real `ansible-playbook --check` run
        against a live, still-empty cluster would also observe. A real
        (non-check) run of the same sequence does not hit this, because each
        task's change is actually applied before the next task runs (see
        `test_first_run_reports_all_four_changed`)."""
        check_api = FakeSyslogApi()
        server_obj = _server_obj(check_api, SERVER_PARAMS, check_mode=True, diff=True)
        SyslogServerHandler().handle(server_obj)
        assert server_obj.module.exit_json.call_args[1]["changed"] is True
        assert check_api.servers == {}  # the server was never actually created

        rule_obj = _rule_obj(check_api, RULE_PARAMS[0], check_mode=True, diff=True)
        with pytest.raises(SystemExit):
            SyslogRuleHandler().handle(rule_obj)
        error_msg = rule_obj.module.fail_json.call_args[1]["msg"]
        assert "splunk" in error_msg

    def test_check_mode_reports_no_change_when_already_applied(self):
        api = FakeSyslogApi()
        server_obj = _server_obj(api, SERVER_PARAMS)
        SyslogServerHandler().handle(server_obj)
        for rule_params in RULE_PARAMS:
            rule_obj = _rule_obj(api, rule_params)
            SyslogRuleHandler().handle(rule_obj)

        servers_before = copy.deepcopy(api.servers)
        rules_before = copy.deepcopy(api.rules)

        server_obj = _server_obj(api, SERVER_PARAMS, check_mode=True, diff=True)
        SyslogServerHandler().handle(server_obj)
        assert server_obj.module.exit_json.call_args[1]["changed"] is False
        assert "diff" not in server_obj.module.exit_json.call_args[1]

        for rule_params in RULE_PARAMS:
            rule_obj = _rule_obj(api, rule_params, check_mode=True, diff=True)
            SyslogRuleHandler().handle(rule_obj)
            assert rule_obj.module.exit_json.call_args[1]["changed"] is False

        assert api.servers == servers_before
        assert api.rules == rules_before
