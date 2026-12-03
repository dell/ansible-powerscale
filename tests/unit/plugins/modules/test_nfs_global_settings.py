# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2023-2024, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for NFS global settings module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy
import pytest
from mock.mock import MagicMock
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.nfs_global_settings import NFSGlobalSettings
from ansible_collections.dellemc.powerscale.plugins.modules.nfs_global_settings import NFSGlobalSettingsHandler
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_nfs_global_settings_api \
    import MockNFSGlobalSettingsApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_api_exception \
    import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.powerscale_unit_base import \
    PowerScaleUnitBase
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_sdk_response import (
    MockSDKResponse,
)


class TestNFSGlobalSettings(PowerScaleUnitBase):
    nfs_global_args = MockNFSGlobalSettingsApi.NFS_GLOBAL_COMMON_ARGS

    @pytest.fixture(autouse=True)
    def _reset_shared_args(self):
        """Give every test a fresh copy of the class-level arguments the tests change in place."""
        cls = type(self)
        if '_pristine_shared_args' not in cls.__dict__:
            cls._pristine_shared_args = {
                name: copy.deepcopy(getattr(cls, name)) for name in ('nfs_global_args',)}
        for name, value in cls._pristine_shared_args.items():
            setattr(cls, name, copy.deepcopy(value))

    @pytest.fixture
    def module_object(self):
        return NFSGlobalSettings

    def test_get_nfs_global_details(self, powerscale_module_mock):
        self.nfs_global_args.update({
        })
        powerscale_module_mock.module.params = self.nfs_global_args
        powerscale_module_mock.array_version = "9.7"
        NFSGlobalSettingsHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        powerscale_module_mock.protocol_api.get_nfs_settings_global.assert_called()

    def test_get_nfs_global_details_exception(self, powerscale_module_mock):
        self.nfs_global_args.update({})
        powerscale_module_mock.module.params = self.nfs_global_args
        powerscale_module_mock.array_version = "9.7"
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(
            MockNFSGlobalSettingsApi.get_nfs_global_settings_exception_response('get_details_exception'),
            NFSGlobalSettingsHandler)

    def test_modify_nfs_rdma_97_exception(self, powerscale_module_mock):
        self.nfs_global_args.update(MockNFSGlobalSettingsApi.GET_NFS_GLOBAL_RESPONSE_RDMA_98)
        powerscale_module_mock.module.params = self.nfs_global_args
        powerscale_module_mock.array_version = "9.7"
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(
                MockNFSGlobalSettingsApi.GET_NFS_GLOBAL_RESPONSE_RDMA_98
            ))
        self.capture_fail_json_call(
            MockNFSGlobalSettingsApi.get_nfs_global_settings_exception_response('rdma_exception'),
            NFSGlobalSettingsHandler)

    def test_modify_nfs_rdma_98_exception(self, powerscale_module_mock):
        self.nfs_global_args.update(MockNFSGlobalSettingsApi.NFS_GLOBAL_97_RDMA_ARGS)
        powerscale_module_mock.module.params = self.nfs_global_args
        powerscale_module_mock.array_version = "9.8"
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(
                MockNFSGlobalSettingsApi.GET_NFS_GLOBAL_RESPONSE_RDMA_98
            ))
        self.capture_fail_json_call(
            MockNFSGlobalSettingsApi.get_nfs_global_settings_exception_response('rdma_v3_exception'),
            NFSGlobalSettingsHandler)

    def test_modify_nfs_global_response(self, powerscale_module_mock):
        self.nfs_global_args.update({
            "service": True,
            "nfsv3": {"nfsv3_enabled": True, "nfsv3_rdma_enabled": None},
            "nfsv4": {
                "nfsv4_enabled": True,
                "nfsv40_enabled": False,
                "nfsv41_enabled": None,
                "nfsv42_enabled": True
            }
        })
        powerscale_module_mock.module.params = self.nfs_global_args
        powerscale_module_mock.array_version = "9.7"
        powerscale_module_mock.get_nfs_global_settings_details = MagicMock(
            return_value=MockNFSGlobalSettingsApi.GET_NFS_GLOBAL_RESPONSE)
        NFSGlobalSettingsHandler().handle(powerscale_module_mock,
                                          powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True
        powerscale_module_mock.protocol_api.update_nfs_settings_global.assert_called()

    def test_modify_nfs_global_check_diff_mode(self, powerscale_module_mock):
        # Story-74631-part1 Phase 4: --check --diff reports structured diff
        self.nfs_global_args.update({
            "service": None,
            "rpc_maxthreads": 99,
            "rpc_minthreads": 17,
            "rquota_enabled": None,
            "nfsv3": None,
            "nfsv4": None
        })
        powerscale_module_mock.module.params = self.nfs_global_args
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.array_version = "9.7"
        powerscale_module_mock.get_nfs_global_settings_details = MagicMock(
            return_value=MockNFSGlobalSettingsApi.GET_NFS_GLOBAL_RESPONSE)
        NFSGlobalSettingsHandler().handle(powerscale_module_mock,
                                          powerscale_module_mock.module.params)
        powerscale_module_mock.protocol_api.update_nfs_settings_global.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True
        diff = powerscale_module_mock.module.exit_json.call_args[1]['diff']
        assert diff['before']['rpc_maxthreads'] == 20
        assert diff['after']['rpc_maxthreads'] == 99

    def test_modify_nfs_global_execution_mode_diff(self, powerscale_module_mock):
        """Story-74631-part2 AC-006: --diff without --check applies the
        change AND returns result['diff']; the result also carries
        post-apply details (the re-fetched settings)."""
        self.nfs_global_args.update({
            "service": None,
            "rpc_maxthreads": 99,
            "rpc_minthreads": 17,
            "rquota_enabled": None,
            "nfsv3": None,
            "nfsv4": None
        })
        powerscale_module_mock.module.params = self.nfs_global_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.array_version = "9.7"
        powerscale_module_mock.get_nfs_global_settings_details = MagicMock(
            return_value=MockNFSGlobalSettingsApi.GET_NFS_GLOBAL_RESPONSE)
        NFSGlobalSettingsHandler().handle(powerscale_module_mock,
                                          powerscale_module_mock.module.params)
        powerscale_module_mock.protocol_api.update_nfs_settings_global.assert_called()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['changed'] is True
        assert result['diff']['before']['rpc_maxthreads'] == 20
        assert result['diff']['after']['rpc_maxthreads'] == 99
        assert 'nfs_global_settings_details' in result

    def test_modify_nfs_global_check_diff_mode_no_change(self, powerscale_module_mock):
        # Story-74631-part1 Phase 4: compliant state -> no diff emitted
        self.nfs_global_args.update({
            "service": None,
            "rpc_maxthreads": None,
            "rpc_minthreads": None,
            "rquota_enabled": None,
            "nfsv3": None,
            "nfsv4": None
        })
        powerscale_module_mock.module.params = self.nfs_global_args
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.array_version = "9.7"
        powerscale_module_mock.get_nfs_global_settings_details = MagicMock(
            return_value=MockNFSGlobalSettingsApi.GET_NFS_GLOBAL_RESPONSE)
        NFSGlobalSettingsHandler().handle(powerscale_module_mock,
                                          powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False
        assert 'diff' not in powerscale_module_mock.module.exit_json.call_args[1]

    def test_modify_nfs_global_exception(self, powerscale_module_mock):
        self.nfs_global_args.update({
            "service": True,
            "nfsv3": {"nfsv3_enabled": True, "nfsv3_rdma_enabled": None},
            "nfsv4": {
                "nfsv4_enabled": True,
                "nfsv40_enabled": False,
                "nfsv41_enabled": None,
                "nfsv42_enabled": True
            }
        })
        powerscale_module_mock.module.params = self.nfs_global_args
        powerscale_module_mock.array_version = "9.7"
        powerscale_module_mock.get_nfs_global_settings_details = MagicMock(
            return_value=MockNFSGlobalSettingsApi.GET_NFS_GLOBAL_RESPONSE)
        powerscale_module_mock.protocol_api.update_nfs_settings_global = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(
            MockNFSGlobalSettingsApi.get_nfs_global_settings_exception_response('update_exception'),
            NFSGlobalSettingsHandler)
