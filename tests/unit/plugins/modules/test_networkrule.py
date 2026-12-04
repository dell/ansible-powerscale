# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2021-2024, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for Network Rule module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy
import pytest
from mock.mock import MagicMock
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils


from ansible_collections.dellemc.powerscale.plugins.modules.networkrule import NetworkRule
from ansible_collections.dellemc.powerscale.tests.unit.plugins.\
    module_utils import mock_networkrule_api as MockNetworkRuleApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_sdk_response \
    import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_api_exception \
    import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.powerscale_unit_base import \
    PowerScaleUnitBase


class TestNetworkRule(PowerScaleUnitBase):
    get_network_rule_args = {
        'groupnet_name': 'groupnet0',
        'subnet_name': 'subnet1',
        'pool_name': 'pool1',
        'rule_name': 'rule1',
        'new_rule_name': None,
        'description': None,
        'iface': None,
        'node_type': None,
        'state': 'present'
    }

    @pytest.fixture(autouse=True)
    def _reset_shared_args(self):
        """Give every test a fresh copy of the class-level arguments the tests change in place."""
        cls = type(self)
        if '_pristine_shared_args' not in cls.__dict__:
            cls._pristine_shared_args = {
                name: copy.deepcopy(getattr(cls, name)) for name in ('get_network_rule_args',)}
        for name, value in cls._pristine_shared_args.items():
            setattr(cls, name, copy.deepcopy(value))

    @pytest.fixture
    def module_object(self):
        return NetworkRule

    def test_get_network_rules(self, powerscale_module_mock):
        network_rule = MockNetworkRuleApi.NETWORK_RULES['rules'][0]
        powerscale_module_mock.module.params = self.get_network_rule_args
        powerscale_module_mock.network_api_instance.get_pools_pool_rule = MagicMock(
            return_value=MockSDKResponse(MockNetworkRuleApi.NETWORK_RULES))
        powerscale_module_mock.perform_module_operation()

        assert network_rule == powerscale_module_mock.module.exit_json.call_args[1]['network_rule_details']
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False

    def test_create_network_rule(self, powerscale_module_mock):
        self.get_network_rule_args.update({
            'rule_name': 'new_rule',
            'description': 'create rule',
            'iface': 'ext-1'
        })
        powerscale_module_mock.module.params = self.get_network_rule_args
        powerscale_module_mock.get_network_rule = MagicMock(return_value=[])
        powerscale_module_mock.perform_module_operation()

        assert (powerscale_module_mock.module.exit_json.call_args[1]['create_network_rule'])
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_modify_network_rule(self, powerscale_module_mock):
        self.get_network_rule_args.update({
            'description': 'modify rule',
            'iface': 'ext-4',
        })
        powerscale_module_mock.module.params = self.get_network_rule_args
        powerscale_module_mock.network_api_instance.get_pools_pool_rule = MagicMock(
            return_value=MockSDKResponse(MockNetworkRuleApi.NETWORK_RULES))
        powerscale_module_mock.perform_module_operation()

        assert (powerscale_module_mock.module.exit_json.call_args[1]['modify_network_rule'])
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_delete_network_rule(self, powerscale_module_mock):
        self.get_network_rule_args.update({
            'state': 'absent'
        })
        powerscale_module_mock.module.params = self.get_network_rule_args
        powerscale_module_mock.network_api_instance.get_pools_pool_rule = MagicMock(
            return_value=MockSDKResponse(MockNetworkRuleApi.NETWORK_RULES))
        powerscale_module_mock.perform_module_operation()

        assert (powerscale_module_mock.module.exit_json.call_args[1]['delete_network_rule'])
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_rename_network_rule(self, powerscale_module_mock):
        self.get_network_rule_args.update({
            'new_rule_name': 'Renamed_rule',
        })
        powerscale_module_mock.module.params = self.get_network_rule_args
        powerscale_module_mock.network_api_instance.get_pools_pool_rule = MagicMock(
            return_value=MockSDKResponse(MockNetworkRuleApi.NETWORK_RULES))
        powerscale_module_mock.perform_module_operation()

        assert (powerscale_module_mock.module.exit_json.call_args[1]['modify_network_rule'])
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_create_rule_with_invalid_iface(self, powerscale_module_mock):
        self.get_network_rule_args.update({
            'iface': 'invalid',
        })
        powerscale_module_mock.module.params = self.get_network_rule_args
        powerscale_module_mock.get_network_rule = MagicMock(return_value=[])
        powerscale_module_mock.network_api_instance.create_pools_pool_rule = \
            MagicMock(side_effect=utils.ApiException)
        self.capture_fail_json_call(MockNetworkRuleApi.create_rule_failed_msg(self.get_network_rule_args['rule_name']),
                                    invoke_perform_module=True)

    def test_get_network_rule_with_404_exception(self, powerscale_module_mock):
        rule_name = 'test_rule'
        self.set_module_params(self.get_network_rule_args, {
            'rule_name': rule_name,
            'iface': 'ext-4',
        })
        powerscale_module_mock.network_api_instance.get_pools_pool_rule = \
            MagicMock(side_effect=MockApiException(404))
        powerscale_module_mock.perform_module_operation()
        assert (powerscale_module_mock.module.exit_json.call_args[1]['create_network_rule'])
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_delete_network_rule_throws_exception(self, powerscale_module_mock):
        rule_name = 'test_rule'
        self.get_network_rule_args.update({
            'rule_name': rule_name,
            'state': 'absent'
        })
        powerscale_module_mock.module.params = self.get_network_rule_args
        powerscale_module_mock.network_api_instance.get_pools_pool_rule = MagicMock(
            return_value=MockSDKResponse(MockNetworkRuleApi.NETWORK_RULES))
        powerscale_module_mock.network_api_instance.delete_pools_pool_rule = \
            MagicMock(side_effect=utils.ApiException)
        self.capture_fail_json_call(MockNetworkRuleApi.delete_rule_failed_msg(rule_name), invoke_perform_module=True)

    def test_modify_network_rule_throws_exception(self, powerscale_module_mock):
        rule_name = 'test_rule'
        self.get_network_rule_args.update({
            'rule_name': rule_name,
            'node_type': 'Invalid_node_type',
        })
        powerscale_module_mock.module.params = self.get_network_rule_args
        powerscale_module_mock.network_api_instance.get_pools_pool_rule = MagicMock(
            return_value=MockSDKResponse(MockNetworkRuleApi.NETWORK_RULES))
        powerscale_module_mock.network_api_instance.update_pools_pool_rule = \
            MagicMock(side_effect=utils.ApiException)
        self.capture_fail_json_call(MockNetworkRuleApi.modify_rule_failed_msg(rule_name), invoke_perform_module=True)

    def test_handle_present_state_create(self, powerscale_module_mock):
        """Test _handle_present_state when creating a new rule."""
        groupnet = "groupnet0"
        subnet = "subnet1"
        pool = "pool1"
        rule = "rule1"
        iface = "ext-4"
        new_name = None
        current_rule_details = []
        result = {}

        powerscale_module_mock.get_settings_to_modify = MagicMock(
            return_value={"iface": iface})
        powerscale_module_mock.create_network_rule = MagicMock()

        powerscale_module_mock._handle_present_state(
            groupnet, subnet, pool, rule, iface, new_name,
            current_rule_details, result)

        powerscale_module_mock.create_network_rule.assert_called_once()
        assert result['create_network_rule'] is True

    def test_handle_present_state_modify(self, powerscale_module_mock):
        """Test _handle_present_state when modifying an existing rule."""
        groupnet = "groupnet0"
        subnet = "subnet1"
        pool = "pool1"
        rule = "rule1"
        iface = None
        new_name = None
        current_rule_details = [{"name": "rule1"}]
        result = {}

        powerscale_module_mock.get_settings_to_modify = MagicMock(
            return_value={"description": "new desc"})
        powerscale_module_mock.modify_network_rule = MagicMock()

        powerscale_module_mock._handle_present_state(
            groupnet, subnet, pool, rule, iface, new_name,
            current_rule_details, result)

        powerscale_module_mock.modify_network_rule.assert_called_once()
        assert result['modify_network_rule'] is True

    def test_handle_present_state_no_modification(self, powerscale_module_mock):
        """Test _handle_present_state when no modification needed."""
        groupnet = "groupnet0"
        subnet = "subnet1"
        pool = "pool1"
        rule = "rule1"
        iface = None
        new_name = None
        current_rule_details = [{"name": "rule1"}]
        result = {}

        powerscale_module_mock.get_settings_to_modify = MagicMock(
            return_value={})
        powerscale_module_mock.modify_network_rule = MagicMock()

        powerscale_module_mock._handle_present_state(
            groupnet, subnet, pool, rule, iface, new_name,
            current_rule_details, result)

        powerscale_module_mock.modify_network_rule.assert_not_called()
        assert 'modify_network_rule' not in result

    # ------------------------------------------------------------------
    # Story-74631-part1 Phase 3/6 (ER FR-3.3, FR-6, FR-7): check-mode
    # safety and structured diff for networkrule.
    # ------------------------------------------------------------------

    def test_create_network_rule_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: create in check mode makes no write call, changed=True."""
        self.set_module_params(self.get_network_rule_args, {
            'groupnet_name': 'groupnet0', 'subnet_name': 'subnet1',
            'pool_name': 'pool1', 'rule_name': 'check_mode_rule',
            'new_rule_name': None, 'description': 'create rule',
            'iface': 'ext-1', 'node_type': None, 'state': 'present'
        })
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_network_rule = MagicMock(return_value=[])
        powerscale_module_mock.network_api_instance.create_pools_pool_rule = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.network_api_instance.create_pools_pool_rule.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_modify_network_rule_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: update in check mode makes no write call, changed=True."""
        self.set_module_params(self.get_network_rule_args, {
            'groupnet_name': 'groupnet0', 'subnet_name': 'subnet1',
            'pool_name': 'pool1', 'rule_name': 'rule1',
            'new_rule_name': None, 'description': 'modify rule',
            'iface': 'ext-4', 'node_type': None, 'state': 'present'
        })
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.network_api_instance.get_pools_pool_rule = MagicMock(
            return_value=MockSDKResponse(MockNetworkRuleApi.NETWORK_RULES))
        powerscale_module_mock.network_api_instance.update_pools_pool_rule = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.network_api_instance.update_pools_pool_rule.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_delete_network_rule_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: delete in check mode makes no write call, changed=True."""
        self.set_module_params(self.get_network_rule_args, {
            'groupnet_name': 'groupnet0', 'subnet_name': 'subnet1',
            'pool_name': 'pool1', 'rule_name': 'rule1',
            'new_rule_name': None, 'description': None,
            'iface': None, 'node_type': None, 'state': 'absent'
        })
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.network_api_instance.get_pools_pool_rule = MagicMock(
            return_value=MockSDKResponse(MockNetworkRuleApi.NETWORK_RULES))
        powerscale_module_mock.network_api_instance.delete_pools_pool_rule = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.network_api_instance.delete_pools_pool_rule.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_diff_on_create(self, powerscale_module_mock):
        """AC-004/AC-005: create diff has before={} and the new settings in after."""
        self.set_module_params(self.get_network_rule_args, {
            'groupnet_name': 'groupnet0', 'subnet_name': 'subnet1',
            'pool_name': 'pool1', 'rule_name': 'new_diff_rule',
            'new_rule_name': None, 'description': 'create rule',
            'iface': 'ext-1', 'node_type': None, 'state': 'present'
        })
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.get_network_rule = MagicMock(return_value=[])
        powerscale_module_mock.network_api_instance.create_pools_pool_rule = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['diff']['before'] == {}
        assert result['diff']['after']['name'] == 'new_diff_rule'

    def test_diff_on_delete(self, powerscale_module_mock):
        """AC-004/AC-005: delete diff has after={} and before populated."""
        self.set_module_params(self.get_network_rule_args, {
            'groupnet_name': 'groupnet0', 'subnet_name': 'subnet1',
            'pool_name': 'pool1', 'rule_name': 'rule1',
            'new_rule_name': None, 'description': None,
            'iface': None, 'node_type': None, 'state': 'absent'
        })
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.network_api_instance.get_pools_pool_rule = MagicMock(
            return_value=MockSDKResponse(MockNetworkRuleApi.NETWORK_RULES))
        powerscale_module_mock.network_api_instance.delete_pools_pool_rule = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['diff']['after'] == {}
        assert result['diff']['before'] != {}

    def test_diff_on_modify_only_differing_keys(self, powerscale_module_mock):
        """AC-004/AC-005: update diff shows only differing keys."""
        self.set_module_params(self.get_network_rule_args, {
            'groupnet_name': 'groupnet0', 'subnet_name': 'subnet1',
            'pool_name': 'pool1', 'rule_name': 'rule1',
            'new_rule_name': None, 'description': 'new desc for diff',
            'iface': None, 'node_type': None, 'state': 'present'
        })
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.network_api_instance.get_pools_pool_rule = MagicMock(
            return_value=MockSDKResponse(MockNetworkRuleApi.NETWORK_RULES))
        powerscale_module_mock.network_api_instance.update_pools_pool_rule = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['diff']['after']['description'] == 'new desc for diff'
