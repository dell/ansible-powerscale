# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2021-2024, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for access zone module on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import copy
import pytest
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock import (
    utils,
)
from mock.mock import MagicMock

from ansible_collections.dellemc.powerscale.plugins.modules.accesszone import AccessZone
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils import (
    mock_accesszone_api as MockAccessZoneApi,
)
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_sdk_response import (
    MockSDKResponse,
)
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_api_exception import (
    MockApiException,
)
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.powerscale_unit_base import (
    PowerScaleUnitBase,
)

# Story-74631-part1 Phase 3/6: snapshots taken at import time (before any
# test mutates the shared mock dicts, e.g. get_details() deletes the
# 'settings' key in place) so new tests exercising the real get_details()
# path do not depend on ordering with earlier tests in this file.
_NFS_EXPORT_SETTINGS_SNAPSHOT = copy.deepcopy(MockAccessZoneApi.NFS_EXPORT_SETTINGS)
_NFS_ZONE_SETTINGS_SNAPSHOT = copy.deepcopy(MockAccessZoneApi.NFS_ZONE_SETTINGS)
_SMB_SHARE_SETTINGS_SNAPSHOT = copy.deepcopy(MockAccessZoneApi.SMB_SHARE_SETTINGS)
_ACCESS_ZONE_DETAILS_1_SNAPSHOT = copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)


