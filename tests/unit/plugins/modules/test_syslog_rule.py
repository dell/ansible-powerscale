# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for syslog_rule module on PowerScale"""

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

from ansible_collections.dellemc.powerscale.plugins.modules import syslog_rule
from ansible_collections.dellemc.powerscale.plugins.modules.syslog_rule import (
    SyslogRule,
    SyslogRuleHandler,
)
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell.shared_library.syslog import (
    SyslogApiError,
    SyslogVersionError,
)
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_syslog_rule_api import (
    MockSyslogRuleApi,
)
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_syslog_server_api import (
    MockSyslogServerApi,
)

SYSLOG_RULE_COMMON_ARGS = {
    "onefs_host": "**.***.**.***",
    "port_no": "8080",
    "api_user": "admin",
    "api_password": "***",
    "verify_ssl": False,
    "name": "rule1",
    "selectors": [{"facility": "*", "severity": "error"}],
    "tag": None,
    "destination": "splunk",
    "state": "present",
}


class TestSyslogRule(PowerScaleUnitBase):
    """syslog_rule module tests"""

    @pytest.fixture
    def module_object(self):
        return SyslogRule

    def _get_args(self, overrides=None):
        args = copy.deepcopy(SYSLOG_RULE_COMMON_ARGS)
        if overrides:
            args.update(overrides)
        return args

    def _api_mock(self, server_names=None):
        """`list_servers()` returns plain server-name strings -- confirmed
        against a live OneFS 9.15.0.0 cluster."""
        api = MagicMock(unsafe=True)
        api.list_servers = MagicMock(
            return_value=server_names if server_names is not None
            else [MockSyslogServerApi.SERVER_SPLUNK["name"]])
        return api

    # -- Phase 1: create and pre-change checks ---------------------------

    def test_create_rule_forward_to_server(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        SyslogRuleHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        powerscale_module_mock.syslog_api.create_rule.assert_called_once_with(
            {"rule_name": "rule1", "destination": "splunk",
             "rule_definition": {
                 "selector": [{"facility": "*", "severity": "error",
                              "qualifier": "equal_to"}]}})

    def test_ansible_auto_filled_null_qualifier_normalized_to_equal_to(self, powerscale_module_mock):
        """Regression test: Ansible auto-fills an unspecified `qualifier`
        suboption as `None` rather than omitting the key. Sending that
        literal `null` is rejected by the platform as an invalid enum
        value -- confirmed live against OneFS 9.15.0.0 -- so it must be
        normalized to `equal_to` before the PAPI call."""
        powerscale_module_mock.module.params = self._get_args({
            "selectors": [{"facility": "*", "severity": "error", "qualifier": None}],
        })
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        SyslogRuleHandler().handle(powerscale_module_mock)

        body = powerscale_module_mock.syslog_api.create_rule.call_args[0][0]
        assert body["rule_definition"]["selector"][0]["qualifier"] == "equal_to"

    def test_create_rule_to_file_with_wildcard_severity(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({
            "name": "rule2",
            "selectors": [{"facility": "*", "severity": "*"}],
            "destination": "/var/log/all.log",
        })
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        SyslogRuleHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        details = powerscale_module_mock.module.exit_json.call_args[1]["syslog_rule_details"]
        assert details["destination"] == "/var/log/all.log"

    def test_create_rule_with_tag_and_selectors(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({
            "selectors": [
                {"facility": "auth", "severity": "warning"},
                {"facility": "*", "severity": "error"},
                {"facility": "kern", "severity": "crit"},
            ],
            "tag": "my-tag",
        })
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        SyslogRuleHandler().handle(powerscale_module_mock)

        body = powerscale_module_mock.syslog_api.create_rule.call_args[0][0]
        assert len(body["rule_definition"]["selector"]) == 3
        assert body["rule_definition"]["tag"] == "my-tag"

    def test_valid_request_with_existing_server_destination_passes(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = self._api_mock(
            server_names=[MockSyslogServerApi.SERVER_SPLUNK["name"]])
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        SyslogRuleHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_destination_server_not_configured_fails_no_post(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"destination": "nosuchserver"})
        powerscale_module_mock.syslog_api = self._api_mock(server_names=[])
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        with pytest.raises(SystemExit):
            SyslogRuleHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "nosuchserver" in error_msg
        powerscale_module_mock.syslog_api.create_rule.assert_not_called()

    def test_destination_server_case_mismatch_fails(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"destination": "Splunk"})
        powerscale_module_mock.syslog_api = self._api_mock(
            server_names=[MockSyslogServerApi.SERVER_SPLUNK["name"]])  # name: "splunk"
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        with pytest.raises(SystemExit):
            SyslogRuleHandler().handle(powerscale_module_mock)

    def test_no_selector_fails_before_platform_call(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"selectors": []})
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        with pytest.raises(SystemExit):
            SyslogRuleHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "selector" in error_msg
        powerscale_module_mock.syslog_api.create_rule.assert_not_called()

    # -- Phase 2: idempotent re-run and replace-with-restore -------------

    def test_identical_request_is_idempotent(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(
            return_value=copy.deepcopy(MockSyslogRuleApi.RULE_TO_SERVER))

        SyslogRuleHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is False
        powerscale_module_mock.syslog_api.create_rule.assert_not_called()
        powerscale_module_mock.syslog_api.delete_rule.assert_not_called()

    def test_severity_alias_spelling_is_idempotent(self, powerscale_module_mock):
        existing = copy.deepcopy(MockSyslogRuleApi.RULE_TO_SERVER)
        existing["rule_definition"]["selector"] = [{"facility": "*", "severity": "err"}]
        powerscale_module_mock.module.params = self._get_args(
            {"selectors": [{"facility": "*", "severity": "error"}]})
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=existing)

        SyslogRuleHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is False

    def test_absent_rule_already_absent_is_idempotent(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"state": "absent"})
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        SyslogRuleHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is False
        powerscale_module_mock.syslog_api.delete_rule.assert_not_called()

    def test_replace_differing_rule_delete_then_post(self, powerscale_module_mock):
        existing = copy.deepcopy(MockSyslogRuleApi.RULE_TO_SERVER)
        powerscale_module_mock.module.params = self._get_args(
            {"selectors": [{"facility": "*", "severity": "crit"}]})
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=existing)

        SyslogRuleHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        powerscale_module_mock.syslog_api.delete_rule.assert_called_once_with("rule1")
        powerscale_module_mock.syslog_api.create_rule.assert_called_once()
        posted = powerscale_module_mock.syslog_api.create_rule.call_args[0][0]
        assert posted["rule_definition"]["selector"][0]["severity"] == "crit"

    def test_replace_post_fails_restores_original_and_fails(self, powerscale_module_mock):
        existing = copy.deepcopy(MockSyslogRuleApi.RULE_TO_SERVER)
        powerscale_module_mock.module.params = self._get_args(
            {"selectors": [{"facility": "*", "severity": "crit"}]})
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=existing)
        powerscale_module_mock.syslog_api.create_rule = MagicMock(
            side_effect=[SyslogApiError("Field is invalid", code="AEC_BAD_REQUEST"), {}])

        with pytest.raises(SystemExit):
            SyslogRuleHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.syslog_api.create_rule.call_count == 2
        restore_body = powerscale_module_mock.syslog_api.create_rule.call_args_list[1][0][0]
        assert restore_body["rule_definition"]["selector"] == \
            existing["rule_definition"]["selector"]
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "Field is invalid" in error_msg
        assert "restored" in error_msg

    def test_replace_and_restore_both_fail_reports_original_definition(self, powerscale_module_mock):
        existing = copy.deepcopy(MockSyslogRuleApi.RULE_TO_SERVER)
        powerscale_module_mock.module.params = self._get_args(
            {"selectors": [{"facility": "*", "severity": "crit"}]})
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=existing)
        powerscale_module_mock.syslog_api.create_rule = MagicMock(
            side_effect=[
                SyslogApiError("Field is invalid", code="AEC_BAD_REQUEST"),
                SyslogApiError("Internal server error", code="AEC_INTERNAL_ERROR"),
            ])

        with pytest.raises(SystemExit):
            SyslogRuleHandler().handle(powerscale_module_mock)

        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "rule1" in error_msg
        assert "splunk" in error_msg  # original destination present in message
        assert "Manual recovery" in error_msg

    # -- Phase 3: delete and check/diff mode ------------------------------

    def test_delete_existing_rule_only_that_rule(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"state": "absent"})
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(
            return_value=copy.deepcopy(MockSyslogRuleApi.RULE_TO_SERVER))

        SyslogRuleHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        powerscale_module_mock.syslog_api.delete_rule.assert_called_once_with("rule1")

    def test_delete_rule_platform_failure_reports_code_and_message(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"state": "absent"})
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(
            return_value=copy.deepcopy(MockSyslogRuleApi.RULE_TO_SERVER))
        powerscale_module_mock.syslog_api.delete_rule = MagicMock(
            side_effect=SyslogApiError("Internal server error",
                                       code="AEC_INTERNAL_ERROR"))

        with pytest.raises(SystemExit):
            SyslogRuleHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "Internal server error" in error_msg

    def test_check_mode_new_rule_not_created(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        SyslogRuleHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        powerscale_module_mock.syslog_api.create_rule.assert_not_called()

    def test_diff_mode_changed_rule_shows_differing_field(self, powerscale_module_mock):
        existing = copy.deepcopy(MockSyslogRuleApi.RULE_TO_SERVER)
        powerscale_module_mock.module.params = self._get_args(
            {"selectors": [{"facility": "*", "severity": "crit"}]})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=existing)

        SyslogRuleHandler().handle(powerscale_module_mock)

        diff = powerscale_module_mock.module.exit_json.call_args[1]["diff"]
        assert diff["before"]["selectors"][0]["severity"] == "error"
        assert diff["after"]["selectors"][0]["severity"] == "crit"

    def test_check_mode_invalid_name_fails_like_real_run(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"name": "bad name"})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.get_rule = MagicMock(return_value=None)

        with pytest.raises(SystemExit):
            SyslogRuleHandler().handle(powerscale_module_mock)
        powerscale_module_mock.syslog_api.create_rule.assert_not_called()

    # -- Version gate and main() -------------------------------------------

    def test_version_gate_failure_fails_the_module(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.syslog_api = self._api_mock()
        powerscale_module_mock.syslog_api.assert_onefs_915_or_later = MagicMock(
            side_effect=SyslogVersionError("OneFS 9.15 or later is required"))

        with pytest.raises(SystemExit):
            SyslogRuleHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "9.15" in error_msg

    def test_main_invokes_handler(self, mocker):
        mock_instance = MagicMock()
        mocker.patch.object(syslog_rule, "SyslogRule", return_value=mock_instance)
        mock_handler = MagicMock()
        mocker.patch.object(
            syslog_rule, "SyslogRuleHandler", return_value=mock_handler)

        syslog_rule.main()

        mock_handler.handle.assert_called_once_with(mock_instance)
