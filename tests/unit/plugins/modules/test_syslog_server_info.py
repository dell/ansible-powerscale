# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for syslog_server_info module on PowerScale"""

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

from ansible_collections.dellemc.powerscale.plugins.modules import syslog_server_info
from ansible_collections.dellemc.powerscale.plugins.modules.syslog_server_info import (
    SyslogServerInfo,
    SyslogServerInfoHandler,
)
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell.shared_library.syslog import (
    SyslogVersionError,
)
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_syslog_server_api import (
    MockSyslogServerApi,
)

SYSLOG_SERVER_INFO_COMMON_ARGS = {
    "onefs_host": "**.***.**.***",
    "port_no": "8080",
    "api_user": "admin",
    "api_password": "***",
    "verify_ssl": False,
    "name": None,
}


class TestSyslogServerInfo(PowerScaleUnitBase):
    """syslog_server_info module tests"""

    @pytest.fixture
    def module_object(self):
        return SyslogServerInfo

    def _get_args(self, overrides=None):
        args = copy.deepcopy(SYSLOG_SERVER_INFO_COMMON_ARGS)
        if overrides:
            args.update(overrides)
        return args

    def test_list_all_servers(self, powerscale_module_mock):
        """`list_servers()` returns plain server-name strings -- confirmed
        against a live OneFS 9.15.0.0 cluster."""
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        server_names = copy.deepcopy(MockSyslogServerApi.SERVERS_LIST_RESPONSE["servers"])
        full_servers_by_name = {
            MockSyslogServerApi.SERVER_SPLUNK["name"]: MockSyslogServerApi.SERVER_SPLUNK,
            MockSyslogServerApi.SERVER_NO_PORT["name"]: MockSyslogServerApi.SERVER_NO_PORT,
        }
        powerscale_module_mock.syslog_api.list_servers = MagicMock(return_value=server_names)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            side_effect=lambda name: copy.deepcopy(full_servers_by_name[name]))

        SyslogServerInfoHandler().handle(powerscale_module_mock)

        details = powerscale_module_mock.module.exit_json.call_args[1]["syslog_server_details"]
        assert len(details) == 2
        assert {d["name"] for d in details} == {"splunk", "fqdn_server"}

    def test_retrieve_one_server_by_name(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"name": "splunk"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value=copy.deepcopy(MockSyslogServerApi.SERVER_SPLUNK))

        SyslogServerInfoHandler().handle(powerscale_module_mock)

        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result["changed"] is False
        assert len(result["syslog_server_details"]) == 1
        assert result["syslog_server_details"][0]["name"] == "splunk"

    def test_no_servers_configured_returns_empty_list(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.list_servers = MagicMock(return_value=[])

        SyslogServerInfoHandler().handle(powerscale_module_mock)

        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result["syslog_server_details"] == []

    @pytest.mark.parametrize("bad_name", ["bad-name", "x/rules", "../../1/cluster/config", "a b", "x?y=1"])
    def test_invalid_name_fails_before_any_cluster_call(self, powerscale_module_mock, bad_name):
        powerscale_module_mock.module.params = self._get_args({"name": bad_name})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)

        with pytest.raises(SystemExit):
            SyslogServerInfoHandler().handle(powerscale_module_mock)

        powerscale_module_mock.module.fail_json.assert_called_once()
        msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "name must match the pattern" in msg
        powerscale_module_mock.module.exit_json.assert_not_called()
        powerscale_module_mock.syslog_api.assert_onefs_915_or_later.assert_not_called()
        powerscale_module_mock.syslog_api.get_server.assert_not_called()

    def test_names_listed_by_the_platform_are_not_validated(self, powerscale_module_mock):
        """Names the platform returns in the list go straight to get_server."""
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.list_servers = MagicMock(return_value=["odd-name"])
        powerscale_module_mock.syslog_api.get_server = MagicMock(
            return_value={"name": "odd-name", "host": "192.0.2.1", "rules": []})

        SyslogServerInfoHandler().handle(powerscale_module_mock)

        powerscale_module_mock.syslog_api.get_server.assert_called_once_with("odd-name")
        powerscale_module_mock.module.fail_json.assert_not_called()

    def test_missing_name_returns_empty_list_not_found_msg_no_fail(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args({"name": "missing"})
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.get_server = MagicMock(return_value=None)

        SyslogServerInfoHandler().handle(powerscale_module_mock)

        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result["changed"] is False
        assert result["syslog_server_details"] == []
        assert "missing" in result["msg"]
        powerscale_module_mock.module.fail_json.assert_not_called()

    def test_version_gate_called_before_any_read(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.list_servers = MagicMock(return_value=[])

        SyslogServerInfoHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.syslog_api.assert_onefs_915_or_later.call_count == 1

    def test_version_gate_failure_fails_the_module(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self._get_args()
        powerscale_module_mock.syslog_api = MagicMock(unsafe=True)
        powerscale_module_mock.syslog_api.assert_onefs_915_or_later = MagicMock(
            side_effect=SyslogVersionError("OneFS 9.15 or later is required"))

        with pytest.raises(SystemExit):
            SyslogServerInfoHandler().handle(powerscale_module_mock)
        error_msg = powerscale_module_mock.module.fail_json.call_args[1]["msg"]
        assert "9.15" in error_msg

    def test_main_invokes_handler(self, mocker):
        mock_instance = MagicMock()
        mocker.patch.object(
            syslog_server_info, "SyslogServerInfo", return_value=mock_instance)
        mock_handler = MagicMock()
        mocker.patch.object(
            syslog_server_info, "SyslogServerInfoHandler", return_value=mock_handler)

        syslog_server_info.main()

        mock_handler.handle.assert_called_once_with(mock_instance)
