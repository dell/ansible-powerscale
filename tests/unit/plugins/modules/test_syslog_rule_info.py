# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for syslog_rule_info module on PowerScale"""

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

from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.powerscale_unit_base import (
    PowerScaleUnitBase,
)

basic.AnsibleModule = MagicMock()

from ansible_collections.dellemc.powerscale.plugins.modules import syslog_rule_info
from ansible_collections.dellemc.powerscale.plugins.modules.syslog_rule_info import (
    SyslogRuleInfo,
    SyslogRuleInfoHandler,
)
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell.shared_library.syslog import (
    SyslogVersionError,
)
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_syslog_rule_api import (
    MockSyslogRuleApi,
)
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_syslog_server_api import (
    MockSyslogServerApi,
)

SYSLOG_RULE_INFO_COMMON_ARGS = {
    "onefs_host": "**.***.**.***",
    "port_no": "8080",
    "api_user": "admin",
    "api_password": "***",
    "verify_ssl": False,
    "name": None,
    "server_name": None,
}


class TestSyslogRuleInfo(PowerScaleUnitBase):
    """syslog_rule_info module tests"""

    @pytest.fixture
    def module_object(self):
        return SyslogRuleInfo

    def _get_args(self, overrides=None):
        args = copy.deepcopy(SYSLOG_RULE_INFO_COMMON_ARGS)
        if overrides:
            args.update(overrides)
        return args

    def test_list_all_rules_with_qualifiers(self, powerscale_module_mock):
        """`list_rules()` returns plain rule-name strings -- confirmed
        against a live OneFS 9.15.0.0 cluster."""
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        rule_names = copy.deepcopy(MockSyslogRuleApi.RULES_LIST_RESPONSE["rules"])
        full_rules_by_name = {
            MockSyslogRuleApi.RULE_TO_SERVER["rule_name"]: MockSyslogRuleApi.RULE_TO_SERVER,
            MockSyslogRuleApi.RULE_TO_FILE["rule_name"]: MockSyslogRuleApi.RULE_TO_FILE,
        }
        powerscale_module_mock.syslog_api.list_rules = MagicMock(return_value=rule_names)
        powerscale_module_mock.syslog_api.get_rule = MagicMock(
            side_effect=lambda name: copy.deepcopy(full_rules_by_name[name]))

        SyslogRuleInfoHandler().handle(powerscale_module_mock)

        details = powerscale_module_mock.module.exit_json.call_args[1]["syslog_rule_details"]
        assert len(details) == 2
        rule2 = next(d for d in details if d["name"] == "rule2")
        assert rule2["selectors"][0]["qualifier"] == "equal_to"
        assert rule2["tag"] == "auth-events"

    def test_retrieve_one_rule_by_name(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"name": "rule1"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.get_rule = MagicMock(
            return_value=copy.deepcopy(MockSyslogRuleApi.RULE_TO_SERVER))

        SyslogRuleInfoHandler().handle(powerscale_module_mock)

        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert len(result["syslog_rule_details"]) == 1
        assert result["syslog_rule_details"][0]["name"] == "rule1"

    def test_rules_for_one_server(self, powerscale_module_mock):
        server = copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK_WITH_RULES)
        powerscale_module_mock.module.params = self._get_args({"server_name": "splunk"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=server)
        rule_a = {"rule_name": "rule_a", "destination": "splunk",
                  "rule_definition": {"selector": [{"facility": "*", "severity": "error"}]}}
        rule_b = {"rule_name": "rule_b", "destination": "splunk",
                  "rule_definition": {"selector": [{"facility": "auth", "severity": "warning"}]}}
        powerscale_module_mock.syslog_api.get_rule = MagicMock(
            side_effect=lambda name: {"rule_a": rule_a, "rule_b": rule_b}[name])

        SyslogRuleInfoHandler().handle(powerscale_module_mock)

        details = powerscale_module_mock.module.exit_json.call_args[1]["syslog_rule_details"]
        assert {d["name"] for d in details} == {"rule_a", "rule_b"}

    def test_unknown_rule_returns_empty_list_with_msg_no_fail(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"name": "missing"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        SyslogRuleInfoHandler().handle(powerscale_module_mock)

        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result["syslog_rule_details"] == []
        assert "missing" in result["msg"]
        powerscale_module_mock.module.fail_json.assert_not_called()

    @pytest.mark.parametrize("field", ["name", "server_name"])
    @pytest.mark.parametrize("bad_name", ["bad-name", "x/rules", "../../1/cluster/config", "a b", "x?y=1"])
    def test_invalid_name_fails_before_any_cluster_call(self, powerscale_module_mock, field, bad_name):
        powerscale_module_mock.module.params = self._get_args({field: bad_name})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)

        with pytest.raises(SystemExit):
            SyslogRuleInfoHandler().handle(powerscale_module_mock)

        powerscale_module_mock.module.fail_json.assert_called_once()
        msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert f"{field} must match the pattern" in msg
        powerscale_module_mock.module.exit_json.assert_not_called()
        powerscale_module_mock.syslog_api.assert_onefs_915_or_later.assert_not_called()
        powerscale_module_mock.syslog_api.get_rule.assert_not_called()
        powerscale_module_mock.syslog_api.get_server.assert_not_called()

    def test_names_listed_by_the_platform_are_not_validated(self, powerscale_module_mock):
        """Names the platform returns in the list go straight to get_rule."""
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.list_rules = MagicMock(return_value=["odd-rule"])
        powerscale_module_mock.syslog_api.get_rule = MagicMock(
            return_value={"rule_name": "odd-rule", "destination": "splunk",
                          "rule_definition": {"selector": [{"facility": "*", "severity": "error"}]}})

        SyslogRuleInfoHandler().handle(powerscale_module_mock)

        powerscale_module_mock.syslog_api.get_rule.assert_called_once_with("odd-rule")
        powerscale_module_mock.module.fail_json.assert_not_called()

    def test_unknown_server_returns_empty_list_with_msg_no_fail(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"server_name": "missing"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=None)

        SyslogRuleInfoHandler().handle(powerscale_module_mock)

        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result["syslog_rule_details"] == []
        assert "missing" in result["msg"]
        powerscale_module_mock.module.fail_json.assert_not_called()

    def test_no_rules_configured_returns_empty_list(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.list_rules = MagicMock(return_value=[])

        SyslogRuleInfoHandler().handle(powerscale_module_mock)

        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result["syslog_rule_details"] == []

    def test_version_gate_failure_fails_the_module(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.assert_onefs_915_or_later = MagicMock(
            side_effect=SyslogVersionError("OneFS 9.15 or later is required"))

        with pytest.raises(SystemExit):
            SyslogRuleInfoHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "9.15" in error_msg

    def test_name_and_server_name_are_mutually_exclusive(self, mocker):
        """Regression test for a coverage gap: `name` and `server_name` must
        be declared mutually exclusive in the argument spec so Ansible
        itself rejects supplying both, before the module body ever runs."""
        mock_ansible_module_cls = mocker.patch.object(
            syslog_rule_info, "AnsibleModule")
        SyslogRuleInfo()
        kwargs = mock_ansible_module_cls.call_args.kwargs
        assert kwargs.get("mutually_exclusive") == [("name", "server_name")]

    def test_main_invokes_handler(self, mocker):
        mock_instance = MagicMock()
        mocker.patch.object(
            syslog_rule_info, "SyslogRuleInfo", return_value=mock_instance)
        mock_handler = MagicMock()
        mocker.patch.object(
            syslog_rule_info, "SyslogRuleInfoHandler", return_value=mock_handler)

        syslog_rule_info.main()

        mock_handler.handle.assert_called_once_with(mock_instance)
