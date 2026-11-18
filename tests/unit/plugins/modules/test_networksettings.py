# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2021-2024, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for Network Settings module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
from mock.mock import MagicMock
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils


from ansible_collections.dellemc.powerscale.plugins.modules.networksettings import NetworkSettings
from ansible_collections.dellemc.powerscale.tests.unit.plugins.\
    module_utils import mock_networksettings_api as MockNetworkSettingsApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_sdk_response \
    import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.powerscale_unit_base import \
    PowerScaleUnitBase


class TestNetworkSettings(PowerScaleUnitBase):
    get_network_settings_args = {"enable_source_routing": None,
                                 "state": None}

    @pytest.fixture
    def module_object(self, mocker):
        return NetworkSettings

    def test_get_network_setting(self, powerscale_module_mock):
        self.get_network_settings_args.update({"state": "present"})
        powerscale_module_mock.module.params = self.get_network_settings_args
        powerscale_module_mock.network_api.get_network_external = MagicMock(
            return_value=MockSDKResponse(MockNetworkSettingsApi.GET_NETWORK_SETTINGS))
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False

    def test_get_network_settings_with_exception(self, powerscale_module_mock):
        self.get_network_settings_args.update({"state": "present"})
        powerscale_module_mock.module.params = self.get_network_settings_args
        powerscale_module_mock.network_api.get_network_external = MagicMock(side_effect=utils.ApiException)
        self.capture_fail_json_call(MockNetworkSettingsApi.get_networksettings_failed_msg(), invoke_perform_module=True)

    def test_modify_network_settings(self, powerscale_module_mock):
        self.get_network_settings_args.update({"state": "present", "enable_source_routing": True})
        powerscale_module_mock.module.params = self.get_network_settings_args
        powerscale_module_mock.network_api.update_network_external = MagicMock(
            return_value=MockSDKResponse(MockNetworkSettingsApi.UPDATE_NETWORK_SETTINGS))
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed']

    def test_modify_network_settings_with_exception(self, powerscale_module_mock):
        self.get_network_settings_args.update({"state": "present", "enable_source_routing": True})
        powerscale_module_mock.module.params = self.get_network_settings_args
        powerscale_module_mock.network_api.update_network_external = MagicMock(side_effect=utils.ApiException)
        self.capture_fail_json_call(MockNetworkSettingsApi.modify_networksettings_failed_msg(),
                                    invoke_perform_module=True)

    # ------------------------------------------------------------------
    # Story-74631-part1 Phase 3/6 (ER FR-3.3, FR-6, FR-7): check-mode
    # safety and structured diff for networksettings.
    # ------------------------------------------------------------------

    def test_modify_network_settings_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: update in check mode makes no write call, changed=True."""
        self.get_network_settings_args.update({"state": "present", "enable_source_routing": True})
        powerscale_module_mock.module.params = self.get_network_settings_args
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.network_api.get_network_external = MagicMock(
            return_value=MockSDKResponse({"settings": {"sbr": False}}))
        powerscale_module_mock.network_api.update_network_external = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.network_api.update_network_external.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_compliant_network_settings_no_change(self, powerscale_module_mock):
        """AC-003: compliant state reports changed=False."""
        self.get_network_settings_args.update({"state": "present", "enable_source_routing": True})
        powerscale_module_mock.module.params = self.get_network_settings_args
        powerscale_module_mock.network_api.get_network_external = MagicMock(
            return_value=MockSDKResponse({"settings": {"sbr": True}}))
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False

    def test_diff_on_update_only_differing_keys(self, powerscale_module_mock):
        """AC-004/AC-005: update diff shows only the differing key."""
        self.get_network_settings_args.update({"state": "present", "enable_source_routing": True})
        powerscale_module_mock.module.params = self.get_network_settings_args
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.network_api.get_network_external = MagicMock(
            return_value=MockSDKResponse({"settings": {"sbr": False}}))
        powerscale_module_mock.network_api.update_network_external = MagicMock()
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['diff']['before']['sbr'] is False
        assert result['diff']['after']['sbr'] is True

    def test_no_change_produces_no_diff_key(self, powerscale_module_mock):
        """AC-005: no change means no diff key is populated."""
        self.get_network_settings_args.update({"state": "present", "enable_source_routing": True})
        powerscale_module_mock.module.params = self.get_network_settings_args
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.network_api.get_network_external = MagicMock(
            return_value=MockSDKResponse({"settings": {"sbr": True}}))
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert 'diff' not in result
