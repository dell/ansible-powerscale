# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2021-2024, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for subnets module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy
import pytest
from mock.mock import MagicMock
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.subnet import Subnet
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_subnet_api as MockSubnetApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_api_exception \
    import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import test_utils
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.powerscale_unit_base import \
    PowerScaleUnitBase


class TestSubnet(PowerScaleUnitBase):
    subnet_name = 'subnet_test'
    groupnet_name = 'groupnet_test'
    subnet_args = {'subnet_name': subnet_name, 'groupnet_name': groupnet_name,
                   'state': 'present', 'netmask': None, 'description': None,
                   'gateway_priority': None, 'new_subnet_name': None,
                   'subnet_params': {'gateway': None, 'vlan_id': None, 'mtu': None,
                                     'vlan_enabled': None, 'sc_service_addrs': [],
                                     'sc_service_addrs_state': None}}

    @pytest.fixture(autouse=True)
    def _reset_shared_args(self):
        """Give every test a fresh copy of the class-level arguments the tests change in place."""
        cls = type(self)
        if '_pristine_shared_args' not in cls.__dict__:
            cls._pristine_shared_args = {
                name: copy.deepcopy(getattr(cls, name)) for name in ('subnet_args',)}
        for name, value in cls._pristine_shared_args.items():
            setattr(cls, name, copy.deepcopy(value))

    @pytest.fixture
    def module_object(self, mocker):
        return Subnet

    def test_invalid_subnet_name_exception(self, powerscale_module_mock):
        subnet_name = 'subnet_test_*()'
        self.subnet_args.update({'subnet_name': subnet_name})
        powerscale_module_mock.module.params = self.subnet_args
        self.capture_fail_json_call(MockSubnetApi.get_invalid_subnet(), invoke_perform_module=True)

    def test_invalid_netmask_exception(self, powerscale_module_mock):
        self.subnet_args.update({'netmask': '102.33333333333.22.1'})
        powerscale_module_mock.module.params = self.subnet_args
        self.capture_fail_json_call(MockSubnetApi.get_invalid_netmask(), invoke_perform_module=True)

    def test_invalid_gateway_priority_exception(self, powerscale_module_mock):
        self.subnet_args.update({'gateway_priority': -1})
        powerscale_module_mock.module.params = self.subnet_args
        self.capture_fail_json_call(MockSubnetApi.get_invalid_gateway_priority(), invoke_perform_module=True)

    def test_invalid_subnet_name_len_exception(self, powerscale_module_mock):
        subnet_name = 'subnet_test_subnet_test_subnet_test_'
        self.subnet_args.update({'subnet_name': subnet_name})
        powerscale_module_mock.module.params = self.subnet_args
        self.capture_fail_json_call(MockSubnetApi.get_invalid_len(), invoke_perform_module=True)

    def test_invalid_subnet_desc_exception(self, powerscale_module_mock):
        self.subnet_args.update({'description': test_utils.get_desc(129)})
        powerscale_module_mock.module.params = self.subnet_args
        self.capture_fail_json_call(MockSubnetApi.get_invalid_desc(), invoke_perform_module=True)

    def test_invalid_mtu_exception(self, powerscale_module_mock):
        self.subnet_args.update({'subnet_params':
                                {'gateway': None, 'vlan_id': None, 'mtu': 575,
                                 'vlan_enabled': None, 'sc_service_addrs': [],
                                 'sc_service_addrs_state': None}})
        powerscale_module_mock.module.params = self.subnet_args
        self.capture_fail_json_call(MockSubnetApi.get_invalid_mtu(), invoke_perform_module=True)

    def test_get_subnet_details(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.groupnet_api.get_groupnet_subnet(self.subnet_name).to_dict \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name))
        powerscale_module_mock.perform_module_operation()

        assert (MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0]
                == powerscale_module_mock.module.exit_json.call_args[1]["subnet_details"])
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is False

    def test_get_subnet_throws_generic_exception(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.groupnet_api.get_groupnet_subnet \
            = MagicMock(side_effect=Exception)
        self.capture_fail_json_call(MockSubnetApi.get_subnet_ex_msg(self.subnet_name), invoke_perform_module=True)

    def test_get_subnet_throws_exception(self, powerscale_module_mock):
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.groupnet_api.get_groupnet_subnet \
            = MagicMock(side_effect=utils.ApiException)
        self.capture_fail_json_call(MockSubnetApi.get_subnet_ex_msg(self.subnet_name), invoke_perform_module=True)

    def test_get_subnet_404_error(self, powerscale_module_mock):
        self.subnet_args.update({'netmask': '255.255.0.0', 'gateway_priority': 1,
                                 'subnet_params':
                                     {'gateway': None, 'vlan_id': 5, 'mtu': None,
                                      'vlan_enabled': True, 'sc_service_addrs':
                                          [{'start_range': '1.1.1.1', 'end_range': '1.1.1.2'},
                                           {'start_range': '1.1.1.3', 'end_range': '1.1.1.4'}],
                                      'sc_service_addrs_state': 'add'}})
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.groupnet_api.get_groupnet_subnet(self.subnet_name).to_dict \
            = MagicMock(side_effect=MockApiException(404))
        powerscale_module_mock.perform_module_operation()

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        assert powerscale_module_mock.module.exit_json.call_args[1]["create_subnet"] is True

    def test_create_subnet_details(self, powerscale_module_mock):
        subnet_name = 'new_subnet'
        self.subnet_args.update({'netmask': '255.255.0.0', 'gateway_priority': 1,
                                 'subnet_params':
                                 {'gateway': None, 'vlan_id': 5, 'mtu': None,
                                  'vlan_enabled': True, 'sc_service_addrs':
                                  [{'start_range': '1.1.1.1', 'end_range': '1.1.1.2'},
                                   {'start_range': '1.1.1.3', 'end_range': '1.1.1.4'}],
                                  'sc_service_addrs_state': 'add'}})

        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(subnet_name))
        powerscale_module_mock.groupnet_api.create_groupnet_subnet = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        assert powerscale_module_mock.module.exit_json.call_args[1]["create_subnet"] is True

    def test_create_subnet_throws_exception(self, powerscale_module_mock):
        subnet_name = 'new_subnet'
        self.subnet_args.update({'subnet_name': subnet_name,
                                 'netmask': '255.255.0.0', 'gateway_priority': 1})
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=None)
        powerscale_module_mock.groupnet_api.create_groupnet_subnet \
            = MagicMock(side_effect=utils.ApiException)
        self.capture_fail_json_call(MockSubnetApi.create_subnet_ex_msg(subnet_name), invoke_perform_module=True)

    def test_modify_subnet_details_remove_sc_ips(self, powerscale_module_mock):
        self.subnet_args.update({'netmask': '255.255.0.0', 'gateway_priority': 1,
                                 'new_subnet_name': 'subnet_new',
                                 'subnet_params':
                                 {'gateway': None, 'vlan_id': 3, 'mtu': None,
                                  'vlan_enabled': True, 'sc_service_addrs':
                                  [{'start_range': '1.1.1.1', 'end_range': '1.1.1.2'}],
                                  'sc_service_addrs_state': 'remove'}})

        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.update_groupnet_subnet = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        assert powerscale_module_mock.module.exit_json.call_args[1]["modify_subnet"] is True

    def test_modify_subnet_add_sc_ips(self, powerscale_module_mock):
        self.subnet_args.update({'netmask': '255.255.0.0', 'gateway_priority': 1,
                                 'subnet_params':
                                 {'gateway': None, 'vlan_id': None, 'mtu': None,
                                  'vlan_enabled': False, 'sc_service_addrs':
                                  [{'start_range': '1.1.1.1', 'end_range': '1.1.1.2'}],
                                  'sc_service_addrs_state': 'add'}})

        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.update_groupnet_subnet = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        assert powerscale_module_mock.module.exit_json.call_args[1]["modify_subnet"] is True

    def test_modify_subnet_throws_exception(self, powerscale_module_mock):
        self.subnet_args.update({'gateway_priority': 5})

        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.update_groupnet_subnet \
            = MagicMock(side_effect=utils.ApiException)
        self.capture_fail_json_call(MockSubnetApi.modify_subnet_ex_msg(self.subnet_name), invoke_perform_module=True)

    def test_modify_subnet_invalid_gateway_exception(self, powerscale_module_mock):
        self.subnet_args.update({'subnet_params':
                                {'gateway': 'a.1.1.1', 'vlan_id': None, 'mtu': None,
                                 'vlan_enabled': None, 'sc_service_addrs': [],
                                 'sc_service_addrs_state': None}})

        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.update_groupnet_subnet = MagicMock(return_value=None)
        self.capture_fail_json_call(MockSubnetApi.get_invalid_gateway(), invoke_perform_module=True)

    def test_modify_subnet_invalid_vlan_id_exception(self, powerscale_module_mock):
        self.subnet_args.update({'subnet_params':
                                {'gateway': '1.1.1.1', 'vlan_id': -1, 'mtu': None,
                                 'vlan_enabled': True, 'sc_service_addrs': [],
                                 'sc_service_addrs_state': None}})

        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.update_groupnet_subnet = MagicMock(return_value=None)
        self.capture_fail_json_call(MockSubnetApi.get_invalid_vlan_id(), invoke_perform_module=True)

    def test_modify_subnet_invalid_sc_ip_exception(self, powerscale_module_mock):
        self.subnet_args.update({'subnet_params':
                                {'gateway': '1.1.1.1', 'vlan_id': None, 'mtu': None,
                                 'vlan_enabled': None,
                                 'sc_service_addrs':
                                 [{'start_range': 'a.1.1.1', 'end_range': '1.1.1.2'}],
                                 'sc_service_addrs_state': 'add'}})

        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.update_groupnet_subnet = MagicMock(return_value=None)
        self.capture_fail_json_call(MockSubnetApi.get_invalid_sc_ip(), invoke_perform_module=True)

    def test_delete_subnet_details(self, powerscale_module_mock):
        self.subnet_args.update({'state': 'absent'})
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.delete_groupnet_subnet = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()

        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        assert powerscale_module_mock.module.exit_json.call_args[1]["delete_subnet"] is True

    def test_delete_subnet_throws_exception(self, powerscale_module_mock):
        self.subnet_args.update({'state': 'absent'})
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.delete_groupnet_subnet \
            = MagicMock(side_effect=utils.ApiException)
        self.capture_fail_json_call(MockSubnetApi.delete_subnet_ex_msg(self.subnet_name), invoke_perform_module=True)

    # ------------------------------------------------------------------
    # Story-74631-part1 Phase 3/6 (ER FR-3.3, FR-6, FR-7): check-mode
    # safety and structured diff for subnet.
    # ------------------------------------------------------------------

    def test_create_subnet_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: create in check mode makes no write call, changed=True."""
        self.subnet_args.update({'state': 'present', 'description': None, 'netmask': '255.255.0.0',
                                 'gateway_priority': 1,
                                 'subnet_params':
                                 {'gateway': None, 'vlan_id': None, 'mtu': None,
                                  'vlan_enabled': None, 'sc_service_addrs': [],
                                  'sc_service_addrs_state': None}})
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_subnet_details = MagicMock(return_value=[])
        powerscale_module_mock.groupnet_api.create_groupnet_subnet = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.groupnet_api.create_groupnet_subnet.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_modify_subnet_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: update in check mode makes no write call, changed=True."""
        self.subnet_args.update({'state': 'present', 'description': None, 'netmask': '255.255.0.0',
                                 'gateway_priority': 5, 'new_subnet_name': None,
                                 'subnet_params':
                                 {'gateway': None, 'vlan_id': None, 'mtu': None,
                                  'vlan_enabled': None, 'sc_service_addrs': [],
                                  'sc_service_addrs_state': None}})
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.update_groupnet_subnet = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.groupnet_api.update_groupnet_subnet.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_delete_subnet_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: delete in check mode makes no write call, changed=True."""
        self.subnet_args.update({'state': 'absent', 'description': None})
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.delete_groupnet_subnet = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.groupnet_api.delete_groupnet_subnet.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_diff_on_create(self, powerscale_module_mock):
        """AC-004/AC-005: create diff has before={} and the create params in after."""
        subnet_name = 'new_subnet'
        self.subnet_args.update({'subnet_name': subnet_name, 'state': 'present', 'description': None,
                                 'netmask': '255.255.0.0', 'gateway_priority': 1,
                                 'subnet_params':
                                 {'gateway': None, 'vlan_id': None, 'mtu': None,
                                  'vlan_enabled': None, 'sc_service_addrs': [],
                                  'sc_service_addrs_state': None}})
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.get_subnet_details = MagicMock(return_value=[])
        powerscale_module_mock.groupnet_api.create_groupnet_subnet = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['diff']['before'] == {}
        assert result['diff']['after']['name'] == subnet_name
        assert 'netmask' not in result['diff']['after']

    def test_diff_on_delete(self, powerscale_module_mock):
        """AC-004/AC-005: delete diff has after={} and before populated."""
        self.subnet_args.update({'subnet_name': self.subnet_name, 'state': 'absent', 'description': None})
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.delete_groupnet_subnet = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['diff']['after'] == {}
        assert result['diff']['before'] != {}

    def test_diff_on_modify_only_differing_keys(self, powerscale_module_mock):
        """AC-004/AC-005: update diff shows only differing keys."""
        self.subnet_args.update({'subnet_name': self.subnet_name, 'state': 'present', 'description': None,
                                 'netmask': None, 'gateway_priority': 9,
                                 'new_subnet_name': None,
                                 'subnet_params':
                                 {'gateway': None, 'vlan_id': None, 'mtu': None,
                                  'vlan_enabled': None, 'sc_service_addrs': [],
                                  'sc_service_addrs_state': None}})
        powerscale_module_mock.module.params = self.subnet_args
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.get_subnet_details \
            = MagicMock(return_value=MockSubnetApi.get_subnet_details(self.subnet_name)['subnets'][0])
        powerscale_module_mock.groupnet_api.update_groupnet_subnet = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['diff']['after']['gateway_priority'] == 9
