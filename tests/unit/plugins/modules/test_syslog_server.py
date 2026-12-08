# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for syslog_server module on PowerScale"""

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

from ansible_collections.dellemc.powerscale.plugins.modules import syslog_server
from ansible_collections.dellemc.powerscale.plugins.modules.syslog_server import (
    SyslogServer,
    SyslogServerHandler,
)
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell.shared_library.syslog import (
    SyslogApiError,
    SyslogVersionError,
)
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_syslog_server_api import (
    MockSyslogServerApi,
)

SYSLOG_SERVER_COMMON_ARGS = {
    "onefs_host": "**.***.**.***",
    "port_no": "8080",
    "api_user": "admin",
    "api_password": "***",
    "verify_ssl": False,
    "name": "splunk",
    "host": None,
    "port": None,
    "remove_rules": False,
    "state": "present",
}


class TestSyslogServer(PowerScaleUnitBase):
    """syslog_server module tests"""

    @pytest.fixture
    def module_object(self):
        return SyslogServer

    def _get_args(self, overrides=None):
        args = copy.deepcopy(SYSLOG_SERVER_COMMON_ARGS)
        if overrides:
            args.update(overrides)
        return args

    def _stub_version_gate(self, module_mock):
        """No-op: ``MagicMock(unsafe=True)`` already auto-mocks
        `assert_onefs_915_or_later`; kept for readability at call sites."""

    # -- Phase 1: Create and idempotent re-run --------------------------

    def test_create_server_with_host_and_port(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"host": "192.0.2.1", "port": 514})
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=None)

        SyslogServerHandler().handle(powerscale_module_mock)

        powerscale_module_mock.syslog_api.create_server.assert_called_once_with(
            {"name": "splunk", "host": "192.0.2.1", "port": 514})
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        details = powerscale_module_mock.module.exit_json.call_args[1]["syslog_server_details"]
        assert details["host"] == "192.0.2.1"
        assert details["port"] == 514
        assert details["rules"] == []

    def test_create_server_by_fqdn_no_port(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"name": "fqdn_server", "host": "syslog.example.com"})
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=None)

        SyslogServerHandler().handle(powerscale_module_mock)

        powerscale_module_mock.syslog_api.create_server.assert_called_once_with(
            {"name": "fqdn_server", "host": "syslog.example.com"})
        details = powerscale_module_mock.module.exit_json.call_args[1]["syslog_server_details"]
        assert "port" not in details

    def test_rerun_identical_definition_is_idempotent(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"host": "192.0.2.1", "port": 514})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value=copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK))

        SyslogServerHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is False
        powerscale_module_mock.syslog_api.create_server.assert_not_called()
        powerscale_module_mock.syslog_api.delete_server.assert_not_called()

    def test_create_rejected_by_platform_fails_no_change(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"host": "bad host value"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=None)

        with pytest.raises(SystemExit):
            SyslogServerHandler().handle(powerscale_module_mock)
        powerscale_module_mock.module.fail_json.assert_called()
        powerscale_module_mock.syslog_api.create_server.assert_not_called()

    def test_platform_rejects_create_with_code_field_message(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"host": "192.0.2.1", "port": 514})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=None)
        powerscale_module_mock.syslog_api.create_server = MagicMock(
            side_effect=SyslogApiError("Field is invalid", code="AEC_BAD_REQUEST",
                                       field="host"))

        with pytest.raises(SystemExit):
            SyslogServerHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "Field is invalid" in error_msg

    # -- Phase 2: existing server differs --------------------------------

    def test_different_port_fails_reports_both(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"host": "192.0.2.1", "port": 999})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value=copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK))

        with pytest.raises(SystemExit):
            SyslogServerHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "514" in error_msg and "999" in error_msg
        powerscale_module_mock.syslog_api.create_server.assert_not_called()
        powerscale_module_mock.syslog_api.delete_server.assert_not_called()

    def test_different_host_fails(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"host": "198.51.100.1", "port": 514})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value=copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK))

        with pytest.raises(SystemExit):
            SyslogServerHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "192.0.2.1" in error_msg and "198.51.100.1" in error_msg

    def test_host_case_difference_fails(self, powerscale_module_mock):
        existing = copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK)
        existing["host"] = "SYSLOG.example.com"
        powerscale_module_mock.module.params = self._get_args(
            {"host": "syslog.example.com", "port": 514})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=existing)

        with pytest.raises(SystemExit):
            SyslogServerHandler().handle(powerscale_module_mock)

    def test_omitted_port_against_stored_port_fails(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"host": "192.0.2.1"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value=copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK))

        with pytest.raises(SystemExit):
            SyslogServerHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "None" in error_msg

    # -- Phase 3: remove and cascade removal -----------------------------

    def test_remove_server_with_no_rules(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"state": "absent"})
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value=copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK))

        SyslogServerHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        powerscale_module_mock.syslog_api.delete_server.assert_called_once_with("splunk")
        powerscale_module_mock.syslog_api.delete_server_rules.assert_not_called()

    def test_remove_missing_server_no_change(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"state": "absent"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=None)

        SyslogServerHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is False
        powerscale_module_mock.syslog_api.delete_server.assert_not_called()

    def test_remove_server_with_rules_without_remove_rules_fails(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"state": "absent"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value=copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK_WITH_RULES))

        with pytest.raises(SystemExit):
            SyslogServerHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "rule_a" in error_msg and "rule_b" in error_msg
        powerscale_module_mock.syslog_api.delete_server.assert_not_called()

    def test_remove_server_with_rules_cascade_true(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"state": "absent", "remove_rules": True})
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value=copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK_WITH_RULES))

        SyslogServerHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        powerscale_module_mock.syslog_api.delete_server_rules.assert_called_once_with("splunk")
        powerscale_module_mock.syslog_api.delete_server.assert_called_once_with("splunk")

    def test_cascade_delete_rules_404_treated_as_noop_by_helper(self, powerscale_module_mock):
        """The helper itself absorbs the cascade 404 (D-09); the module
        only sees a successful cascade call."""
        powerscale_module_mock.module.params = self._get_args(
            {"state": "absent", "remove_rules": True})
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value=copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK_WITH_RULES))
        powerscale_module_mock.syslog_api.delete_server_rules = MagicMock(return_value={})

        SyslogServerHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        powerscale_module_mock.syslog_api.delete_server.assert_called_once_with("splunk")

    def test_cascade_failure_reports_zero_removed_server_not_deleted(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"state": "absent", "remove_rules": True})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value=copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK_WITH_RULES))
        powerscale_module_mock.syslog_api.delete_server_rules = MagicMock(
            side_effect=SyslogApiError("Internal server error",
                                       code="AEC_INTERNAL_ERROR"))

        with pytest.raises(SystemExit):
            SyslogServerHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "0 rules removed" in error_msg
        assert "Internal server error" in error_msg
        powerscale_module_mock.syslog_api.delete_server.assert_not_called()

    # -- Phase 4: check mode and diff mode --------------------------------

    def test_check_mode_new_server_no_post_issued(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"host": "192.0.2.1", "port": 514})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=None)

        SyslogServerHandler().handle(powerscale_module_mock)

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        powerscale_module_mock.syslog_api.create_server.assert_not_called()

    def test_diff_mode_new_server(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"host": "192.0.2.1", "port": 514})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=None)

        SyslogServerHandler().handle(powerscale_module_mock)

        diff = powerscale_module_mock.module.exit_json.call_args[1]["diff"]
        assert diff["before"] == {}
        assert diff["after"]["name"] == "splunk"
        assert diff["after"]["host"] == "192.0.2.1"

    def test_check_mode_invalid_request_fails_like_real_run(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"host": "192.0.2.1", "port": 70000})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        self._stub_version_gate(powerscale_module_mock)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=None)

        with pytest.raises(SystemExit):
            SyslogServerHandler().handle(powerscale_module_mock)
        powerscale_module_mock.syslog_api.create_server.assert_not_called()

    # -- Version gate integration -----------------------------------------

    def test_version_gate_called_before_any_server_lookup(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args(
            {"host": "192.0.2.1"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=None)

        SyslogServerHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.syslog_api.assert_onefs_915_or_later.call_count == 1

    def test_version_gate_failure_fails_the_module(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"host": "192.0.2.1"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.assert_onefs_915_or_later = MagicMock(
            side_effect=SyslogVersionError("OneFS 9.15 or later is required"))

        with pytest.raises(SystemExit):
            SyslogServerHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "9.15" in error_msg

    def test_diff_mode_on_removal_shows_before_after(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"state": "absent"})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value=copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK))

        SyslogServerHandler().handle(powerscale_module_mock)

        diff = powerscale_module_mock.module.exit_json.call_args[1]["diff"]
        assert diff["before"]["name"] == "splunk"
        assert diff["after"] == {}

    def test_main_invokes_handler(self, mocker):
        mock_instance = MagicMock()
        mocker.patch.object(
            syslog_server, "SyslogServer", return_value=mock_instance)
        mock_handler = MagicMock()
        mocker.patch.object(
            syslog_server, "SyslogServerHandler", return_value=mock_handler)

        syslog_server.main()

        mock_handler.handle.assert_called_once_with(mock_instance)