class TestAccessZone(PowerScaleUnitBase):
    get_access_zone_args = {
        "az_name": None,
        "groupnet": None,
        "path": None,
        "state": None,
        "create_path": None,
        "provider_state": None,
        "auth_providers": [{"provider_name": None, "provider_type": None}],
    }

    @pytest.fixture
    def module_object(self):
        return AccessZone

    def test_create_access_zone_parmset1(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "force_overlap": True,
                "state": "present",
                "create_path": False,
                "provider_state": "add",
                "auth_providers": [
                    {"provider_name": "System", "provider_type": "file"}
                ],
            },
        )
        powerscale_module_mock.get_details = MagicMock(return_value=[])
        powerscale_module_mock.api_instance.create_zone = MagicMock(
            return_value=MockSDKResponse(
                copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)["zones"][0]
            )
        )
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_create_access_zone_parmset2(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "force_overlap": False,
                "state": "present",
                "create_path": True,
                "provider_state": "add",
                "auth_providers": [
                    {"provider_name": "System", "provider_type": "local"}
                ],
            },
        )
        powerscale_module_mock.api_instance.get_zone().to_dict = MagicMock(
            side_effect=MockApiException(404)
        )
        powerscale_module_mock.api_instance.create_zone = MagicMock(
            return_value=MockSDKResponse(
                copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)["zones"][0]
            )
        )
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_create_access_zone_parmset3(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "force_overlap": True,
                "state": "present",
                "create_path": False,
                "provider_state": "add",
                "auth_providers": [
                    {"provider_name": "nis-server", "provider_type": "nis"}
                ],
            },
        )
        powerscale_module_mock.get_details = MagicMock(return_value=[])
        powerscale_module_mock.api_instance.create_zone = MagicMock(
            return_value=MockSDKResponse(
                copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)["zones"][0]
            )
        )
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_create_access_zone_exception(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "force_overlap": False,
                "state": "present",
                "create_path": True,
                "provider_state": "add",
                "auth_providers": [
                    {"provider_name": "System", "provider_type": "file"}
                ],
            },
        )
        powerscale_module_mock.get_details = MagicMock(return_value=[])
        powerscale_module_mock.api_instance.create_zone = MagicMock(
            side_effect=utils.ApiException
        )
        self.capture_fail_json_method(
            MockAccessZoneApi.get_error_message(
                "create_zone_exception", az_name="testaz"
            ),
            powerscale_module_mock,
            "perform_module_operation",
        )

    def test_create_access_zone_without_path_exception(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": None,
                "smb": None,
                "nfs": None,
                "force_overlap": False,
                "state": "present",
                "create_path": True,
                "provider_state": "add",
                "auth_providers": [
                    {"provider_name": "System", "provider_type": "file"}
                ],
            },
        )
        powerscale_module_mock.get_details = MagicMock(return_value=[])
        self.capture_fail_json_method(
            MockAccessZoneApi.get_error_message(
                "create_zone_without_path_exception", az_name="testaz"
            ),
            powerscale_module_mock,
            "perform_module_operation",
        )

    def test_delete_access_zone(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "force_overlap": True,
                "state": "absent",
                "create_path": False,
                "provider_state": "add",
                "auth_providers": [
                    {"provider_name": "System", "provider_type": "file"}
                ],
            },
        )
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.api_instance.delete_zone = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.api_instance.delete_zone.assert_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_delete_access_zone_exception(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "force_overlap": True,
                "state": "absent",
                "create_path": False,
                "provider_state": "add",
                "auth_providers": [
                    {"provider_name": "System", "provider_type": "file"}
                ],
            },
        )
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.api_instance.delete_zone = MagicMock(
            side_effect=MockApiException
        )
        self.capture_fail_json_method(
            MockAccessZoneApi.get_error_message(
                "delete_zone_exception",
            ),
            powerscale_module_mock,
            "perform_module_operation",
        )

    def test_get_access_zone_details(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {"az_name": "testaz", "smb": None, "nfs": None, "state": "present"},
        )
        powerscale_module_mock.api_instance.get_zone().to_dict = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.api_protocol.get_nfs_settings_export().to_dict = (
            MagicMock(return_value=MockAccessZoneApi.NFS_EXPORT_SETTINGS)
        )
        powerscale_module_mock.api_protocol.get_nfs_settings_zone().to_dict = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.NFS_ZONE_SETTINGS)
        )
        powerscale_module_mock.api_protocol.get_smb_settings_share().to_dict = (
            MagicMock(return_value=MockAccessZoneApi.SMB_SHARE_SETTINGS)
        )
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is False

    def test_get_access_zone_details_exception(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {"az_name": "testaz", "smb": None, "nfs": None, "state": "present"},
        )
        powerscale_module_mock.api_instance.get_zone().to_dict = MagicMock(
            side_effect=Exception
        )
        self.capture_fail_json_method(
            MockAccessZoneApi.get_error_message("get_zone_exception", az_name="testaz"),
            powerscale_module_mock,
            "perform_module_operation",
        )

    def test_get_access_zone_details_api_exception(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {"az_name": "testaz", "smb": None, "nfs": None, "state": "present"},
        )
        powerscale_module_mock.api_instance.get_zone().to_dict = MagicMock(
            side_effect=utils.ApiException
        )
        self.capture_fail_json_method(
            MockAccessZoneApi.get_error_message("get_zone_exception", az_name="testaz"),
            powerscale_module_mock,
            "perform_module_operation",
        )

    def test_add_provider_type_no_exist_exception(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "state": "present",
                "provider_state": "add",
                "auth_providers": [
                    {"provider_name": "System", "provider_type": "file"}
                ],
            },
        )
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        self.capture_fail_json_method(
            MockAccessZoneApi.get_error_message(
                "provider_type_no_exist_exception", az_name="testaz"
            ),
            powerscale_module_mock,
            "perform_module_operation",
        )

    def test_add_provider1(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "state": "present",
                "provider_state": "add",
                "auth_providers": [
                    {
                        "provider_name": "System",
                        "provider_type": "file",
                        "priority": None,
                    }
                ],
            },
        )
        provider1 = MockAccessZoneApi.ProviderSummary(
            id="test_id", name="System", type="file"
        )
        provider_summary = MagicMock(spec=MockAccessZoneApi.ProviderSummary)
        provider_summary.provider_instances = [provider1]
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.api_auth.get_providers_summary = MagicMock(
            return_value=provider_summary
        )
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_add_provider2(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "state": "present",
                "provider_state": "add",
                "auth_providers": [
                    {
                        "provider_name": "LDAP",
                        "provider_type": "ldap",
                        "priority": 2,
                    },
                    {
                        "provider_name": "ADS",
                        "provider_type": "ads",
                        "priority": 1,
                    },
                ],
            },
        )
        provider1 = MockAccessZoneApi.ProviderSummary(
            id="ldap:ansildap", name="LDAP", type="ldap"
        )
        provider2 = MockAccessZoneApi.ProviderSummary(
            id="test_ad_provider", name="ADS", type="ads"
        )
        provider_summary = MagicMock(spec=MockAccessZoneApi.ProviderSummary)
        provider_summary.provider_instances = [provider1, provider2]
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.api_auth.get_providers_summary = MagicMock(
            return_value=provider_summary
        )
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_add_provider_exception(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "state": "present",
                "provider_state": "add",
                "auth_providers": [
                    {
                        "provider_name": "System",
                        "provider_type": "file",
                        "priority": None,
                    }
                ],
            },
        )
        provider1 = MockAccessZoneApi.ProviderSummary(
            id="test_id", name="System", type="file"
        )
        provider_summary = MagicMock(spec=MockAccessZoneApi.ProviderSummary)
        provider_summary.provider_instances = [provider1]
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.api_auth.get_providers_summary = MagicMock(
            return_value=provider_summary
        )
        powerscale_module_mock.reorder_auth_providers = MagicMock(
            side_effect=MockApiException
        )
        self.capture_fail_json_method(
            MockAccessZoneApi.get_error_message(
                "add_provider_exception", az_name="testaz"
            ),
            powerscale_module_mock,
            "perform_module_operation",
        )

    def test_remove_provider_type_no_exist_exception(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "state": "present",
                "provider_state": "remove",
                "auth_providers": [
                    {"provider_name": "System", "provider_type": "file"}
                ],
            },
        )
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        self.capture_fail_json_method(
            MockAccessZoneApi.get_error_message(
                "provider_type_no_exist_exception", az_name="testaz"
            ),
            powerscale_module_mock,
            "perform_module_operation",
        )

    def test_remove_provider(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "state": "present",
                "provider_state": "remove",
                "auth_providers": [
                    {"provider_name": "ansildap", "provider_type": "ldap"}
                ],
            },
        )
        provider1 = MockAccessZoneApi.ProviderSummary(
            id="ldap:ansildap", name="ansildap", type="ldap"
        )
        provider_summary = MagicMock(spec=MockAccessZoneApi.ProviderSummary)
        provider_summary.provider_instances = [provider1]
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.api_auth.get_providers_summary = MagicMock(
            return_value=provider_summary
        )
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_modify_smb(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": {
                    "create_permissions": "default acl",
                    "directory_create_mask": "777",
                    "directory_create_mode": "700",
                    "file_create_mask": "700",
                    "file_create_mode": "100",
                    "access_based_enumeration": True,
                    "access_based_enumeration_root_only": True,
                    "ntfs_acl_support": True,
                    "oplocks": True,
                },
                "nfs": None,
                "state": "present",
            },
        )
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_modify_smb_exception(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": {
                    "create_permissions": "default acl",
                    "directory_create_mask": "777",
                    "directory_create_mode": "700",
                    "file_create_mask": "700",
                    "file_create_mode": "100",
                    "access_based_enumeration": True,
                    "access_based_enumeration_root_only": True,
                    "ntfs_acl_support": True,
                    "oplocks": True,
                },
                "nfs": None,
                "state": "present",
            },
        )
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.api_protocol.update_smb_settings_share = MagicMock(
            side_effect=MockApiException
        )
        self.capture_fail_json_method(
            MockAccessZoneApi.get_error_message(
                "modify_smb_exception", az_name="testaz"
            ),
            powerscale_module_mock,
            "perform_module_operation",
        )

    def test_modify_smb_conversion_exception(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": {
                    "create_permissions": "default acl",
                    "directory_create_mask": "xxx",
                    "directory_create_mode": "700",
                    "file_create_mask": "700",
                    "file_create_mode": "100",
                    "access_based_enumeration": True,
                    "access_based_enumeration_root_only": True,
                    "ntfs_acl_support": True,
                    "oplocks": True,
                },
                "nfs": None,
                "state": "present",
            },
        )
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.api_protocol.update_smb_settings_share = MagicMock(
            side_effect=MockApiException
        )
        self.capture_fail_json_method(
            MockAccessZoneApi.get_error_message("modify_smb_conversion_exception"),
            powerscale_module_mock,
            "perform_module_operation",
        )

    def test_modify_nfs(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": {
                    "commit_asynchronous": False,
                    "nfsv4_allow_numeric_ids": False,
                    "nfsv4_domain": "localhost",
                    "nfsv4_no_domain": False,
                    "nfsv4_no_domain_uids": False,
                    "nfsv4_no_names": False,
                },
                "state": "present",
            },
        )
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_modify_nfs_exception(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": {
                    "commit_asynchronous": False,
                    "nfsv4_allow_numeric_ids": False,
                    "nfsv4_domain": "localhost",
                    "nfsv4_no_domain": False,
                    "nfsv4_no_domain_uids": False,
                    "nfsv4_no_names": False,
                },
                "state": "present",
            },
        )
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.api_protocol.update_nfs_settings_export = MagicMock(
            side_effect=MockApiException
        )
        self.capture_fail_json_method(
            MockAccessZoneApi.get_error_message(
                "modify_nfs_exception", az_name="testaz"
            ),
            powerscale_module_mock,
            "perform_module_operation",
        )

    def test_modify_smb_and_nfs(self, powerscale_module_mock):
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": {
                    "access_based_enumeration": False,
                    "access_based_enumeration_root_only": False,
                    "ntfs_acl_support": False,
                    "oplocks": False,
                },
                "nfs": {
                    "commit_asynchronous": True,
                    "nfsv4_no_names": False,
                },
                "state": "present",
            },
        )
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(MockAccessZoneApi.ACCESS_ZONE_DETAILS_1)
        )
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    # ------------------------------------------------------------------
    # Story-74631-part1 Phase 3/6 (ER FR-3.3, FR-6, FR-7): check-mode
    # safety and structured diff for accesszone.
    # ------------------------------------------------------------------

    def test_create_access_zone_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: create in check mode makes no write call, changed=True."""
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "state": "present",
                "create_path": True,
                "provider_state": "add",
                "auth_providers": [
                    {"provider_name": "System", "provider_type": "file"}
                ],
            },
        )
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_details = MagicMock(return_value=None)
        # Fresh mock: the SDK API instances are process-wide singletons under
        # this test harness (utils.isi_sdk is a module-level MagicMock), so a
        # prior test's call_count would otherwise leak into assert_not_called().
        powerscale_module_mock.api_instance.create_zone = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.api_instance.create_zone.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_delete_access_zone_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: delete in check mode makes no write call, changed=True."""
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "state": "absent",
            },
        )
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT)
        )
        powerscale_module_mock.api_instance.delete_zone = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.api_instance.delete_zone.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_modify_smb_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: smb update in check mode makes no write call, changed=True."""
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": {
                    "create_permissions": "default acl",
                    "directory_create_mask": "777",
                    "directory_create_mode": "700",
                    "file_create_mask": "700",
                    "file_create_mode": "100",
                    "access_based_enumeration": True,
                    "access_based_enumeration_root_only": True,
                    "ntfs_acl_support": True,
                    "oplocks": True,
                },
                "nfs": None,
                "state": "present",
            },
        )
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT)
        )
        powerscale_module_mock.api_protocol.update_smb_settings_share = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.api_protocol.update_smb_settings_share.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_modify_nfs_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: nfs update in check mode makes no write call, changed=True."""
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": {
                    "commit_asynchronous": False,
                    "nfsv4_allow_numeric_ids": False,
                    "nfsv4_domain": "localhost",
                    "nfsv4_no_domain": False,
                    "nfsv4_no_domain_uids": False,
                    "nfsv4_no_names": False,
                },
                "state": "present",
            },
        )
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT)
        )
        powerscale_module_mock.api_protocol.update_nfs_settings_export = MagicMock()
        powerscale_module_mock.api_protocol.update_nfs_settings_zone = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.api_protocol.update_nfs_settings_export.assert_not_called()
        powerscale_module_mock.api_protocol.update_nfs_settings_zone.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_add_provider_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: provider add in check mode makes no write call, changed=True."""
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "state": "present",
                "provider_state": "add",
                "auth_providers": [
                    {
                        "provider_name": "LDAP",
                        "provider_type": "ldap",
                        "priority": 2,
                    }
                ],
            },
        )
        powerscale_module_mock.module.check_mode = True
        provider1 = MockAccessZoneApi.ProviderSummary(
            id="ldap:ansildap2", name="LDAP", type="ldap"
        )
        provider_summary = MagicMock(spec=MockAccessZoneApi.ProviderSummary)
        provider_summary.provider_instances = [provider1]
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT)
        )
        powerscale_module_mock.api_auth.get_providers_summary = MagicMock(
            return_value=provider_summary
        )
        powerscale_module_mock.api_instance.update_zone = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.api_instance.update_zone.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_compliant_state_check_mode_no_change(self, powerscale_module_mock):
        """AC-003: compliant state in check mode reports changed=False."""
        self.set_module_params(
            self.get_access_zone_args,
            {"az_name": "testaz", "smb": None, "nfs": None, "state": "present"},
        )
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.api_instance.get_zone().to_dict = MagicMock(
            return_value=copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT)
        )
        powerscale_module_mock.api_protocol.get_nfs_settings_export().to_dict = (
            MagicMock(return_value=copy.deepcopy(_NFS_EXPORT_SETTINGS_SNAPSHOT))
        )
        powerscale_module_mock.api_protocol.get_nfs_settings_zone().to_dict = MagicMock(
            return_value=copy.deepcopy(_NFS_ZONE_SETTINGS_SNAPSHOT)
        )
        powerscale_module_mock.api_protocol.get_smb_settings_share().to_dict = (
            MagicMock(return_value=copy.deepcopy(_SMB_SHARE_SETTINGS_SNAPSHOT))
        )
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is False

    def test_diff_on_create(self, powerscale_module_mock):
        """AC-004/AC-005: create diff has before={} and the create params in after."""
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "state": "present",
                "create_path": True,
            },
        )
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.get_details = MagicMock(
            side_effect=[
                None,
                copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT),
                copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT),
            ]
        )
        powerscale_module_mock.api_instance.create_zone = MagicMock(
            return_value=MockSDKResponse(
                copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT)["zones"][0]
            )
        )
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result["diff"]["before"] == {}
        assert result["diff"]["after"]["name"] == "testaz"
        # Story-74631-part2 AC-006: check_mode defaults to False in this
        # fixture (powerscale_unit_base.py), so this is also an
        # execution-mode-diff case -- the real write call happens AND the
        # diff is still returned.
        powerscale_module_mock.api_instance.create_zone.assert_called()
        assert result["changed"] is True

    def test_diff_on_delete(self, powerscale_module_mock):
        """AC-004/AC-005: delete diff has after={} and before populated."""
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": None,
                "nfs": None,
                "state": "absent",
            },
        )
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT)
        )
        powerscale_module_mock.api_instance.delete_zone = MagicMock(return_value=None)
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result["diff"]["after"] == {}
        assert result["diff"]["before"] != {}

    def test_diff_on_smb_update_only_differing_keys(self, powerscale_module_mock):
        """AC-004/AC-005: smb update diff shows only differing keys."""
        self.set_module_params(
            self.get_access_zone_args,
            {
                "az_name": "testaz",
                "groupnet": "groupnet1",
                "path": "/ifs",
                "smb": {
                    "access_based_enumeration": True,
                },
                "nfs": None,
                "state": "present",
            },
        )
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.get_details = MagicMock(
            return_value=copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT)
        )
        powerscale_module_mock.api_protocol.update_smb_settings_share = MagicMock(
            return_value=None
        )
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result["diff"]["before"]["access_based_enumeration"] is False
        assert result["diff"]["after"]["access_based_enumeration"] is True

    def test_no_change_produces_empty_diff(self, powerscale_module_mock):
        """AC-005: no change means diff before == after == {}."""
        self.set_module_params(
            self.get_access_zone_args,
            {"az_name": "testaz", "smb": None, "nfs": None, "state": "present"},
        )
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.api_instance.get_zone().to_dict = MagicMock(
            return_value=copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT)
        )
        powerscale_module_mock.api_protocol.get_nfs_settings_export().to_dict = (
            MagicMock(return_value=copy.deepcopy(_NFS_EXPORT_SETTINGS_SNAPSHOT))
        )
        powerscale_module_mock.api_protocol.get_nfs_settings_zone().to_dict = MagicMock(
            return_value=copy.deepcopy(_NFS_ZONE_SETTINGS_SNAPSHOT)
        )
        powerscale_module_mock.api_protocol.get_smb_settings_share().to_dict = (
            MagicMock(return_value=copy.deepcopy(_SMB_SHARE_SETTINGS_SNAPSHOT))
        )
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result["diff"]["before"] == {}
        assert result["diff"]["after"] == {}

    def test_diff_mode_disabled_emits_no_diff_key(self, powerscale_module_mock):
        """AC-005: when diff mode is disabled, no 'diff' key appears in result."""
        self.set_module_params(
            self.get_access_zone_args,
            {"az_name": "testaz", "smb": None, "nfs": None, "state": "present"},
        )
        powerscale_module_mock.module._diff = False
        powerscale_module_mock.api_instance.get_zone().to_dict = MagicMock(
            return_value=copy.deepcopy(_ACCESS_ZONE_DETAILS_1_SNAPSHOT)
        )
        powerscale_module_mock.api_protocol.get_nfs_settings_export().to_dict = (
            MagicMock(return_value=copy.deepcopy(_NFS_EXPORT_SETTINGS_SNAPSHOT))
        )
        powerscale_module_mock.api_protocol.get_nfs_settings_zone().to_dict = MagicMock(
            return_value=copy.deepcopy(_NFS_ZONE_SETTINGS_SNAPSHOT)
        )
        powerscale_module_mock.api_protocol.get_smb_settings_share().to_dict = (
            MagicMock(return_value=copy.deepcopy(_SMB_SHARE_SETTINGS_SNAPSHOT))
        )
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert "diff" not in result
