# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2022-2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for filesystem module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
from mock.mock import MagicMock

from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_sdk_response import MockSDKResponse
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils
from ansible.module_utils import basic

from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.powerscale_unit_base import \
    PowerScaleUnitBase

basic.AnsibleModule = MagicMock()

from ansible_collections.dellemc.powerscale.plugins.modules.filesystem import FileSystem
from ansible_collections.dellemc.powerscale.plugins.modules.filesystem import FilesystemHandler
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_filesystem_api \
    import MockFileSystemApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_api_exception \
    import MockApiException


class TestFileSystem(PowerScaleUnitBase):
    get_filesystem_args = {'path': None,
                           'access_zone': None,
                           'owner': None,
                           'group': None,
                           'access_control': None,
                           'access_control_rights': None,
                           'access_control_rights_state': None,
                           'recursive': None,
                           'recursive_force_delete': None,
                           'quota': None,
                           'list_snapshots': None,
                           'state': None
                           }
    path1 = "/ifs/ATest3"

    @pytest.fixture
    def module_object(self):
        return FileSystem

    @pytest.fixture(autouse=True)
    def reset_filesystem_args(self):
        """Reset the shared get_filesystem_args dict before each test to prevent state leakage."""
        TestFileSystem.get_filesystem_args = {
            'path': None,
            'access_zone': None,
            'owner': None,
            'group': None,
            'access_control': None,
            'access_control_rights': None,
            'access_control_rights_state': None,
            'recursive': None,
            'recursive_force_delete': None,
            'quota': None,
            'list_snapshots': None,
            'state': None
        }

    @pytest.fixture(autouse=True)
    def inject_attributes(self, powerscale_module_mock):
        powerscale_module_mock.namespace_api = MagicMock()
        powerscale_module_mock.quota_api = MagicMock()
        powerscale_module_mock.protocol_api = MagicMock()
        powerscale_module_mock.auth_api = MagicMock()
        powerscale_module_mock.zone_summary_api = MagicMock()

    def test_get_file_system_404(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {
                                   "group": {
                                       "name": "group_test",
                                   },
                                   "owner": {
                                       "name": "owner_test",
                                   },
                                   "path": self.path1,
                                   "access_control": "private",
                                   "access_zone": "System",
                                   "state": "present"})
        powerscale_module_mock.namespace_api.get_directory_metadata = MagicMock(side_effect=MockApiException(404))
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        powerscale_module_mock.namespace_api.get_directory_metadata.assert_called()

    def test_delete_file_system(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "recursive_force_delete": True, "access_zone": "System", "state": "absent"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.protocol_api.list_nfs_exports = MagicMock(
            return_value=MockSDKResponse(MockFileSystemApi.EMPTY_NFS_EXPORTS))
        powerscale_module_mock.protocol_api.list_smb_shares = MagicMock(
            return_value=MockSDKResponse(MockFileSystemApi.EMPTY_SMB_SHARES))
        powerscale_module_mock.module.check_mode = False
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed']
        powerscale_module_mock.namespace_api.delete_directory.assert_called()

    def test_delete_file_system_check_mode(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1, "recursive_force_delete": True, "access_zone": "System",
                                "state": "absent"})
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.protocol_api.list_nfs_exports = MagicMock(
            return_value=MockSDKResponse(MockFileSystemApi.EMPTY_NFS_EXPORTS))
        powerscale_module_mock.protocol_api.list_smb_shares = MagicMock(
            return_value=MockSDKResponse(MockFileSystemApi.EMPTY_SMB_SHARES))
        powerscale_module_mock.module.check_mode = True
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed']

    def test_delete_file_system_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "recursive_force_delete": True, "access_zone": "System", "state": "absent"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.protocol_api.list_nfs_exports = MagicMock(side_effect=MockApiException)
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'delete_filesystem_exception'), FilesystemHandler)

    def test_delete_file_system_with_export_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update(
            {"path": self.path1, "recursive_force_delete": True, "access_zone": "System", "state": "absent"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.protocol_api.list_smb_shares = MagicMock(
            return_value=MockSDKResponse(MockFileSystemApi.EMPTY_SMB_SHARES))
        powerscale_module_mock.module.check_mode = False
        self.capture_fail_json_call(MockFileSystemApi.get_error_responses(
            "delete_file_system_with_export_exception"), FilesystemHandler)

    def test_delete_file_system_nfs_export_lookup_not_found(self, powerscale_module_mock):
        # A "not found" response from the NFS export lookup itself (STATUS_NOT_FOUND /
        # 0xc0000225) is deterministic, not transient: it must be treated as "no exports
        # exist" on the first attempt, with no retry/backoff delay, and deletion should
        # proceed.
        self.get_filesystem_args.update(
            {"path": self.path1, "recursive_force_delete": True, "access_zone": "System", "state": "absent"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.protocol_api.list_nfs_exports = MagicMock(
            side_effect=MockApiException(404, "STATUS_NOT_FOUND (0xc0000225)"))
        powerscale_module_mock.protocol_api.list_smb_shares = MagicMock(
            return_value=MockSDKResponse(MockFileSystemApi.EMPTY_SMB_SHARES))
        powerscale_module_mock.module.check_mode = False
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed']
        powerscale_module_mock.namespace_api.delete_directory.assert_called()
        # exactly one lookup attempt - no retry
        assert powerscale_module_mock.protocol_api.list_nfs_exports.call_count == 1

    def test_delete_file_system_smb_share_lookup_not_found(self, powerscale_module_mock):
        # Same "not found" handling for the SMB share lookup.
        self.get_filesystem_args.update(
            {"path": self.path1, "recursive_force_delete": True, "access_zone": "System", "state": "absent"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.protocol_api.list_nfs_exports = MagicMock(
            return_value=MockSDKResponse(MockFileSystemApi.EMPTY_NFS_EXPORTS))
        powerscale_module_mock.protocol_api.list_smb_shares = MagicMock(
            side_effect=MockApiException(404, "STATUS_NOT_FOUND (0xc0000225)"))
        powerscale_module_mock.module.check_mode = False
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed']
        powerscale_module_mock.namespace_api.delete_directory.assert_called()
        # exactly one lookup attempt - no retry
        assert powerscale_module_mock.protocol_api.list_smb_shares.call_count == 1

    def test_delete_file_system_with_unrelated_smb_shares(self, powerscale_module_mock):
        # Regression: deletion must succeed when the access zone has SMB shares
        # that do NOT match the path being deleted.  Before the fix,
        # _check_smb_shares raised UnboundLocalError because fail_json was
        # outside the 'if share path matches' block.
        self.get_filesystem_args.update(
            {"path": self.path1, "recursive_force_delete": True, "access_zone": "System", "state": "absent"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.protocol_api.list_nfs_exports = MagicMock(
            return_value=MockSDKResponse(MockFileSystemApi.EMPTY_NFS_EXPORTS))
        powerscale_module_mock.protocol_api.list_smb_shares = MagicMock(
            return_value=MockSDKResponse(MockFileSystemApi.SMB_SHARES_UNRELATED))
        powerscale_module_mock.module.check_mode = False
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed']
        powerscale_module_mock.namespace_api.delete_directory.assert_called()

    def test_delete_file_system_with_matching_smb_share(self, powerscale_module_mock):
        # Regression: deletion must still fail when a matching SMB share exists
        # (even if other unrelated shares are also present).
        self.get_filesystem_args.update(
            {"path": self.path1, "recursive_force_delete": True, "access_zone": "System", "state": "absent"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.protocol_api.list_nfs_exports = MagicMock(
            return_value=MockSDKResponse(MockFileSystemApi.EMPTY_NFS_EXPORTS))
        powerscale_module_mock.protocol_api.list_smb_shares = MagicMock(
            return_value=MockSDKResponse(MockFileSystemApi.SMB_SHARES_MATCHING))
        powerscale_module_mock.module.check_mode = False
        self.capture_fail_json_call(
            "The Filesystem path ifs/ATest3 has SMB Shares. Hence, deleting this directory is not safe",
            FilesystemHandler)

    def test_create_file_system_with_access_control_rights(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "owner": {"name": "test"}, "group": {"name": "group_test"},
                                         "access_control_rights":
                                             {"access_rights": ["dir_gen_all"], "inherit_flags": "container_inherit",
                                              "access_type": "allow",
                                              "trustee": {"name": "test_user", "type": "user",
                                                          "provider_type": "local"}},
                                         "access_zone": "System", "state": "present",
                                         "access_control_rights_state": "add"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.module.params = self.get_filesystem_args
        utils.get_acl_object = MagicMock()
        powerscale_module_mock.get_filesystem = MagicMock(return_value=None)
        powerscale_module_mock.get_acl_object = MagicMock(return_value=True)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
               and powerscale_module_mock.module.exit_json.call_args[1]['create_filesystem']

    def test_create_file_system_with_access_control_rights_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "owner": {"name": "test"}, "group": {"name": "group_test"},
                                         "access_control_rights":
                                             {"access_rights": ["dir_gen_all"], "inherit_flags": "container_inherit",
                                              "access_type": "allow",
                                              "trustee": {"name": "test_user", "type": "test",
                                                          "provider_type": "local"}},
                                         "access_zone": "System", "state": "present",
                                         "access_control_rights_state": "add"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.module.params = self.get_filesystem_args
        utils.get_acl_object = MagicMock()
        powerscale_module_mock.get_filesystem = MagicMock(return_value=None)
        powerscale_module_mock.get_acl_object = MagicMock(return_value=True)
        powerscale_module_mock.auth_api.get_auth_wellknowns = MagicMock(side_effect=MockApiException)
        self.capture_fail_json_call(MockFileSystemApi.get_error_responses(
            "create_file_system_with_access_control_rights_exception"
        ), FilesystemHandler)

    def test_get_acl_object_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "owner": {"name": "test"}, "group": {"name": "group_test"},
                                         "access_control_rights":
                                             {"access_rights": ["dir_gen_all"], "inherit_flags": "container_inherit",
                                              "access_type": "allow",
                                              "trustee": {"name": "test_user", "type": "user",
                                                          "provider_type": "local"}},
                                         "access_zone": "System", "state": "present",
                                         "access_control_rights_state": "add"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.module.params = self.get_filesystem_args
        utils.get_acl_object = MagicMock(side_effect=MockApiException)
        powerscale_module_mock.get_filesystem = MagicMock(return_value=None)
        powerscale_module_mock.get_acl_object = MagicMock(return_value=True)
        self.capture_fail_json_call(MockFileSystemApi.get_error_responses(
            'get_acl_object_exception'), FilesystemHandler)

    def test_create_file_system_with_access_control_private_read(self, powerscale_module_mock):
        self.get_filesystem_args.update(
            {
                "path": self.path1,
                "owner": {"name": "test"},
                "quota": {
                    "thresholds_on": "fs_logical_size",
                    "soft_limit_size": 5,
                    "hard_limit_size": 10,
                    "cap_unit": "GB",
                    "container": True,
                    "quota_state": "present",
                },
                "access_control": "private_read",
                "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_filesystem = MagicMock(return_value=None)
        powerscale_module_mock.get_acl_object = MagicMock(return_value=True)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
               and powerscale_module_mock.module.exit_json.call_args[1]['create_filesystem']

    def test_create_quota_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update(
            {
                "path": self.path1,
                "owner": {"name": "test"},
                "quota": {
                    "thresholds_on": "fs_logical_size",
                    "soft_limit_size": 5,
                    "hard_limit_size": 10,
                    "cap_unit": "GB",
                    "container": True,
                    "quota_state": "present",
                },
                "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_filesystem = MagicMock(return_value=None)
        powerscale_module_mock.get_acl_object = MagicMock(return_value=True)
        powerscale_module_mock.quota_api.create_quota_quota = MagicMock(side_effect=MockApiException)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'create_quota_exception'), FilesystemHandler)

    def test_access_control_private_response(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control": "private", "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_acl = MagicMock(
            return_value=MockFileSystemApi.get_acl_response())
        modified_acl = MockFileSystemApi.get_acl_response()
        modified_acl['mode'] = '0770'
        powerscale_module_mock.get_acl = MagicMock(return_value=modified_acl)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert not powerscale_module_mock.module.exit_json.call_args[1]['changed']

    def test_access_control_private_read_response(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control": "private_read", "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        modified_acl = MockFileSystemApi.get_acl_response()
        modified_acl['mode'] = '0550'
        powerscale_module_mock.get_acl = MagicMock(return_value=modified_acl)
        powerscale_module_mock.get_acl_object = MagicMock(return_value=True)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert not powerscale_module_mock.module.exit_json.call_args[1]['changed']

    def test_access_control_public_read_response(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control": "public_read", "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        modified_acl = MockFileSystemApi.get_acl_response()
        modified_acl['mode'] = '0775'
        powerscale_module_mock.get_acl = MagicMock(return_value=modified_acl)
        powerscale_module_mock.get_acl_object = MagicMock(return_value=True)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert not powerscale_module_mock.module.exit_json.call_args[1]['changed']

    def test_access_control_public_read_write_response(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control": "public_read_write", "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        modified_acl = MockFileSystemApi.get_acl_response()
        modified_acl['mode'] = '0777'
        powerscale_module_mock.get_acl = MagicMock(return_value=modified_acl)
        powerscale_module_mock.get_acl_object = MagicMock(return_value=True)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert not powerscale_module_mock.module.exit_json.call_args[1]['changed']

    def test_modify_file_system_with_access_control_public(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control": "0777", "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        modified_acl = MockFileSystemApi.get_acl_response()
        modified_acl['authoritative'] = 'mode'
        powerscale_module_mock.get_acl = MagicMock(return_value=modified_acl)
        powerscale_module_mock.get_acl_object = MagicMock(return_value=True)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
               and powerscale_module_mock.module.exit_json.call_args[1]['modify_filesystem']

    def test_check_acl_modified_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_control": "0777", "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_acl = MagicMock(
            return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.get_acl_posix = MagicMock(side_effect=MockApiException)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'check_acl_modified_exception'), FilesystemHandler)

    def test_create_file_system_with_check_mode(self, powerscale_module_mock):
        self.get_filesystem_args.update(
            {
                "path": self.path1,
                "owner": {"name": "test"},
                "group": {"name": "group_test", "provider_type": "ldap"},
                "access_control_rights": {
                    "access_rights": ["dir_gen_all"],
                    "inherit_flags": "container_inherit",
                    "access_type": "allow",
                    "trustee": {
                        "name": "test_user",
                        "type": "user",
                        "provider_type": "local"
                    }
                },
                "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.namespace_api.get_filesystem = MagicMock(return_value={})
        powerscale_module_mock.get_acl_object = MagicMock()
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed']

    def test_modify_acl(self, powerscale_module_mock):
        self.get_filesystem_args.update(
            {
                "path": self.path1,
                "owner": {"name": "test"},
                "group": {"name": "group_test", "provider_type": "ldap"},
                "access_control_rights": {
                    "access_rights": ["dir_gen_all"],
                    "inherit_flags": "container_inherit",
                    "access_type": "allow",
                    "trustee": {
                        "name": "test_user_new",
                        "type": "user",
                        "provider_type": "local"
                    }
                },
                "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.namespace_api.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_acl = MagicMock(
            return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.get_trustee_id = MagicMock(
            return_value="id:2000")
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
               and powerscale_module_mock.module.exit_json.call_args[1]['modify_filesystem']

    def test_modify_acl_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update(
            {
                "path": self.path1,
                "owner": {"name": "test"},
                "group": {"name": "group_test", "provider_type": "ldap"},
                "access_control": None,
                "access_control_rights": {
                    "access_rights": ["dir_gen_all"],
                    "inherit_flags": "container_inherit",
                    "access_type": "allow",
                    "trustee": {
                        "name": "test_user",
                        "type": "user",
                        "provider_type": "local"
                    }
                },
                "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        utils.get_acl_object = MagicMock()
        powerscale_module_mock.namespace_api.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_acl = MagicMock(
            return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.get_trustee_id = MagicMock(
            return_value="id:2000")
        powerscale_module_mock.is_owner_modified = MagicMock(
            return_value=True)
        powerscale_module_mock.is_group_modified = MagicMock(
            return_value=True)
        powerscale_module_mock.namespace_api.set_acl = MagicMock(side_effect=MockApiException)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'modify_acl_exception'), FilesystemHandler)

    def test_modify_acl_posix_exception(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {
                                   "path": self.path1,
                                   "owner": {"name": "test"},
                                   "group": {"name": "group_test", "provider_type": "ldap"},
                                   "access_control": "0775",
                                   "access_control_rights": {
                                       "access_rights": ["dir_gen_all"],
                                       "inherit_flags": "container_inherit",
                                       "access_type": "allow",
                                       "trustee": {
                                           "name": "test_user",
                                           "type": "user",
                                           "provider_type": "local"
                                       }
                                   },
                                   "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        powerscale_module_mock.module.check_mode = False
        utils.get_acl_object = MagicMock()
        powerscale_module_mock.namespace_api.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        acl_resp = MockFileSystemApi.get_acl_response()
        acl_resp['authoritative'] = 'mode'
        acl_resp['mode'] = '0777'
        powerscale_module_mock.get_acl = MagicMock(
            return_value=acl_resp)
        powerscale_module_mock.get_trustee_id = MagicMock(
            return_value="id:2000")
        powerscale_module_mock.is_owner_modified = MagicMock(
            return_value=True)
        powerscale_module_mock.is_group_modified = MagicMock(
            return_value=True)
        powerscale_module_mock.namespace_api.set_acl = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'modify_acl_posix_exception'), FilesystemHandler)

    def test_modify_acl_posix_not_allowed_exception(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {
                                   "path": self.path1,
                                   "owner": {"name": "test"},
                                   "group": {"name": "group_test", "provider_type": "ldap"},
                                   "access_control": "0775",
                                   "access_control_rights": {
                                       "access_rights": ["dir_gen_all"],
                                       "inherit_flags": "container_inherit",
                                       "access_type": "allow",
                                       "trustee": {
                                           "name": "test_user",
                                           "type": "user",
                                           "provider_type": "local"
                                       }
                                   },
                                   "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        powerscale_module_mock.module.check_mode = False
        utils.get_acl_object = MagicMock()
        powerscale_module_mock.namespace_api.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        acl_resp = MockFileSystemApi.get_acl_response()
        powerscale_module_mock.get_acl = MagicMock(
            return_value=acl_resp)
        powerscale_module_mock.get_trustee_id = MagicMock(
            return_value="id:2000")
        powerscale_module_mock.is_owner_modified = MagicMock(
            return_value=True)
        powerscale_module_mock.is_group_modified = MagicMock(
            return_value=True)
        powerscale_module_mock.namespace_api.set_acl = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'modify_acl_posix_exception'), FilesystemHandler)

    def test_is_owner_modified_exception(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {
                                   "path": self.path1,
                                   "owner": {"name": "test"},
                                   "group": {"name": "group_test", "provider_type": "ldap"},
                                   "access_control": "0775",
                                   "access_control_rights": {
                                       "access_rights": ["dir_gen_all"],
                                       "inherit_flags": "container_inherit",
                                       "access_type": "allow",
                                       "trustee": {
                                           "name": "test_user",
                                           "type": "user",
                                           "provider_type": "local"
                                       }
                                   },
                                   "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_owner_id = MagicMock(
            side_effect=MockApiException)
        powerscale_module_mock.namespace_api.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'is_owner_modified_exception'), FilesystemHandler)

    def test_is_group_modified_exception(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {
                                   "path": self.path1,
                                   "owner": {"name": "test"},
                                   "group": {"name": "group_test", "provider_type": "ldap"},
                                   "access_control": "0775",
                                   "access_control_rights": {
                                       "access_rights": ["dir_gen_all"],
                                       "inherit_flags": "container_inherit",
                                       "access_type": "allow",
                                       "trustee": {
                                           "name": "test_user",
                                           "type": "user",
                                           "provider_type": "local"
                                       }
                                   },
                                   "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_group_id = MagicMock(side_effect=MockApiException)
        powerscale_module_mock.namespace_api.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'is_group_modified_exception'), FilesystemHandler)

    def test_get_owner_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "owner": {"name": "test"}, "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_acl = MagicMock(
            return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.auth_api.get_auth_user = MagicMock(side_effect=MockApiException)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'get_owner_id_exception'), FilesystemHandler)

    def test_modify_owner_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "owner": {"name": "test"}, "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_acl = MagicMock(
            return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.namespace_api.set_acl = MagicMock(side_effect=MockApiException)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'modify_owner_exception'), FilesystemHandler)

    def test_create_file_system_exception(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1, "owner": {"name": "test"}, "group": {"name": "group_test"},
                                "access_control_rights":
                                {"access_rights": ["dir_gen_all"], "inherit_flags": "container_inherit",
                                   "access_type": "allow",
                                   "trustee": {"name": "test_user", "type": "user",
                                               "provider_type": "local"}},
                                   "access_zone": "System", "state": "present",
                                   "access_control_rights_state": "add"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=None)
        powerscale_module_mock.get_owner_id = MagicMock()
        powerscale_module_mock.isi_sdk.NamespaceAcl = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'create_file_system_exception'), FilesystemHandler)

    def test_create_file_system_wo_owner_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=None)
        powerscale_module_mock.get_owner_id = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'create_file_system_wo_owner_exception'), FilesystemHandler)

    def test_create_file_system_wo_owner_name_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "owner": {"provider_type": "nis"}, "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=None)
        powerscale_module_mock.get_owner_id = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'create_file_system_wo_owner_name_exception'), FilesystemHandler)

    def test_modify_file_system_wo_owner_name_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "owner": {"provider_type": "nis"}, "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_owner_id = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'create_file_system_wo_owner_name_exception'), FilesystemHandler)

    def test_create_file_system_wo_group_name_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update(
            {
                "path": self.path1,
                "owner": {"name": "test"},
                "group": {"provider_type": "ads"},
                "access_zone": "System", "state": "present"
            })
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=None)
        powerscale_module_mock.get_acl_object = MagicMock()
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'create_file_system_wo_group_name_exception'), FilesystemHandler)

    def test_modify_file_system_wo_group_name_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "group": {"provider_type": "ads"}, "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.namespace_api.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_acl_object = MagicMock()
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'create_file_system_wo_group_name_exception'), FilesystemHandler)

    def test_get_file_system_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.namespace_api.get_directory_metadata = MagicMock(side_effect=MockApiException)
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'get_filesystem_exception'), FilesystemHandler)

    def test_get_file_system_non_system_az(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "access_zone": "sample_zone", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.namespace_api.get_directory_metadata.to_dict = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.zone_summary_api.get_zones_summary_zone.to_dict = MagicMock(
            return_value=MockFileSystemApi.ZONE_PATH)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        powerscale_module_mock.zone_summary_api.get_zones_summary_zone.assert_called()

    def test_get_zone_path_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "access_zone": "sample_zone1", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.zone_summary_api.get_zones_summary_zone = MagicMock(side_effect=MockApiException)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'get_zone_path_exception'), FilesystemHandler)

    def test_get_acl_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.namespace_api.get_acl = MagicMock(side_effect=MockApiException)
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'get_acl_exception'), FilesystemHandler)

    def test_update_quota_advisory(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": None,
                                             "soft_limit_size": 2,
                                             "hard_limit_size": 8,
                                             "advisory_limit_size": 7,
                                             "cap_unit": "MB",
                                             "container": False,
                                             "quota_state": "present",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_quota = MagicMock(
            return_value=MockFileSystemApi.QUOTA_DETAILS_0)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
               and powerscale_module_mock.module.exit_json.call_args[1]['modify_filesystem']

    def test_update_quota_soft(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": None,
                                             "soft_limit_size": 2,
                                             "hard_limit_size": None,
                                             "advisory_limit_size": None,
                                             "cap_unit": "MB",
                                             "container": False,
                                             "quota_state": "present",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_quota = MagicMock(
            return_value=MockFileSystemApi.QUOTA_DETAILS_0)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
               and powerscale_module_mock.module.exit_json.call_args[1]['modify_filesystem']

    def test_update_quota_hard(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": None,
                                             "soft_limit_size": None,
                                             "hard_limit_size": 8,
                                             "advisory_limit_size": None,
                                             "cap_unit": "MB",
                                             "container": False,
                                             "quota_state": "present",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_quota = MagicMock(
            return_value=MockFileSystemApi.QUOTA_DETAILS_0)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
               and powerscale_module_mock.module.exit_json.call_args[1]['modify_filesystem']

    def test_update_quota_exception(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_zone": "System",
                                "quota": {
                                    "thresholds_on": "fs_logical_size",
                                    "soft_limit_size": None,
                                    "hard_limit_size": None,
                                    "advisory_limit_size": 7,
                                    "cap_unit": None,
                                    "container": None,
                                    "quota_state": "present",
                                },
                                "list_snapshots": True,
                                "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.quota_api.update_quota_quota = MagicMock(side_effect=MockApiException)
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'update_quota_error_exception'), FilesystemHandler)

    def test_update_include_snap_data_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "include_snap_data": True,
                                             "thresholds_on": None,
                                             "soft_limit_size": None,
                                             "hard_limit_size": None,
                                             "advisory_limit_size": 7,
                                             "cap_unit": None,
                                             "container": None,
                                             "quota_state": "present",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(
            return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_quota = MagicMock(
            return_value=MockFileSystemApi.QUOTA_DETAILS_0)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'update_include_snap_data_exception'), FilesystemHandler)

    def test_update_quota_wo_quota_state_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": "fs_logical_size",
                                             "soft_limit_size": 5,
                                             "hard_limit_size": 10,
                                             "cap_unit": "GB",
                                             "container": True,
                                             "quota_state": None,
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'get_quota_state_exception'), FilesystemHandler)

    def test_update_quota_invalid_cap_unit_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": "fs_logical_size",
                                             "soft_limit_size": 5,
                                             "hard_limit_size": 10,
                                             "cap_unit": "KB",
                                             "container": True,
                                             "quota_state": "present",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'get_cap_unit_exception'), FilesystemHandler)

    def test_delete_quota(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": "fs_logical_size",
                                             "soft_limit_size": 5,
                                             "hard_limit_size": 10,
                                             "cap_unit": "GB",
                                             "container": True,
                                             "quota_state": "absent",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_quota = MagicMock(return_value=MockFileSystemApi.QUOTA_DETAILS_1)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
               and powerscale_module_mock.module.exit_json.call_args[1]['delete_quota']

    def test_delete_quota_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": "fs_logical_size",
                                             "soft_limit_size": 5,
                                             "hard_limit_size": 10,
                                             "cap_unit": "GB",
                                             "container": True,
                                             "quota_state": "absent",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_quota = MagicMock(return_value=MockFileSystemApi.QUOTA_DETAILS_1)
        powerscale_module_mock.quota_api.delete_quota_quotas = MagicMock(side_effect=MockApiException)
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'delete_quota_exception'), FilesystemHandler)

    def test_invalid_path_exception(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": "sample_zone/path1",
                                "access_zone": "System",
                                "quota": {
                                    "thresholds_on": "fs_logical_size",
                                    "soft_limit_size": 5,
                                    "hard_limit_size": 10,
                                    "cap_unit": "MB",
                                    "container": True,
                                    "quota_state": "present",
                                },
                                "list_snapshots": True,
                                "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'invalid_path_exception'), FilesystemHandler)

    def test_get_filesystem_snapshots_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "access_zone": "System", "list_snapshots": True, "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.snapshot_api.list_snapshot_snapshots = MagicMock(side_effect=MockApiException)
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'get_filesystem_snapshots_exception'), FilesystemHandler)

    def test_modify_file_system_with_access_control_rights(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "owner": {"name": "test"}, "group": {"name": "group_test"},
                                         "access_control_rights":
                                             {"access_rights": ["dir_gen_all"], "inherit_flags": "container_inherit",
                                              "access_type": "allow",
                                              "trustee": {"name": "test_user", "type": "user",
                                                          "provider_type": "local"}},
                                         "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_acl = MagicMock(return_value=MockFileSystemApi.get_acl_response())
        utils.get_acl_object = MagicMock()
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
               and powerscale_module_mock.module.exit_json.call_args[1]['modify_filesystem']

    def test_modify_file_system_with_access_control_rights_with_trustee_group(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1, "owner": {"name": "test"}, "group": {"name": "group_test"},
                                "access_control_rights":
                                    {"access_rights": ["dir_gen_all"], "inherit_flags": "container_inherit",
                                     "access_type": "allow",
                                     "trustee": {"name": "test_group", "type": "group", "provider_type": "local"}},
                                "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        powerscale_module_mock.get_acl = MagicMock(return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.get_acl_object = MagicMock()
        utils.get_acl_object = MagicMock()
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
               and powerscale_module_mock.module.exit_json.call_args[1]['modify_filesystem']

    def test_modify_file_system_with_access_control_rights_with_trustee_wellknown_id_non_exist(self,
                                                                                               powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "owner": {"name": "test"}, "group": {"name": "group_test"}, "quota": None,
                                         "access_control_rights":
                                             {"access_rights": ["dir_gen_all"], "inherit_flags": "container_inherit",
                                              "access_type": "allow",
                                              "trustee": {"name": "test_group", "type": "wellknown",
                                                          "provider_type": "local"}},
                                         "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_acl = MagicMock(return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.auth_api.get_auth_wellknowns.to_dict = MagicMock(return_value={})
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'invalid_wellknown_exception'), FilesystemHandler)

    def test_get_group_id_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "owner": {"name": "test"}, "group": {"name": "group_test"},
                                         "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.auth_api.get_auth_group = MagicMock(side_effect=MockApiException)
        powerscale_module_mock.determine_error = MagicMock()
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'get_group_id_exception'), FilesystemHandler)

    def test_modify_group_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "group": {"name": "group_test", "provider_type": "ads"},
                                         "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_acl = MagicMock(
            return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.is_acl_rights_modified = MagicMock(return_value=False)
        powerscale_module_mock.is_owner_modified = MagicMock(return_value=False)
        powerscale_module_mock.namespace_api.set_acl = MagicMock(side_effect=MockApiException)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'modify_group_exception'), FilesystemHandler)

    def test_modify_file_system_with_check_mode(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1, "owner": {"name": "test"}, "group": {"name": "group_test"},
                                         "access_control_rights":
                                             {"access_rights": ["dir_gen_all"], "inherit_flags": "container_inherit",
                                              "access_type": "allow",
                                              "trustee": {"name": "test_user", "type": "user",
                                                          "provider_type": "local"}},
                                         "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_acl = MagicMock(return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.get_acl_object = MagicMock()
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed']

    def test_access_control_rights_validation(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1, "owner": {"name": "test"}, "group": {"name": "group_test"},
                                "access_control_rights":
                                    {"access_type": "allow", "access_rights": None, "inherit_flags": None,
                                     "trustee": {"name": "test_user", "type": "user", "provider_type": "local"}},
                                "access_zone": "System", "state": "present", "access_control_rights_state": "add"})
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'acl_validation_exception'), FilesystemHandler)

    def test_file_system_create_quota(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": "fs_logical_size",
                                             "soft_limit_size": 5,
                                             "hard_limit_size": 10,
                                             "cap_unit": "GB",
                                             "container": True,
                                             "quota_state": "present",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_quota = MagicMock(return_value=MockFileSystemApi.QUOTA_DETAILS)
        powerscale_module_mock.get_quota_param = MagicMock(return_value=None)
        powerscale_module_mock.quota_api.create_quota_quota = MagicMock(return_value=None)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True
        powerscale_module_mock.quota_api.create_quota_quota.assert_called()

    def test_file_system_create_quota_get_quota_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": "fs_logical_size",
                                             "soft_limit_size": 5,
                                             "hard_limit_size": 10,
                                             "cap_unit": "GB",
                                             "container": True,
                                             "quota_state": "present",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_quota = MagicMock(
            return_value=MockFileSystemApi.QUOTA_DETAILS
        )
        powerscale_module_mock.isi_sdk.QuotaQuotaCreateParams = MagicMock(side_effect=MockApiException)
        utils.determine_error = MagicMock(return_value=None)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'create_quota_error_exception'), FilesystemHandler)

    def test_file_system_modify_quota(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": "fs_logical_size",
                                             "soft_limit_size": 5,
                                             "hard_limit_size": 10,
                                             "cap_unit": "GB",
                                             "container": True,
                                             "quota_state": "present",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.protocol_api = MagicMock()
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.quota_api.update_quota_quota = MagicMock(return_value=True)
        utils.determine_error = MagicMock(return_value=None)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]["changed"] is True

    def test_file_system_create_quota_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": "fs_logical_size",
                                             "soft_limit_size": 5,
                                             "hard_limit_size": 10,
                                             "cap_unit": "GB",
                                             "container": True,
                                             "quota_state": "present",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_quota = MagicMock(return_value=MockFileSystemApi.QUOTA_DETAILS)
        powerscale_module_mock.get_quota_param = MagicMock(return_value=None)
        powerscale_module_mock.quota_api.create_quota_quota = MagicMock(side_effect=MockApiException)
        utils.determine_error = MagicMock(return_value=None)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'create_quota_error_exception'), FilesystemHandler)

    def test_file_system_modify_quota_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": "fs_logical_size",
                                             "soft_limit_size": 5,
                                             "hard_limit_size": 10,
                                             "cap_unit": "GB",
                                             "container": True,
                                             "quota_state": "present",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.quota_api = MagicMock()
        powerscale_module_mock.namespace_api.get_directory_metadata = MagicMock()
        powerscale_module_mock.quota_api.list_quota_quotas = MagicMock()
        powerscale_module_mock.namespace_api.get_acl = MagicMock()
        utils.get_threshold_overhead_parameter = MagicMock()
        utils.get_size_bytes = MagicMock()
        powerscale_module_mock.get_container_param = MagicMock()
        powerscale_module_mock.quota_api.update_quota_quota = MagicMock(side_effect=MockApiException)
        powerscale_module_mock.determine_error = MagicMock(return_value=None)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'update_quota_exception'), FilesystemHandler)

    def test_file_system_get_quota_update_param_exception(self, powerscale_module_mock):
        self.get_filesystem_args.update({"path": self.path1,
                                         "access_zone": "System",
                                         "quota": {
                                             "thresholds_on": "fs_logical_size",
                                             "soft_limit_size": 5,
                                             "hard_limit_size": 10,
                                             "cap_unit": "GB",
                                             "container": True,
                                             "quota_state": "present",
                                         },
                                         "list_snapshots": True,
                                         "state": "present"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.module.params = self.get_filesystem_args
        powerscale_module_mock.quota_api = MagicMock()
        powerscale_module_mock.namespace_api.get_directory_metadata = MagicMock()
        powerscale_module_mock.quota_api.list_quota_quotas = MagicMock()
        powerscale_module_mock.namespace_api.get_acl = MagicMock()
        utils.get_threshold_overhead_parameter = MagicMock()
        utils.get_size_bytes = MagicMock()
        powerscale_module_mock.get_container_param = MagicMock()
        powerscale_module_mock.isi_sdk.QuotaQuota = MagicMock(
            side_effect=MockApiException)
        powerscale_module_mock.determine_error = MagicMock(return_value=None)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses(
                'get_quota_update_param_exception'), FilesystemHandler)

    def test_file_system_get_identity_exception(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "owner": {"name": "test"},
                                "group": {"name": "group_test"},
                                "access_control_rights":
                                {
                                    "access_rights": "dir_gen_all",
                                    "inherit_flags": "container_inherit",
                                    "access_type": "allow",
                                    "trustee": {"name": "group_test", "type": "group",
                                                "provider_type": "local"}},
                                "state": "present",
                                "access_control_rights_state": "add"})
        powerscale_module_mock.module.check_mode = False
        utils.get_acl_object = MagicMock()
        powerscale_module_mock.get_filesystem = MagicMock(return_value=None)
        powerscale_module_mock.get_acl_object = MagicMock(return_value=True)
        powerscale_module_mock.auth_api.get_mapping_identity = MagicMock(side_effect=MockApiException)
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses('get_identity_exception'), FilesystemHandler)

    def test_file_system_delete_group_access_control_rights(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights":
                                {
                                    "access_rights": "dir_gen_all",
                                    "inherit_flags": "container_inherit",
                                    "access_type": "allow",
                                    "trustee": {"name": "group_test", "type": "group",
                                                "provider_type": "local"}},
                                "state": "present",
                                "access_control_rights_state": "remove"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_quota = MagicMock(return_value=MockFileSystemApi.QUOTA_DETAILS_1)
        powerscale_module_mock.get_acl_object = MagicMock()
        utils.get_acl_object = MagicMock()
        powerscale_module_mock.auth_api.get_mapping_identity.to_dict = \
            MagicMock(return_value=MockFileSystemApi.GROUP_IDENTITY_DETAIL)
        FilesystemHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        print(powerscale_module_mock.module.exit_json.call_args[1])
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
            and powerscale_module_mock.module.exit_json.call_args[1]['modify_filesystem']

    def test_file_system_delete_user_access_control_rights(self, powerscale_module_mock):
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights":
                                {
                                    "access_rights": "dir_gen_all",
                                    "inherit_flags": "container_inherit",
                                    "access_type": "allow",
                                    "trustee": {"name": "test_user", "type": "user",
                                                "provider_type": "local"}},
                                "state": "present",
                                "access_control_rights_state": "remove"})
        powerscale_module_mock.module.check_mode = False
        powerscale_module_mock.get_filesystem = MagicMock(return_value=MockFileSystemApi.FILESYSTEM_DETAILS)
        powerscale_module_mock.get_quota = MagicMock(return_value=MockFileSystemApi.QUOTA_DETAILS_1)
        powerscale_module_mock.get_acl_object = MagicMock()
        utils.get_acl_object = MagicMock()
        powerscale_module_mock.auth_api.get_mapping_identity.to_dict = \
            MagicMock(return_value=MockFileSystemApi.GROUP_IDENTITY_DETAIL)
        FilesystemHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        print(powerscale_module_mock.module.exit_json.call_args[1])
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
            and powerscale_module_mock.module.exit_json.call_args[1]['modify_filesystem']

    # --- Multi-ACE tests ---

    def test_access_control_rights_dict_backward_compat(self, powerscale_module_mock):
        """Dict input is auto-wrapped into a single-element list."""
        acl_dict = {
            "access_rights": ["dir_gen_all"],
            "inherit_flags": ["container_inherit"],
            "access_type": "allow",
            "trustee": {"name": "test_user", "type": "user", "provider_type": "local"}
        }
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_dict,
                                "access_control_rights_state": "add",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.validate_input(None)
        result = powerscale_module_mock.module.params['access_control_rights']
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]['access_type'] == 'allow'

    def test_access_control_rights_list_passthrough(self, powerscale_module_mock):
        """List input is passed through unchanged."""
        acl_list = [
            {
                "access_rights": ["dir_gen_all"],
                "inherit_flags": ["container_inherit"],
                "access_type": "allow",
                "trustee": {"name": "test_user", "type": "user", "provider_type": "local"}
            },
            {
                "access_rights": ["dir_gen_read"],
                "inherit_flags": ["object_inherit"],
                "access_type": "allow",
                "trustee": {"name": "test_user", "type": "user", "provider_type": "local"}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.validate_input(None)
        result = powerscale_module_mock.module.params['access_control_rights']
        assert isinstance(result, list)
        assert len(result) == 2

    def test_access_control_rights_validation_replace_no_rights(self, powerscale_module_mock):
        """Validation fails when replace state has no access_rights or inherit_flags."""
        acl_list = [
            {
                "access_rights": None,
                "inherit_flags": None,
                "access_type": "allow",
                "trustee": {"name": "test_user", "type": "user", "provider_type": "local"}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        self.capture_fail_json_call(
            MockFileSystemApi.get_error_responses('acl_validation_exception'),
            FilesystemHandler)

    def test_multi_ace_list_with_replace_creates_filesystem(self, powerscale_module_mock):
        """Multi-ACE list with replace state creates filesystem."""
        acl_list = [
            {
                "access_rights": ["dir_gen_all"],
                "inherit_flags": ["container_inherit"],
                "access_type": "allow",
                "trustee": {"name": "test_user", "type": "user", "provider_type": "local"}
            },
            {
                "access_rights": ["dir_gen_read"],
                "inherit_flags": ["object_inherit", "inherit_only"],
                "access_type": "allow",
                "trustee": {"name": "test_user", "type": "user", "provider_type": "local"}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "owner": {"name": "test"},
                                "group": {"name": "group_test"},
                                "access_control_rights": acl_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = False
        utils.get_acl_object = MagicMock()
        powerscale_module_mock.get_filesystem = MagicMock(return_value=None)
        powerscale_module_mock.get_acl_object = MagicMock(return_value=True)
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] \
               and powerscale_module_mock.module.exit_json.call_args[1]['create_filesystem']

    def test_is_acl_rights_modified_replace_no_change(self, powerscale_module_mock):
        """Replace mode: no change when desired ACL matches current ACL."""
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'test_user', 'type': 'user'}
                }
            ]
        }
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'test_user', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        result = powerscale_module_mock.is_acl_rights_modified(filesystem_acl, acl_rights_list, 'replace')
        assert result is False

    def test_is_acl_rights_modified_replace_order_change(self, powerscale_module_mock):
        """Replace mode: change detected when order of different-trustee ACEs differs."""
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
                },
                {
                    'accessrights': ['dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': ['object_inherit'],
                    'trustee': {'id': 'UID:3000', 'name': 'user2', 'type': 'user'}
                }
            ]
        }
        # Reversed order
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_read'],
                'inherit_flags': ['object_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'user2', 'type': 'user', 'provider_type': 'local'}
            },
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'user1', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(
            side_effect=lambda name, *a, **kw: "UID:2000" if name == "user1" else "UID:3000")
        result = powerscale_module_mock.is_acl_rights_modified(filesystem_acl, acl_rights_list, 'replace')
        assert result is True

    def test_is_acl_rights_modified_replace_same_trustee_api_consolidation(self, powerscale_module_mock):
        """Replace mode: same trustee ACEs are pre-merged by API key for comparison.

        When the desired ACEs have the same trustee+accesstype but different inherit_flags,
        the module pre-merges them (matching API behavior) before comparing.
        If the pre-merged result matches what's currently stored, no change is reported.
        """
        # Current ACL: what the API stored after consolidation
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all', 'dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit', 'inherit_only', 'object_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'test_user', 'type': 'user'}
                }
            ]
        }
        # Desired has 2 ACEs for same trustee — will be pre-merged to match above
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'test_user', 'type': 'user', 'provider_type': 'local'}
            },
            {
                'access_rights': ['dir_gen_read'],
                'inherit_flags': ['object_inherit', 'inherit_only'],
                'access_type': 'allow',
                'trustee': {'name': 'test_user', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        result = powerscale_module_mock.is_acl_rights_modified(filesystem_acl, acl_rights_list, 'replace')
        # Pre-merged desired matches current (API consolidated form)
        assert result is False

    def test_is_acl_rights_modified_replace_same_trustee_different_from_stored(self, powerscale_module_mock):
        """Replace mode: change detected when pre-merged desired differs from stored."""
        # Current: only has container_inherit
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'test_user', 'type': 'user'}
                }
            ]
        }
        # Desired after pre-merge will have additional flags and rights
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'test_user', 'type': 'user', 'provider_type': 'local'}
            },
            {
                'access_rights': ['dir_gen_read'],
                'inherit_flags': ['object_inherit', 'inherit_only'],
                'access_type': 'allow',
                'trustee': {'name': 'test_user', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        result = powerscale_module_mock.is_acl_rights_modified(filesystem_acl, acl_rights_list, 'replace')
        # Pre-merged desired has [dir_gen_all, dir_gen_read] + [CI, IO, OI] which differs from stored
        assert result is True

    def test_get_acl_permissions_multi_ace_replace(self, powerscale_module_mock):
        """get_acl_permissions builds multiple AclObject instances for multi-ACE list."""
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'test_user', 'type': 'user', 'provider_type': 'local'}
            },
            {
                'access_rights': ['dir_gen_read'],
                'inherit_flags': ['object_inherit', 'inherit_only'],
                'access_type': 'allow',
                'trustee': {'name': 'test_user', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        utils.get_acl_object = MagicMock()
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        permissions = powerscale_module_mock.get_acl_permissions(acl_rights_list)
        # Replace mode: no duplicated trustee cleanup, so 2 ACE objects
        assert len(permissions) == 2

    def test_composite_key_generation(self, powerscale_module_mock):
        """Composite key correctly distinguishes ACEs by trustee+type+flags."""
        key1 = powerscale_module_mock._get_ace_composite_key(
            "UID:2000", "allow", ["container_inherit"])
        key2 = powerscale_module_mock._get_ace_composite_key(
            "UID:2000", "allow", ["object_inherit", "inherit_only"])
        key3 = powerscale_module_mock._get_ace_composite_key(
            "UID:2000", "allow", ["container_inherit"])
        assert key1 != key2
        assert key1 == key3

    def test_composite_key_sorted_flags(self, powerscale_module_mock):
        """Composite key normalizes flag order."""
        key1 = powerscale_module_mock._get_ace_composite_key(
            "UID:2000", "allow", ["object_inherit", "container_inherit"])
        key2 = powerscale_module_mock._get_ace_composite_key(
            "UID:2000", "allow", ["container_inherit", "object_inherit"])
        assert key1 == key2

    def test_is_acl_rights_modified_add_backward_compat(self, powerscale_module_mock):
        """Add mode with list input still works (backward compat)."""
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': [],
                    'trustee': {'id': 'UID:2000', 'name': 'test_user', 'type': 'user'}
                }
            ]
        }
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'test_user', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "add",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        result = powerscale_module_mock.is_acl_rights_modified(filesystem_acl, acl_rights_list, 'add')
        assert result is True

    def test_is_acl_rights_modified_remove_existing_trustee(self, powerscale_module_mock):
        """Remove mode: change detected when trustee exists in current ACL."""
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'test_user', 'type': 'user'}
                }
            ]
        }
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'test_user', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "remove",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        result = powerscale_module_mock.is_acl_rights_modified(filesystem_acl, acl_rights_list, 'remove')
        assert result is True

    def test_is_acl_rights_modified_add_trustee_not_present(self, powerscale_module_mock):
        """Add mode: change detected when trustee not in current ACL."""
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': [],
                    'trustee': {'id': 'UID:3000', 'name': 'other_user', 'type': 'user'}
                }
            ]
        }
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'test_user', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "add",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        result = powerscale_module_mock.is_acl_rights_modified(filesystem_acl, acl_rights_list, 'add')
        assert result is True

    def test_normalize_acl_for_compare(self, powerscale_module_mock):
        """Normalizes ACL list into comparable format."""
        acl_list = [
            {
                'accessrights': ['dir_gen_write', 'dir_gen_read'],
                'accesstype': 'allow',
                'inherit_flags': ['object_inherit', 'container_inherit'],
                'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
            },
            {
                'accessrights': ['dir_gen_all'],
                'accesstype': 'deny',
                'inherit_flags': [],
                'trustee': {'id': 'GID:100', 'name': 'group1', 'type': 'group'}
            }
        ]
        result = powerscale_module_mock._normalize_acl_for_compare(acl_list)
        assert len(result) == 2
        assert result[0]['access_rights'] == ['dir_gen_read', 'dir_gen_write']  # sorted
        assert result[0]['inherit_flags'] == ['container_inherit', 'object_inherit']  # sorted
        assert result[1]['trustee_id'] == 'GID:100'

    def test_normalize_acl_skips_empty_trustee_id(self, powerscale_module_mock):
        """ACL entries without trustee id are skipped."""
        acl_list = [
            {
                'accessrights': ['dir_gen_read'],
                'accesstype': 'allow',
                'inherit_flags': [],
                'trustee': {'id': None, 'name': 'unknown', 'type': 'user'}
            },
            {
                'accessrights': ['dir_gen_all'],
                'accesstype': 'allow',
                'inherit_flags': [],
                'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
            }
        ]
        result = powerscale_module_mock._normalize_acl_for_compare(acl_list)
        assert len(result) == 1
        assert result[0]['trustee_id'] == 'UID:2000'

    def test_is_replace_acl_modified_identical(self, powerscale_module_mock):
        """Replace: no change when desired matches current (single ACE per trustee+accesstype)."""
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
                },
                {
                    'accessrights': ['dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': ['object_inherit'],
                    'trustee': {'id': 'UID:3000', 'name': 'user2', 'type': 'user'}
                }
            ]
        }
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'user1', 'type': 'user', 'provider_type': 'local'}
            },
            {
                'access_rights': ['dir_gen_read'],
                'inherit_flags': ['object_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'user2', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(
            side_effect=lambda name, *a, **kw: "UID:2000" if name == "user1" else "UID:3000")
        result = powerscale_module_mock._is_replace_acl_modified(filesystem_acl, acl_rights_list)
        assert result is False

    def test_is_replace_acl_modified_same_trustee_consolidated(self, powerscale_module_mock):
        """Replace: no change when desired has multiple same-trustee ACEs that match API's consolidated form."""
        # API stores consolidated: union of rights and flags
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all', 'dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit', 'object_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
                }
            ]
        }
        # Desired has 2 ACEs that will be merged by API into the above
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'user1', 'type': 'user', 'provider_type': 'local'}
            },
            {
                'access_rights': ['dir_gen_read'],
                'inherit_flags': ['object_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'user1', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        result = powerscale_module_mock._is_replace_acl_modified(filesystem_acl, acl_rights_list)
        assert result is False

    # --- Check mode and diff output tests ---

    def test_check_mode_multi_ace_replace_no_api_call(self, powerscale_module_mock):
        """Check mode with replace state returns changed=true without API mutation."""
        acl_list = [
            {
                "access_rights": ["dir_gen_all"],
                "inherit_flags": ["container_inherit"],
                "access_type": "allow",
                "trustee": {"name": "test_user", "type": "user", "provider_type": "local"}
            },
            {
                "access_rights": ["dir_gen_read"],
                "inherit_flags": ["object_inherit", "inherit_only"],
                "access_type": "allow",
                "trustee": {"name": "test_user", "type": "user", "provider_type": "local"}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "owner": {"name": "test"},
                                "group": {"name": "group_test"},
                                "access_control_rights": acl_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_acl = MagicMock(return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.get_acl_object = MagicMock()
        utils.get_acl_object = MagicMock()
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed']
        # Verify set_acl was NOT called (check mode)
        powerscale_module_mock.namespace_api.set_acl.assert_not_called()

    def test_diff_output_replace_mode(self, powerscale_module_mock):
        """Diff output contains before and after ACL arrays for replace mode."""
        acl_list = [
            {
                "access_rights": ["dir_gen_all"],
                "inherit_flags": ["container_inherit"],
                "access_type": "allow",
                "trustee": {"name": "test_user", "type": "user", "provider_type": "local"}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "owner": {"name": "test"},
                                "group": {"name": "group_test"},
                                "access_control_rights": acl_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_acl = MagicMock(return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.get_acl_object = MagicMock()
        utils.get_acl_object = MagicMock()
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert 'diff' in result
        assert 'before' in result['diff']
        assert 'after' in result['diff']
        assert 'acl' in result['diff']['before']
        assert 'acl' in result['diff']['after']
        # Before should have the mock ACL, after should have our desired ACL
        assert len(result['diff']['before']['acl']) > 0
        assert len(result['diff']['after']['acl']) == 1

    def test_diff_output_add_mode(self, powerscale_module_mock):
        """Diff output for add mode shows new ACE appended."""
        acl_list = [
            {
                "access_rights": ["dir_gen_all"],
                "inherit_flags": ["container_inherit"],
                "access_type": "allow",
                "trustee": {"name": "new_user", "type": "user", "provider_type": "local"}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "owner": {"name": "test"},
                                "group": {"name": "group_test"},
                                "access_control_rights": acl_list,
                                "access_control_rights_state": "add",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_acl = MagicMock(return_value=MockFileSystemApi.get_acl_response())
        powerscale_module_mock.get_acl_object = MagicMock()
        utils.get_acl_object = MagicMock()
        FilesystemHandler().handle(
            powerscale_module_mock, powerscale_module_mock.module.params)
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert 'diff' in result
        before_count = len(result['diff']['before']['acl'])
        after_count = len(result['diff']['after']['acl'])
        # After should have one more ACE than before
        assert after_count == before_count + 1

    # ------------------------------------------------------------------
    # Story-74631-part1 Phase 5: diff extended beyond ACL-only
    # ------------------------------------------------------------------

    def test_owner_modified_diff(self, powerscale_module_mock):
        """FR-4.3: owner change diff shows before/after owner name."""
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1, "access_zone": "System",
                                "state": "present"})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.get_owner_id = MagicMock(return_value={
            'users': [{'on_disk_user_identity': {'id': 'UID:2001'}}]})
        powerscale_module_mock.get_acl = MagicMock(return_value={
            'owner': {'id': 'UID:1000', 'name': 'old_owner'}})
        powerscale_module_mock.modify_owner = MagicMock(return_value=True)
        changed = powerscale_module_mock.is_owner_modified(
            self.path1, {'name': 'new_owner'})
        assert changed is True
        diff = powerscale_module_mock.result['diff']
        assert diff['before']['owner'] == 'old_owner'
        assert diff['after']['owner'] == 'new_owner'

    def test_group_modified_diff(self, powerscale_module_mock):
        """FR-4.3: group change diff shows before/after group name."""
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1, "access_zone": "System",
                                "state": "present"})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.get_group_id = MagicMock(return_value={
            'groups': [{'sid': {'id': 'SID:5001'}}]})
        powerscale_module_mock.get_identity_on_disk_id = MagicMock(
            return_value='GID:5001')
        powerscale_module_mock.get_acl = MagicMock(return_value={
            'group': {'id': 'GID:1000', 'name': 'old_group'}})
        powerscale_module_mock.modify_group = MagicMock(return_value=True)
        changed = powerscale_module_mock.is_group_modified(
            self.path1, {'name': 'new_group'})
        assert changed is True
        diff = powerscale_module_mock.result['diff']
        assert diff['before']['group'] == 'old_group'
        assert diff['after']['group'] == 'new_group'

    def test_mode_change_diff(self, powerscale_module_mock):
        """FR-4.3: access_control (mode) change diff shows before/after."""
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control": "0770",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.module._diff = True
        filesystem_acl = {'authoritative': 'mode', 'mode': '0700'}
        changed, acl_type = powerscale_module_mock._check_posix_acl_modification(
            filesystem_acl)
        assert changed is True
        diff = powerscale_module_mock.result['diff']
        assert diff['before']['access_control'] == '0700'
        assert diff['after']['access_control'] == '0770'

    @staticmethod
    def _fake_get_size_bytes(size, cap_unit):
        """Real-ish byte conversion for diff tests.

        A prior test in this module permanently reassigns
        ``utils.get_size_bytes`` to an unconfigured ``MagicMock()`` (no
        test isolation / reset), so diff tests that need actual byte
        values must reset it themselves rather than rely on the module
        default.
        """
        multiplier = {'GB': 1024 ** 3, 'TB': 1024 ** 4}.get(cap_unit, 1024 ** 2)
        return size * multiplier

    def test_quota_create_diff(self, powerscale_module_mock):
        """FR-4.4: quota create diff is before={} / after={thresholds}."""
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1, "access_zone": "System",
                                "state": "present"})
        powerscale_module_mock.module._diff = True
        utils.get_size_bytes = MagicMock(side_effect=self._fake_get_size_bytes)
        quota = {'quota_state': 'present', 'cap_unit': 'GB',
                 'hard_limit_size': 10, 'soft_limit_size': None,
                 'advisory_limit_size': None}
        powerscale_module_mock.get_quota_param = MagicMock(return_value=MagicMock())
        powerscale_module_mock.quota_api.create_quota_quota = MagicMock()
        powerscale_module_mock.create_quota(quota, self.path1)
        diff = powerscale_module_mock.result['diff']
        assert diff['before'] == {}
        assert diff['after']['hard_limit_bytes'] == 10 * 1024 * 1024 * 1024
        assert diff['after']['enforced'] is True

    def test_quota_modify_diff(self, powerscale_module_mock):
        """FR-4.4: quota modify diff shows differing threshold values."""
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1, "access_zone": "System",
                                "state": "present"})
        powerscale_module_mock.module._diff = True
        utils.get_size_bytes = MagicMock(side_effect=self._fake_get_size_bytes)
        quota = {'quota_state': 'present', 'cap_unit': 'GB',
                 'hard_limit_size': 20, 'soft_limit_size': None,
                 'advisory_limit_size': None}
        current_quotas = MagicMock()
        current_quotas.to_dict.return_value = {
            'quotas': [{
                'id': 'quota-1',
                'enforced': True,
                'thresholds': {'advisory': None, 'hard': 10 * 1024 ** 3, 'soft': None}
            }]
        }
        powerscale_module_mock.quota_api.list_quota_quotas = MagicMock(
            return_value=current_quotas)
        powerscale_module_mock.get_quota_update_param = MagicMock(return_value=MagicMock())
        powerscale_module_mock.quota_api.update_quota_quota = MagicMock()
        powerscale_module_mock.modify_quota(quota, self.path1)
        diff = powerscale_module_mock.result['diff']
        assert diff['before']['hard_limit_bytes'] == 10 * 1024 ** 3
        assert diff['after']['hard_limit_bytes'] == 20 * 1024 ** 3

    def test_quota_delete_diff(self, powerscale_module_mock):
        """FR-4.4: quota delete diff is before={thresholds} / after={}."""
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1, "access_zone": "System",
                                "state": "present"})
        powerscale_module_mock.module._diff = True
        current_quotas = MagicMock()
        current_quotas.to_dict.return_value = {
            'quotas': [{
                'id': 'quota-1',
                'enforced': True,
                'thresholds': {'advisory': None, 'hard': 10 * 1024 ** 3, 'soft': None}
            }]
        }
        powerscale_module_mock.quota_api.list_quota_quotas = MagicMock(
            return_value=current_quotas)
        powerscale_module_mock.quota_api.delete_quota_quotas = MagicMock()
        powerscale_module_mock.delete_quota(self.path1)
        diff = powerscale_module_mock.result['diff']
        assert diff['after'] == {}
        assert diff['before']['hard_limit_bytes'] == 10 * 1024 ** 3

    def test_create_filesystem_diff(self, powerscale_module_mock):
        """FR-4.4: filesystem create diff is before={} / after={desired}."""
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1, "access_zone": "System",
                                "owner": {"name": "new_owner"},
                                "state": "present"})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.validate_create = MagicMock()
        powerscale_module_mock.get_owner_info = MagicMock(
            return_value={'type': 'user', 'id': 'UID:2000', 'name': 'new_owner'})
        powerscale_module_mock.namespace_api.create_directory = MagicMock()
        powerscale_module_mock.namespace_api.set_acl = MagicMock()
        powerscale_module_mock.create_filesystem(
            self.path1, True, None, None, None, {"name": "new_owner"}, None)
        diff = powerscale_module_mock.result['diff']
        assert diff['before'] == {}
        assert diff['after']['path'] == self.path1
        assert diff['after']['owner'] == 'new_owner'

    def test_delete_filesystem_diff(self, powerscale_module_mock):
        """FR-4.4: filesystem delete diff is before={path} / after={}."""
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1, "access_zone": "System",
                                "state": "absent"})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.protocol_api.list_nfs_exports = MagicMock(
            return_value=MagicMock(to_dict=MagicMock(
                return_value={'exports': None})))
        powerscale_module_mock.protocol_api.list_smb_shares = MagicMock(
            return_value=MagicMock(to_dict=MagicMock(
                return_value={'shares': []})))
        powerscale_module_mock.namespace_api.delete_directory = MagicMock()
        powerscale_module_mock.delete_filesystem(self.path1, "System", False)
        diff = powerscale_module_mock.result['diff']
        assert diff['after'] == {}
        assert diff['before']['path'] == self.path1

    def test_acl_diff_regression_with_diff_flag_unset(self, powerscale_module_mock):
        """Regression: pre-existing _compute_acl_diff()-based ACL diff
        still works exactly as before (ungated by module._diff)."""
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': [],
                    'trustee': {'id': 'UID:1000', 'name': 'old_user', 'type': 'user'}
                }
            ],
            'authoritative': 'acl'
        }
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': [],
                'access_type': 'allow',
                'trustee': {'name': 'new_user', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        powerscale_module_mock._compute_acl_diff(filesystem_acl, acl_rights_list, 'replace')
        diff = powerscale_module_mock.result['diff']
        assert diff['before']['acl'][0]['trustee']['id'] == 'UID:1000'
        assert diff['after']['acl'][0]['trustee']['id'] == 'UID:2000'

    def test_compute_acl_diff_replace(self, powerscale_module_mock):
        """_compute_acl_diff builds correct before/after for replace."""
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': [],
                    'trustee': {'id': 'UID:1000', 'name': 'old_user', 'type': 'user'}
                }
            ]
        }
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'new_user', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        powerscale_module_mock._compute_acl_diff(filesystem_acl, acl_rights_list, 'replace')
        diff = powerscale_module_mock.result['diff']
        assert len(diff['before']['acl']) == 1
        assert diff['before']['acl'][0]['trustee']['id'] == 'UID:1000'
        assert len(diff['after']['acl']) == 1
        assert diff['after']['acl'][0]['trustee']['id'] == 'UID:2000'

    def test_compute_acl_diff_remove(self, powerscale_module_mock):
        """_compute_acl_diff removes matching trustee+access_type for remove."""
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': [],
                    'trustee': {'id': 'UID:1000', 'name': 'user1', 'type': 'user'}
                },
                {
                    'accessrights': ['dir_gen_all'],
                    'accesstype': 'deny',
                    'inherit_flags': [],
                    'trustee': {'id': 'GID:100', 'name': 'group1', 'type': 'group'}
                }
            ]
        }
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_read'],
                'inherit_flags': [],
                'access_type': 'allow',
                'trustee': {'name': 'user1', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "remove",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:1000")
        powerscale_module_mock._compute_acl_diff(filesystem_acl, acl_rights_list, 'remove')
        diff = powerscale_module_mock.result['diff']
        assert len(diff['before']['acl']) == 2
        assert len(diff['after']['acl']) == 1
        assert diff['after']['acl'][0]['trustee']['id'] == 'GID:100'

    def test_merge_aces_by_key_combines_access_rights(self, powerscale_module_mock):
        """Two desired ACEs with same key merge access_rights into one."""
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all', 'dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
                }
            ]
        }
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'user1', 'type': 'user', 'provider_type': 'local'}
            },
            {
                'access_rights': ['dir_gen_read'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'user1', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "replace",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        result = powerscale_module_mock.is_acl_rights_modified(
            filesystem_acl, acl_rights_list, 'replace')
        assert result is False

    def test_ambiguous_legacy_add_raises_error(self, powerscale_module_mock):
        """Legacy add with multiple matching trustee+access_type ACEs fails."""
        filesystem_acl = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
                },
                {
                    'accessrights': ['dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': ['object_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
                }
            ]
        }
        acl_rights_list = [
            {
                'access_rights': ['dir_gen_write'],
                'inherit_flags': ['container_inherit'],
                'access_type': 'allow',
                'trustee': {'name': 'user1', 'type': 'user', 'provider_type': 'local'}
            }
        ]
        self.set_module_params(self.get_filesystem_args,
                               {"path": self.path1,
                                "access_control_rights": acl_rights_list,
                                "access_control_rights_state": "add",
                                "access_zone": "System", "state": "present"})
        powerscale_module_mock.get_trustee_id = MagicMock(return_value="UID:2000")
        powerscale_module_mock.get_acl = MagicMock(return_value=filesystem_acl)
        self.capture_fail_json_call(
            "Multiple existing ACEs match trustee", FilesystemHandler)

    def test_merge_aces_by_api_key_consolidates_same_trustee(self, powerscale_module_mock):
        """_merge_aces_by_api_key unions rights and flags for same trustee+accesstype."""
        aces = [
            {
                'trustee_id': 'UID:2000',
                'trustee_name': 'user1',
                'trustee_type': 'user',
                'access_type': 'allow',
                'access_rights': ['dir_gen_all'],
                'inherit_flags': [],
            },
            {
                'trustee_id': 'UID:2000',
                'trustee_name': 'user1',
                'trustee_type': 'user',
                'access_type': 'allow',
                'access_rights': ['dir_gen_read'],
                'inherit_flags': ['container_inherit'],
            }
        ]
        result = powerscale_module_mock._merge_aces_by_api_key(aces)
        assert len(result) == 1
        assert sorted(result[0]['access_rights']) == ['dir_gen_all', 'dir_gen_read']
        assert result[0]['inherit_flags'] == ['container_inherit']

    def test_merge_aces_by_api_key_preserves_different_accesstype(self, powerscale_module_mock):
        """_merge_aces_by_api_key keeps allow and deny ACEs separate for same trustee."""
        aces = [
            {
                'trustee_id': 'UID:2000',
                'trustee_name': 'user1',
                'trustee_type': 'user',
                'access_type': 'allow',
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
            },
            {
                'trustee_id': 'UID:2000',
                'trustee_name': 'user1',
                'trustee_type': 'user',
                'access_type': 'deny',
                'access_rights': ['std_delete'],
                'inherit_flags': ['container_inherit'],
            }
        ]
        result = powerscale_module_mock._merge_aces_by_api_key(aces)
        assert len(result) == 2
        assert result[0]['access_type'] == 'allow'
        assert result[1]['access_type'] == 'deny'

    def test_merge_aces_by_api_key_preserves_different_trustees(self, powerscale_module_mock):
        """_merge_aces_by_api_key keeps ACEs for different trustees separate."""
        aces = [
            {
                'trustee_id': 'UID:2000',
                'trustee_name': 'user1',
                'trustee_type': 'user',
                'access_type': 'allow',
                'access_rights': ['dir_gen_all'],
                'inherit_flags': ['container_inherit'],
            },
            {
                'trustee_id': 'UID:3000',
                'trustee_name': 'user2',
                'trustee_type': 'user',
                'access_type': 'allow',
                'access_rights': ['dir_gen_read'],
                'inherit_flags': ['object_inherit'],
            }
        ]
        result = powerscale_module_mock._merge_aces_by_api_key(aces)
        assert len(result) == 2

    def test_acls_equivalent_matching(self, powerscale_module_mock):
        """_acls_equivalent returns True for matching ACLs."""
        acl1 = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
                }
            ]
        }
        acl2 = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
                }
            ]
        }
        assert powerscale_module_mock._acls_equivalent(acl1, acl2) is True

    def test_acls_equivalent_different(self, powerscale_module_mock):
        """_acls_equivalent returns False for different ACLs."""
        acl1 = {
            'acl': [
                {
                    'accessrights': ['dir_gen_all'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
                }
            ]
        }
        acl2 = {
            'acl': [
                {
                    'accessrights': ['dir_gen_read'],
                    'accesstype': 'allow',
                    'inherit_flags': ['container_inherit'],
                    'trustee': {'id': 'UID:2000', 'name': 'user1', 'type': 'user'}
                }
            ]
        }
        assert powerscale_module_mock._acls_equivalent(acl1, acl2) is False
