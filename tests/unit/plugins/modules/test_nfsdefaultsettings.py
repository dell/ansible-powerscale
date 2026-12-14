# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2023-2024, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for user mapping rules module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy
import pytest
from mock.mock import MagicMock
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.nfs_default_settings import NFSDefaultSettings
from ansible_collections.dellemc.powerscale.plugins.modules.nfs_default_settings import NFSDefaultSettingsHandler
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell.shared_library.protocol \
    import Protocol
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_nfsdefaultsettings_api \
    import MockNfsDefaultSettingsApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_api_exception \
    import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.powerscale_unit_base import \
    PowerScaleUnitBase


class TestNfsDefaultSettings(PowerScaleUnitBase):
    nfsdefaultsettings_args = MockNfsDefaultSettingsApi.NFS_DEFAULT_SETTINGS_COMMON_ARGS

    @pytest.fixture(autouse=True)
    def _reset_shared_args(self):
        """Give every test a fresh copy of the class-level arguments the tests change in place."""
        cls = type(self)
        if '_pristine_shared_args' not in cls.__dict__:
            cls._pristine_shared_args = {
                name: copy.deepcopy(getattr(cls, name)) for name in ('nfsdefaultsettings_args',)}
        for name, value in cls._pristine_shared_args.items():
            setattr(cls, name, copy.deepcopy(value))

    @pytest.fixture
    def module_object(self):
        return NFSDefaultSettings

    def capture_fail_json_call(self, error_msg, nfsdefaultsettings_module_mock):
        with pytest.raises(SystemExit):
            NFSDefaultSettingsHandler().handle(nfsdefaultsettings_module_mock)
        self.powerscale_module_mock.module.fail_json.assert_called()
        call_args = self.powerscale_module_mock.module.fail_json.call_args.kwargs
        assert error_msg in call_args['msg']

    def test_get_nfsdefaultsettings(self, powerscale_module_mock):
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        NFSDefaultSettingsHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False

    def test_update_nfsdefaultsettings_for_map_dict(self, powerscale_module_mock):
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        self.nfsdefaultsettings_args.update({
            'map_root': {
                "enabled": True,
                "primary_group": "test_user",
                "secondary_groups": [
                    {
                        "name": "test_group",
                        "state": "present"
                    }
                ],
                "user": "test_user_2"
            }
        })
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        NFSDefaultSettingsHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_update_nfsdefaultsettings_for_map_dict_two(self, powerscale_module_mock):
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        nfsdefaultsettings_details['map_root']['enabled'] = True
        self.nfsdefaultsettings_args.update({
            'map_root': {
                "enabled": False,
                "secondary_groups": [
                    {
                        "name": "test_group",
                        "state": "absent"
                    }
                ],
            },
            'file_name_max_size': {
                "size_value": 1000,
                "size_unit": "KB"
            }
        })
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        NFSDefaultSettingsHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_update_nfsdefaultsettings_for_size_dict(self, powerscale_module_mock):
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        self.nfsdefaultsettings_args.update({
            "max_file_size": {
                "size_value": 1000,
                "size_unit": "KB"
            }
        })
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        NFSDefaultSettingsHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_update_nfsdefaultsettings_for_time_dict(self, powerscale_module_mock):
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        self.nfsdefaultsettings_args.update({
            "time_delta": {
                "time_value": 1000,
                "time_unit": "seconds"
            }
        })
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        NFSDefaultSettingsHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_update_nfsdefaultsettings_for_security_dict(self, powerscale_module_mock):
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        self.nfsdefaultsettings_args.update({
            "security_flavors": [
                'kerberos_integrity'
            ]
        })
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        NFSDefaultSettingsHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_security_flavors_reordered_is_idempotent(self, powerscale_module_mock):
        """Story-74631-part2 AC-009 (ER FR-1.2): the current security_flavors
        is ["unix", "krb5"]; supplying the same two flavors in the other
        order ("kerberos" then "unix", i.e. ["krb5", "unix"]) must report
        changed=false -- it is the same set, just reordered."""
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        self.nfsdefaultsettings_args.update({
            "security_flavors": ["kerberos", "unix"]
        })
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        NFSDefaultSettingsHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False

    def test_update_nfsdefaultsettings_for_bool_dict(self, powerscale_module_mock):
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        self.nfsdefaultsettings_args.update({
            'commit_asynchronous': True
        })
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        NFSDefaultSettingsHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_update_nfsdefaultsettings_check_diff_mode(self, powerscale_module_mock):
        # Story-74631-part1 Phase 4: --check --diff reports structured diff
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        self.nfsdefaultsettings_args.update({
            'commit_asynchronous': True
        })
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.module._diff = True
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        NFSDefaultSettingsHandler().handle(powerscale_module_mock)
        powerscale_module_mock.protocol_api.update_nfs_settings_export.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True
        diff = powerscale_module_mock.module.exit_json.call_args[1]['diff']
        assert diff['after']['commit_asynchronous'] is True

    def test_update_nfsdefaultsettings_check_diff_mode_no_change(self, powerscale_module_mock):
        # Story-74631-part1 Phase 4: compliant state -> no diff emitted
        # Explicitly null out every optional param to avoid test-order
        # pollution from the shared mutable args dict used by prior tests.
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        self.nfsdefaultsettings_args.update({
            'map_root': None, 'map_non_root': None, 'map_failure': None,
            'file_name_max_size': None, 'block_size': None,
            'directory_transfer_size': None, 'read_transfer_max_size': None,
            'read_transfer_multiple': None, 'read_transfer_size': None,
            'write_transfer_max_size': None, 'write_transfer_multiple': None,
            'write_transfer_size': None, 'max_file_size': None,
            'security_flavors': None, 'commit_asynchronous': None,
            'setattr_asynchronous': None, 'readdirplus': None,
            'return_32bit_file_ids': None, 'can_set_time': None,
            'map_lookup_uid': None, 'symlinks': None,
            'write_datasync_action': None, 'write_datasync_reply': None,
            'write_filesync_action': None, 'write_filesync_reply': None,
            'write_unstable_action': None, 'write_unstable_reply': None,
            'encoding': None, 'time_delta': None,
        })
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.module._diff = True
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        NFSDefaultSettingsHandler().handle(powerscale_module_mock)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False
        assert 'diff' not in powerscale_module_mock.module.exit_json.call_args[1]

    def test_update_nfsdefaultsettings_for_bool_dict_exception(self, powerscale_module_mock):
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        self.nfsdefaultsettings_args.update({
            'commit_asynchronous': True
        })
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        powerscale_module_mock.protocol_api.update_nfs_settings_export = MagicMock(side_effect=MockApiException)
        self.capture_fail_json_call(MockNfsDefaultSettingsApi.get_nfsdefaultsettings_exception_response('update_exception'),
                                    powerscale_module_mock)

    def test_update_nfsdefaultsettings_form_modify_exception(self, powerscale_module_mock):
        nfsdefaultsettings_details = MockNfsDefaultSettingsApi.GET_NFSDEFAULTSETTINGS_RESPONSE
        powerscale_module_mock.module.params = self.nfsdefaultsettings_args
        Protocol.get_nfs_default_settings = MagicMock(return_value=nfsdefaultsettings_details)
        powerscale_module_mock.form_map_dict = MagicMock(side_effect=MockApiException)
        self.capture_fail_json_call(MockNfsDefaultSettingsApi.get_nfsdefaultsettings_exception_response('form_dict_exception'),
                                    powerscale_module_mock)
