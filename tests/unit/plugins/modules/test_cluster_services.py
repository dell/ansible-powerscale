# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for cluster services module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
import copy
from unittest.mock import patch
from mock.mock import MagicMock
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.cluster_services import ClusterServices
from ansible_collections.dellemc.powerscale.plugins.modules.cluster_services import ClusterServicesHandler
from ansible_collections.dellemc.powerscale.plugins.modules.cluster_services import main as cluster_services_main
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_cluster_services_api \
    import MockClusterServicesApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_api_exception \
    import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.powerscale_unit_base import \
    PowerScaleUnitBase
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_sdk_response import (
    MockSDKResponse,
)


class TestClusterServices(PowerScaleUnitBase):
    """TestClusterServices definition."""
    cluster_services_args = MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS

    @pytest.fixture
    def module_object(self):
        """Module object."""
        return ClusterServices

    # -------------------------------------------------------------------------
    # GET Operations
    # -------------------------------------------------------------------------

    # U-CS-001: GET - Successful retrieval of all service states (facts gathering)
    def test_get_all_services(self, powerscale_module_mock):
        """Test get all cluster services."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {})
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_RESPONSE))
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_RESPONSE))
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_RESPONSE))
        powerscale_module_mock.protocol_api.get_hdfs_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_HDFS_RESPONSE))
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_ANTIVIRUS_RESPONSE))
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False

    # U-CS-002: GET - Response includes all expected fields
    def test_get_services_response_fields(self, powerscale_module_mock):
        """Test get services response fields."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {})
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_RESPONSE))
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_RESPONSE))
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_RESPONSE))
        powerscale_module_mock.protocol_api.get_hdfs_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_HDFS_RESPONSE))
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_ANTIVIRUS_RESPONSE))
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        call_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert 'cluster_services_details' in call_args
        details = call_args['cluster_services_details']
        for key in ['nfs_service', 'smb_service', 's3_service', 'hdfs_service', 'antivirus_service']:
            assert key in details

    # U-CS-003: GET - Handle ApiException on NFS retrieval
    def test_get_nfs_exception(self, powerscale_module_mock):
        """Test get NFS service exception."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_NFS_ARGS)
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(
            MockClusterServicesApi.get_cluster_services_exception_response('get_nfs_exception'),
            ClusterServicesHandler)

    # U-CS-004: GET - Handle ApiException on SMB retrieval
    def test_get_smb_exception(self, powerscale_module_mock):
        """Test get SMB service exception."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.DISABLE_SMB_ARGS)
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(
            MockClusterServicesApi.get_cluster_services_exception_response('get_smb_exception'),
            ClusterServicesHandler)

    # U-CS-005: GET - Handle ApiException on Antivirus retrieval
    def test_get_antivirus_exception(self, powerscale_module_mock):
        """Test get Antivirus service exception."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_ANTIVIRUS_ARGS)
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(
            MockClusterServicesApi.get_cluster_services_exception_response('get_antivirus_exception'),
            ClusterServicesHandler)

    # -------------------------------------------------------------------------
    # UPDATE Operations
    # -------------------------------------------------------------------------

    # U-CS-010: UPDATE - Enable NFS service
    def test_enable_nfs_service(self, powerscale_module_mock):
        """Test enable NFS service."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_NFS_ARGS)
        powerscale_module_mock.get_service_status = MagicMock(
            return_value=False)
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_DISABLED_RESPONSE))
        powerscale_module_mock.protocol_api.update_nfs_settings_global = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    # U-CS-011: UPDATE - Disable SMB service
    def test_disable_smb_service(self, powerscale_module_mock):
        """Test disable SMB service."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.DISABLE_SMB_ARGS)
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_RESPONSE))
        powerscale_module_mock.protocol_api.update_smb_settings_global = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    # U-CS-012: UPDATE - Enable S3 service
    def test_enable_s3_service(self, powerscale_module_mock):
        """Test enable S3 service."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_S3_ARGS)
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_RESPONSE))
        powerscale_module_mock.protocol_api.update_s3_settings_global = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    # U-CS-013: UPDATE - Enable HDFS service
    def test_enable_hdfs_service(self, powerscale_module_mock):
        """Test enable HDFS service."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_HDFS_ARGS)
        powerscale_module_mock.protocol_api.get_hdfs_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_HDFS_RESPONSE))
        powerscale_module_mock.protocol_api.update_hdfs_settings = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    # U-CS-014: UPDATE - Enable Antivirus service
    def test_enable_antivirus_service(self, powerscale_module_mock):
        """Test enable Antivirus service."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_ANTIVIRUS_ARGS)
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_ANTIVIRUS_DISABLED_RESPONSE))
        powerscale_module_mock.antivirus_api.update_antivirus_settings = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    # -------------------------------------------------------------------------
    # Exception Handling
    # -------------------------------------------------------------------------

    # U-CS-020: EXCEPTION - Modify NFS exception
    def test_modify_nfs_exception(self, powerscale_module_mock):
        """Test modify NFS service exception."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_NFS_ARGS)
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_DISABLED_RESPONSE))
        powerscale_module_mock.protocol_api.update_nfs_settings_global = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(
            MockClusterServicesApi.get_cluster_services_exception_response('modify_nfs_exception'),
            ClusterServicesHandler)

    # U-CS-021: EXCEPTION - Modify S3 exception
    def test_modify_s3_exception(self, powerscale_module_mock):
        """Test modify S3 service exception."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_S3_ARGS)
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_RESPONSE))
        powerscale_module_mock.protocol_api.update_s3_settings_global = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(
            MockClusterServicesApi.get_cluster_services_exception_response('modify_s3_exception'),
            ClusterServicesHandler)

    # U-CS-022: EXCEPTION - Modify Antivirus exception
    def test_modify_antivirus_exception(self, powerscale_module_mock):
        """Test modify Antivirus service exception."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_ANTIVIRUS_ARGS)
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_ANTIVIRUS_DISABLED_RESPONSE))
        powerscale_module_mock.antivirus_api.update_antivirus_settings = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(
            MockClusterServicesApi.get_cluster_services_exception_response('modify_antivirus_exception'),
            ClusterServicesHandler)

    # -------------------------------------------------------------------------
    # Idempotency
    # -------------------------------------------------------------------------

    # U-CS-030: IDEMPOTENT - NFS already enabled
    def test_idempotent_nfs_already_enabled(self, powerscale_module_mock):
        """Test idempotent NFS already enabled."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_NFS_ARGS)
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_RESPONSE))
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False
        powerscale_module_mock.protocol_api.update_nfs_settings_global.assert_not_called()

    # U-CS-031: IDEMPOTENT - SMB already disabled
    def test_idempotent_smb_already_disabled(self, powerscale_module_mock):
        """Test idempotent SMB already disabled."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.DISABLE_SMB_ARGS)
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_DISABLED_RESPONSE))
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False
        powerscale_module_mock.protocol_api.update_smb_settings_global.assert_not_called()

    # U-CS-032: IDEMPOTENT - No params = facts only
    def test_idempotent_no_params(self, powerscale_module_mock):
        """Test idempotent no params returns facts only."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {})
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_RESPONSE))
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_RESPONSE))
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_RESPONSE))
        powerscale_module_mock.protocol_api.get_hdfs_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_HDFS_RESPONSE))
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_ANTIVIRUS_RESPONSE))
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False
        assert powerscale_module_mock.module.exit_json.call_args[1]['cluster_services_details'] is not None

    # -------------------------------------------------------------------------
    # Check Mode
    # -------------------------------------------------------------------------

    # U-CS-040: CHECK MODE - Enable NFS
    def test_check_mode_enable_nfs(self, powerscale_module_mock):
        """Test check mode enable NFS."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_NFS_ARGS)
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_DISABLED_RESPONSE))
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True
        powerscale_module_mock.protocol_api.update_nfs_settings_global.assert_not_called()

    # U-CS-041: CHECK MODE - Disable SMB
    def test_check_mode_disable_smb(self, powerscale_module_mock):
        """Test check mode disable SMB."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.DISABLE_SMB_ARGS)
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_RESPONSE))
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True
        powerscale_module_mock.protocol_api.update_smb_settings_global.assert_not_called()

    # -------------------------------------------------------------------------
    # Diff Mode
    # -------------------------------------------------------------------------

    # U-CS-050: DIFF MODE - Enable NFS
    def test_diff_mode_enable_nfs(self, powerscale_module_mock):
        """Test diff mode enable NFS."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_NFS_ARGS)
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_DISABLED_RESPONSE))
        powerscale_module_mock.protocol_api.update_nfs_settings_global = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert 'diff' in result
        assert result['diff']['before']['nfs_service'] is False
        assert result['diff']['after']['nfs_service'] is True

    # U-CS-051: DIFF MODE - Multiple services
    def test_diff_mode_multiple_services(self, powerscale_module_mock):
        """Test diff mode multiple services."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               {"nfs_service": True, "smb_service": False})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_DISABLED_RESPONSE))
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_RESPONSE))
        powerscale_module_mock.protocol_api.update_nfs_settings_global = MagicMock(return_value=None)
        powerscale_module_mock.protocol_api.update_smb_settings_global = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert 'diff' in result
        assert result['diff']['before']['nfs_service'] is False
        assert result['diff']['after']['nfs_service'] is True
        assert result['diff']['before']['smb_service'] is True
        assert result['diff']['after']['smb_service'] is False

    # Story-74631-part1 Phase 5: compute_diff()-based diff covers ALL
    # services toggled in a single invocation, not just a subset.
    def test_diff_mode_all_five_services(self, powerscale_module_mock):
        """FR-4.1: diff includes nfs/smb/s3/hdfs/antivirus when all five
        are toggled in one invocation."""
        self.set_module_params(
            MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
            {"nfs_service": True, "smb_service": False,
             "s3_service": True, "hdfs_service": True,
             "antivirus_service": False})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_DISABLED_RESPONSE))
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_RESPONSE))
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_RESPONSE))
        powerscale_module_mock.protocol_api.get_hdfs_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_HDFS_RESPONSE))
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_ANTIVIRUS_RESPONSE))
        powerscale_module_mock.protocol_api.update_nfs_settings_global = MagicMock(return_value=None)
        powerscale_module_mock.protocol_api.update_smb_settings_global = MagicMock(return_value=None)
        powerscale_module_mock.protocol_api.update_s3_settings_global = MagicMock(return_value=None)
        powerscale_module_mock.protocol_api.update_hdfs_settings = MagicMock(return_value=None)
        powerscale_module_mock.antivirus_api.update_antivirus_settings = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert 'diff' in result
        for key in ['nfs_service', 'smb_service', 's3_service',
                    'hdfs_service', 'antivirus_service']:
            assert key in result['diff']['before']
            assert key in result['diff']['after']
        assert result['diff']['before']['s3_service'] is False
        assert result['diff']['after']['s3_service'] is True
        assert result['diff']['before']['hdfs_service'] is False
        assert result['diff']['after']['hdfs_service'] is True
        assert result['diff']['before']['antivirus_service'] is True
        assert result['diff']['after']['antivirus_service'] is False

    # -------------------------------------------------------------------------
    # Multi-service / Boundary
    # -------------------------------------------------------------------------

    # U-CS-060: BOUNDARY - Enable all 5 services
    def test_enable_all_services(self, powerscale_module_mock):
        """Test enable all services."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_ALL_ARGS)
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_DISABLED_RESPONSE))
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_DISABLED_RESPONSE))
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_RESPONSE))
        powerscale_module_mock.protocol_api.get_hdfs_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_HDFS_RESPONSE))
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_ANTIVIRUS_DISABLED_RESPONSE))
        for method in ('update_nfs_settings_global', 'update_smb_settings_global',
                       'update_s3_settings_global', 'update_hdfs_settings'):
            setattr(powerscale_module_mock.protocol_api, method, MagicMock(return_value=None))
        powerscale_module_mock.antivirus_api.update_antivirus_settings = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    # U-CS-061: BOUNDARY - Disable all 5 services
    def test_disable_all_services(self, powerscale_module_mock):
        """Test disable all services."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.DISABLE_ALL_ARGS)
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_RESPONSE))
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_RESPONSE))
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_ENABLED_RESPONSE))
        powerscale_module_mock.protocol_api.get_hdfs_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_HDFS_ENABLED_RESPONSE))
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_ANTIVIRUS_RESPONSE))
        for method in ('update_nfs_settings_global', 'update_smb_settings_global',
                       'update_s3_settings_global', 'update_hdfs_settings'):
            setattr(powerscale_module_mock.protocol_api, method, MagicMock(return_value=None))
        powerscale_module_mock.antivirus_api.update_antivirus_settings = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    # U-CS-062: BOUNDARY - Partial update (2 of 5)
    def test_partial_service_update(self, powerscale_module_mock):
        """Test partial service update."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.PARTIAL_ARGS)
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_DISABLED_RESPONSE))
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_ENABLED_RESPONSE))
        powerscale_module_mock.protocol_api.update_nfs_settings_global = MagicMock(return_value=None)
        powerscale_module_mock.protocol_api.update_s3_settings_global = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True
        powerscale_module_mock.protocol_api.update_smb_settings_global.assert_not_called()
        powerscale_module_mock.protocol_api.update_hdfs_settings.assert_not_called()

    # -------------------------------------------------------------------------
    # Module Infrastructure
    # -------------------------------------------------------------------------

    # U-CS-070: Module main() entry point
    def test_main_function(self, powerscale_module_mock):
        """Test module main function."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {})
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_RESPONSE))
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_RESPONSE))
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_RESPONSE))
        powerscale_module_mock.protocol_api.get_hdfs_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_HDFS_RESPONSE))
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_ANTIVIRUS_RESPONSE))
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        powerscale_module_mock.module.exit_json.assert_called()

    # U-CS-071: SDK prerequisites failure
    def test_sdk_prereqs_failure(self, powerscale_module_mock):
        """Test SDK prerequisites failure."""
        original_return = utils.validate_module_pre_reqs.return_value
        utils.validate_module_pre_reqs.return_value = (
            MockClusterServicesApi.PREREQS_VALIDATE_FAILURE
        )
        mock_module = MagicMock()
        mock_module.params = copy.deepcopy(
            MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS)
        mock_module.check_mode = False
        mock_module.fail_json = MagicMock(side_effect=SystemExit)
        mock_am = MagicMock(return_value=mock_module)
        try:
            with patch(
                'ansible_collections.dellemc.powerscale.plugins.modules'
                '.cluster_services.AnsibleModule', mock_am
            ):
                with pytest.raises(SystemExit):
                    ClusterServices()
            mock_module.fail_json.assert_called_once()
            assert "Required SDK packages not found" in str(
                mock_module.fail_json.call_args)
        finally:
            utils.validate_module_pre_reqs.return_value = original_return

    # -------------------------------------------------------------------------
    # Integration Flow Tests
    # -------------------------------------------------------------------------

    # I-CS-002: Enable then disable NFS flow
    def test_enable_then_disable_nfs_flow(self, powerscale_module_mock):
        """Test enable then disable NFS flow."""
        # Step 1: Enable NFS
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_NFS_ARGS)
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_DISABLED_RESPONSE))
        powerscale_module_mock.protocol_api.update_nfs_settings_global = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

        # Step 2: Disable NFS
        powerscale_module_mock.module.exit_json.reset_mock()
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.DISABLE_NFS_ARGS)
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_RESPONSE))
        powerscale_module_mock.protocol_api.update_nfs_settings_global = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    # I-CS-003: Full service lifecycle
    def test_full_service_lifecycle(self, powerscale_module_mock):
        """Test full service lifecycle."""
        # Step 1: Get facts
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {})
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_DISABLED_RESPONSE))
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_DISABLED_RESPONSE))
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_RESPONSE))
        powerscale_module_mock.protocol_api.get_hdfs_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_HDFS_RESPONSE))
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_ANTIVIRUS_DISABLED_RESPONSE))
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False

        # Step 2: Enable all
        powerscale_module_mock.module.exit_json.reset_mock()
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_ALL_ARGS)
        for method in ('update_nfs_settings_global', 'update_smb_settings_global',
                       'update_s3_settings_global', 'update_hdfs_settings'):
            setattr(powerscale_module_mock.protocol_api, method, MagicMock(return_value=None))
        powerscale_module_mock.antivirus_api.update_antivirus_settings = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

        # Step 3: Idempotent re-run (all already enabled)
        powerscale_module_mock.module.exit_json.reset_mock()
        powerscale_module_mock.result = {"changed": False, "cluster_services_details": {}}
        powerscale_module_mock.protocol_api.get_nfs_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NFS_RESPONSE))
        powerscale_module_mock.protocol_api.get_smb_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_SMB_RESPONSE))
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_ENABLED_RESPONSE))
        powerscale_module_mock.protocol_api.get_hdfs_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_HDFS_ENABLED_RESPONSE))
        powerscale_module_mock.antivirus_api.get_antivirus_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_ANTIVIRUS_RESPONSE))
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False

    # -------------------------------------------------------------------------
    # New bool-typed services: NDMP, SNMP, FTP (Story-75852-part1 Phase 1)
    # -------------------------------------------------------------------------

    def _mock_service(self, api_attr, get_name, response, update_name=None):
        api_obj = getattr(self.powerscale_module_mock, api_attr)
        setattr(api_obj, get_name, MagicMock(return_value=MockSDKResponse(response)))
        if update_name:
            setattr(api_obj, update_name, MagicMock(return_value=None))
        return api_obj

    # U-CS-100: New bool params are declared as bool with no default
    @pytest.mark.parametrize("key", ["ndmpd_service", "snmp_service", "vsftpd_service"])
    def test_new_bool_params_in_argument_spec(self, powerscale_module_mock, key):
        """Test new bool service params are in the argument spec."""
        spec = powerscale_module_mock.get_cluster_services_parameters()
        assert spec[key] == {'type': 'bool'}

    # U-CS-101: Enable new bool service (false -> true)
    @pytest.mark.parametrize("svc", MockClusterServicesApi.BOOL_NEW_SERVICES, ids=lambda s: s[0])
    def test_enable_new_bool_service(self, powerscale_module_mock, svc):
        """Test enabling a new bool-typed service."""
        key, api_attr, get_name, update_name, kwarg, _label, _enabled, disabled = svc
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {key: True})
        api_obj = self._mock_service(api_attr, get_name, disabled, update_name)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True
        getattr(api_obj, update_name).assert_called_once_with(**{kwarg: {'service': True}})

    # U-CS-102: Disable new bool service (true -> false)
    @pytest.mark.parametrize("svc", MockClusterServicesApi.BOOL_NEW_SERVICES, ids=lambda s: s[0])
    def test_disable_new_bool_service(self, powerscale_module_mock, svc):
        """Test disabling a new bool-typed service."""
        key, api_attr, get_name, update_name, kwarg, _label, enabled, _disabled = svc
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {key: False})
        api_obj = self._mock_service(api_attr, get_name, enabled, update_name)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True
        getattr(api_obj, update_name).assert_called_once_with(**{kwarg: {'service': False}})

    # U-CS-103: Idempotent new bool service (already at desired state)
    @pytest.mark.parametrize("desired", [True, False])
    @pytest.mark.parametrize("svc", MockClusterServicesApi.BOOL_NEW_SERVICES, ids=lambda s: s[0])
    def test_idempotent_new_bool_service(self, powerscale_module_mock, svc, desired):
        """Test idempotency for a new bool-typed service."""
        key, api_attr, get_name, update_name, _kwarg, _label, enabled, disabled = svc
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {key: desired})
        api_obj = self._mock_service(api_attr, get_name, enabled if desired else disabled, update_name)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['changed'] is False
        assert result['cluster_services_details'][key] is desired
        getattr(api_obj, update_name).assert_not_called()

    # U-CS-104: NDMP state is read from the SDK "_global" attribute
    def test_ndmp_state_read_from_global_key(self, powerscale_module_mock):
        """Test NDMP state is read from the SDK _global attribute (JSON key global)."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {})
        powerscale_module_mock.protocol_api.get_ndmp_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_NDMP_ENABLED_RESPONSE))
        assert powerscale_module_mock.get_service_status('ndmpd_service') is True

    # U-CS-105: GET exception on a new bool service fails without PUT
    @pytest.mark.parametrize("svc", MockClusterServicesApi.BOOL_NEW_SERVICES, ids=lambda s: s[0])
    def test_get_new_bool_service_exception(self, powerscale_module_mock, svc):
        """Test GET failure on a new bool-typed service."""
        key, api_attr, get_name, update_name, _kwarg, label, _enabled, _disabled = svc
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {key: True})
        api_obj = getattr(powerscale_module_mock, api_attr)
        setattr(api_obj, get_name, MagicMock(side_effect=MockApiException))
        setattr(api_obj, update_name, MagicMock(return_value=None))
        self.capture_fail_json_call(f"getting {label} service", ClusterServicesHandler)
        getattr(api_obj, update_name).assert_not_called()

    # -------------------------------------------------------------------------
    # New string-typed services: SyncIQ, apache2 (Story-75852-part1 Phase 2)
    # -------------------------------------------------------------------------

    # U-CS-110: SyncIQ and apache2 params are declared as bool with no default
    @pytest.mark.parametrize("key", ["isi_migrate_service", "apache2_service"])
    def test_string_service_params_in_argument_spec(self, powerscale_module_mock, key):
        """Test SyncIQ and apache2 params are in the argument spec."""
        assert powerscale_module_mock.get_cluster_services_parameters()[key] == {'type': 'bool'}

    # U-CS-111: SyncIQ / apache2 state changes send the API-native value
    @pytest.mark.parametrize("key,api_attr,get_name,update_name,kwarg,current,desired,sent", [
        ("isi_migrate_service", "sync_api", "get_sync_settings", "update_sync_settings", "sync_settings",
         MockClusterServicesApi.GET_SYNC_OFF_RESPONSE, True, "on"),
        ("isi_migrate_service", "sync_api", "get_sync_settings", "update_sync_settings", "sync_settings",
         MockClusterServicesApi.GET_SYNC_ON_RESPONSE, False, "off"),
        ("isi_migrate_service", "sync_api", "get_sync_settings", "update_sync_settings", "sync_settings",
         MockClusterServicesApi.GET_SYNC_PAUSED_RESPONSE, True, "on"),
        ("apache2_service", "protocol_api", "get_http_settings", "update_http_settings", "http_settings",
         MockClusterServicesApi.GET_HTTP_DISABLED_RESPONSE, True, "enabled"),
        ("apache2_service", "protocol_api", "get_http_settings", "update_http_settings", "http_settings",
         MockClusterServicesApi.GET_HTTP_ENABLED_RESPONSE, False, "disabled"),
    ], ids=["sync-off-to-on", "sync-on-to-off", "sync-paused-to-on", "http-disabled-to-enabled",
            "http-enabled-to-disabled"])
    def test_string_service_change(self, powerscale_module_mock, key, api_attr, get_name, update_name,
                                   kwarg, current, desired, sent):
        """Test SyncIQ / apache2 state change sends the API-native value."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {key: desired})
        api_obj = self._mock_service(api_attr, get_name, current, update_name)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True
        getattr(api_obj, update_name).assert_called_once_with(**{kwarg: {'service': sent}})

    # U-CS-112: SyncIQ / apache2 idempotency (including paused reads as false)
    @pytest.mark.parametrize("key,api_attr,get_name,update_name,current,desired", [
        ("isi_migrate_service", "sync_api", "get_sync_settings", "update_sync_settings",
         MockClusterServicesApi.GET_SYNC_ON_RESPONSE, True),
        ("isi_migrate_service", "sync_api", "get_sync_settings", "update_sync_settings",
         MockClusterServicesApi.GET_SYNC_OFF_RESPONSE, False),
        ("isi_migrate_service", "sync_api", "get_sync_settings", "update_sync_settings",
         MockClusterServicesApi.GET_SYNC_PAUSED_RESPONSE, False),
        ("apache2_service", "protocol_api", "get_http_settings", "update_http_settings",
         MockClusterServicesApi.GET_HTTP_ENABLED_RESPONSE, True),
        ("apache2_service", "protocol_api", "get_http_settings", "update_http_settings",
         MockClusterServicesApi.GET_HTTP_DISABLED_RESPONSE, False),
    ], ids=["sync-on", "sync-off", "sync-paused", "http-enabled", "http-disabled"])
    def test_string_service_idempotent(self, powerscale_module_mock, key, api_attr, get_name, update_name,
                                       current, desired):
        """Test SyncIQ / apache2 idempotency and bool details."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {key: desired})
        api_obj = self._mock_service(api_attr, get_name, current, update_name)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['changed'] is False
        assert result['cluster_services_details'][key] is desired
        getattr(api_obj, update_name).assert_not_called()

    # U-CS-113: SyncIQ / apache2 status is returned as bool, not the raw string
    @pytest.mark.parametrize("key,api_attr,get_name,response,expected", [
        ("isi_migrate_service", "sync_api", "get_sync_settings", MockClusterServicesApi.GET_SYNC_ON_RESPONSE, True),
        ("isi_migrate_service", "sync_api", "get_sync_settings", MockClusterServicesApi.GET_SYNC_OFF_RESPONSE, False),
        ("isi_migrate_service", "sync_api", "get_sync_settings",
         MockClusterServicesApi.GET_SYNC_PAUSED_RESPONSE, False),
        ("apache2_service", "protocol_api", "get_http_settings",
         MockClusterServicesApi.GET_HTTP_ENABLED_RESPONSE, True),
        ("apache2_service", "protocol_api", "get_http_settings",
         MockClusterServicesApi.GET_HTTP_DISABLED_RESPONSE, False),
    ], ids=["on", "off", "paused", "enabled", "disabled"])
    def test_string_service_status_is_bool(self, powerscale_module_mock, key, api_attr, get_name,
                                           response, expected):
        """Test SyncIQ / apache2 status normalised to bool."""
        self._mock_service(api_attr, get_name, response)
        assert powerscale_module_mock.get_service_status(key) is expected

    # -------------------------------------------------------------------------
    # Full 15-service facts-gathering (Story-75852-part1 Phase 3)
    # -------------------------------------------------------------------------

    CONTROLLABLE_KEYS = ['nfs_service', 'smb_service', 's3_service', 'hdfs_service', 'antivirus_service',
                         'ndmpd_service', 'snmp_service', 'vsftpd_service', 'isi_migrate_service',
                         'apache2_service']
    NON_API_KEYS = ['isi_esrs_d_service', 'isi_ph_rpcd_service', 'isi_slow_op_monitor_d_service',
                    'isi_supportassist_service', 'auditd_service']

    def _mock_all_gets(self):
        mock = self.powerscale_module_mock
        api = MockClusterServicesApi
        for get_name, response in [
                ('get_nfs_settings_global', api.GET_NFS_RESPONSE),
                ('get_smb_settings_global', api.GET_SMB_RESPONSE),
                ('get_s3_settings_global', api.GET_S3_RESPONSE),
                ('get_hdfs_settings', api.GET_HDFS_RESPONSE),
                ('get_ndmp_settings_global', api.GET_NDMP_ENABLED_RESPONSE),
                ('get_snmp_settings', api.GET_SNMP_DISABLED_RESPONSE),
                ('get_ftp_settings', api.GET_FTP_ENABLED_RESPONSE),
                ('get_http_settings', api.GET_HTTP_ENABLED_RESPONSE)]:
            self._mock_service('protocol_api', get_name, response)
        self._mock_service('antivirus_api', 'get_antivirus_settings', api.GET_ANTIVIRUS_RESPONSE)
        self._mock_service('sync_api', 'get_sync_settings', api.GET_SYNC_PAUSED_RESPONSE)
        return mock

    # U-CS-120: Facts-gathering returns exactly 15 keys
    def test_facts_returns_15_services(self, powerscale_module_mock):
        """Test facts-gathering returns all 15 cluster services."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {})
        self._mock_all_gets()
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        result = powerscale_module_mock.module.exit_json.call_args[1]
        details = result['cluster_services_details']
        assert result['changed'] is False
        assert sorted(details) == sorted(self.CONTROLLABLE_KEYS + self.NON_API_KEYS)
        for key in self.CONTROLLABLE_KEYS:
            assert isinstance(details[key], bool), key
        for key in self.NON_API_KEYS:
            assert details[key] == "not_manageable_via_api", key

    # U-CS-121: Facts-gathering makes no API call for the non-API services
    def test_facts_no_api_call_for_non_api_services(self, powerscale_module_mock):
        """Test no API call is made for the non-API services."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {})
        self._mock_all_gets()
        original = powerscale_module_mock.get_service_status
        powerscale_module_mock.get_service_status = MagicMock(side_effect=original)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        called = [c.args[0] for c in powerscale_module_mock.get_service_status.call_args_list]
        assert sorted(called) == sorted(self.CONTROLLABLE_KEYS)

    # U-CS-122: Partial request returns the requested key with the post-change state
    def test_partial_request_returns_requested_key(self, powerscale_module_mock):
        """Test partial request returns requested key with post-change state."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {"ndmpd_service": True})
        powerscale_module_mock.protocol_api.get_ndmp_settings_global = MagicMock(side_effect=[
            MockSDKResponse(MockClusterServicesApi.GET_NDMP_DISABLED_RESPONSE),
            MockSDKResponse(MockClusterServicesApi.GET_NDMP_ENABLED_RESPONSE)])
        powerscale_module_mock.protocol_api.update_ndmp_settings_global = MagicMock(return_value=None)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['changed'] is True
        assert result['cluster_services_details']['ndmpd_service'] is True

    # U-CS-123: Existing 5-key requests keep the same keys and values (backward compatibility)
    def test_existing_services_backward_compatible(self, powerscale_module_mock):
        """Test existing five-service requests return the same keys and values as before."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               MockClusterServicesApi.ENABLE_ALL_ARGS)
        self._mock_all_gets()
        powerscale_module_mock.protocol_api.get_s3_settings_global = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_S3_ENABLED_RESPONSE))
        powerscale_module_mock.protocol_api.get_hdfs_settings = MagicMock(
            return_value=MockSDKResponse(MockClusterServicesApi.GET_HDFS_ENABLED_RESPONSE))
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['changed'] is False
        assert result['cluster_services_details'] == {
            'nfs_service': True, 'smb_service': True, 's3_service': True,
            'hdfs_service': True, 'antivirus_service': True}

    # -------------------------------------------------------------------------
    # Check mode and diff mode for new services (Story-75852-part1 Phase 4)
    # -------------------------------------------------------------------------

    NEW_SERVICE_CHANGES = [
        ("ndmpd_service", "protocol_api", "get_ndmp_settings_global", "update_ndmp_settings_global",
         MockClusterServicesApi.GET_NDMP_DISABLED_RESPONSE, True),
        ("snmp_service", "protocol_api", "get_snmp_settings", "update_snmp_settings",
         MockClusterServicesApi.GET_SNMP_ENABLED_RESPONSE, False),
        ("vsftpd_service", "protocol_api", "get_ftp_settings", "update_ftp_settings",
         MockClusterServicesApi.GET_FTP_DISABLED_RESPONSE, True),
        ("isi_migrate_service", "sync_api", "get_sync_settings", "update_sync_settings",
         MockClusterServicesApi.GET_SYNC_OFF_RESPONSE, True),
        ("apache2_service", "protocol_api", "get_http_settings", "update_http_settings",
         MockClusterServicesApi.GET_HTTP_ENABLED_RESPONSE, False),
    ]

    # U-CS-130: Check mode makes no PUT and reports changed
    @pytest.mark.parametrize("svc", NEW_SERVICE_CHANGES, ids=lambda s: s[0])
    def test_check_mode_new_service(self, powerscale_module_mock, svc):
        """Test check mode for a new service."""
        key, api_attr, get_name, update_name, current, desired = svc
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {key: desired})
        powerscale_module_mock.module.check_mode = True
        api_obj = self._mock_service(api_attr, get_name, current, update_name)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True
        getattr(api_obj, update_name).assert_not_called()

    # U-CS-131: Diff mode reports bool before/after (not raw API strings)
    @pytest.mark.parametrize("svc", NEW_SERVICE_CHANGES, ids=lambda s: s[0])
    def test_diff_mode_new_service(self, powerscale_module_mock, svc):
        """Test diff mode for a new service."""
        key, api_attr, get_name, update_name, current, desired = svc
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {key: desired})
        powerscale_module_mock.module._diff = True
        self._mock_service(api_attr, get_name, current, update_name)
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        diff = powerscale_module_mock.module.exit_json.call_args[1]['diff']
        assert diff == {'before': {key: not desired}, 'after': {key: desired}}

    # U-CS-132: Multi-service diff lists only changed keys
    def test_diff_mode_multiple_new_services(self, powerscale_module_mock):
        """Test multi-service diff lists only changed keys."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               {"ndmpd_service": True, "snmp_service": True, "vsftpd_service": True})
        powerscale_module_mock.module._diff = True
        self._mock_service('protocol_api', 'get_ndmp_settings_global',
                           MockClusterServicesApi.GET_NDMP_DISABLED_RESPONSE, 'update_ndmp_settings_global')
        self._mock_service('protocol_api', 'get_snmp_settings',
                           MockClusterServicesApi.GET_SNMP_ENABLED_RESPONSE, 'update_snmp_settings')
        self._mock_service('protocol_api', 'get_ftp_settings',
                           MockClusterServicesApi.GET_FTP_DISABLED_RESPONSE, 'update_ftp_settings')
        ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        diff = powerscale_module_mock.module.exit_json.call_args[1]['diff']
        assert diff == {'before': {'ndmpd_service': False, 'vsftpd_service': False},
                        'after': {'ndmpd_service': True, 'vsftpd_service': True}}
        powerscale_module_mock.protocol_api.update_snmp_settings.assert_not_called()

    # -------------------------------------------------------------------------
    # Unsupported services (Story-75852-part2 Phase 1)
    # -------------------------------------------------------------------------

    def _fail_msg(self):
        return self.powerscale_module_mock.module.fail_json.call_args.kwargs['msg']

    # U-CS-200: Non-API params are declared as bool with no default
    @pytest.mark.parametrize("key", ["isi_esrs_d_service", "isi_ph_rpcd_service", "isi_slow_op_monitor_d_service",
                                     "isi_supportassist_service", "auditd_service"])
    def test_unsupported_params_in_argument_spec(self, powerscale_module_mock, key):
        """Test non-API params are in the argument spec."""
        assert powerscale_module_mock.get_cluster_services_parameters()[key] == {'type': 'bool'}

    # U-CS-201: CLI-only service fails with the exact message and no API call
    @pytest.mark.parametrize("desired", [True, False])
    @pytest.mark.parametrize("name", MockClusterServicesApi.CLI_ONLY_SERVICES)
    def test_cli_only_service_rejected(self, powerscale_module_mock, name, desired):
        """Test a CLI-only service is rejected with a named error."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {f"{name}_service": desired})
        with pytest.raises(SystemExit):
            ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert self._fail_msg() == MockClusterServicesApi.cli_only_message(name)
        assert powerscale_module_mock.module.fail_json.call_args.kwargs['changed'] is False
        for api_attr in ('protocol_api', 'antivirus_api', 'sync_api'):
            assert not [c for c in getattr(powerscale_module_mock, api_attr).method_calls
                        if c[0].startswith('update_')]

    # U-CS-202: auditd fails with its own message
    def test_auditd_service_rejected(self, powerscale_module_mock):
        """Test auditd is rejected with the auditd-specific message."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {"auditd_service": True})
        with pytest.raises(SystemExit):
            ClusterServicesHandler().handle(powerscale_module_mock, powerscale_module_mock.module.params)
        assert self._fail_msg() == MockClusterServicesApi.AUDITD_MESSAGE

    # U-CS-203: Unknown parameter rejected by AnsibleModule argument-spec validation
    def test_unknown_service_rejected_by_argument_spec(self):
        """Test an unknown service name is rejected by argument-spec validation."""
        from ansible.module_utils.common.arg_spec import ArgumentSpecValidator
        from ansible.module_utils.errors import UnsupportedError
        result = ArgumentSpecValidator(ClusterServices.get_cluster_services_parameters(None)).validate(
            {"ndmpd_service": True, "foo_service": True})
        unsupported = [e for e in result.errors if isinstance(e, UnsupportedError)]
        assert len(unsupported) == 1
        assert "foo_service" in str(unsupported[0])

    # -------------------------------------------------------------------------
    # Mixed requests: apply-then-fail (Story-75852-part2 Phase 2)
    # -------------------------------------------------------------------------

    def _run_expect_fail(self):
        mock = self.powerscale_module_mock
        with pytest.raises(SystemExit):
            ClusterServicesHandler().handle(mock, mock.module.params)
        mock.module.exit_json.assert_not_called()
        assert mock.module.fail_json.call_count == 1
        return mock.module.fail_json.call_args.kwargs

    # U-CS-210: Valid change lands before the failure
    def test_mixed_valid_change_applied_then_fail(self, powerscale_module_mock):
        """Test a valid change is applied before failing on an unsupported service."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               {"ndmpd_service": True, "isi_ph_rpcd_service": True})
        powerscale_module_mock.protocol_api.get_ndmp_settings_global = MagicMock(side_effect=[
            MockSDKResponse(MockClusterServicesApi.GET_NDMP_DISABLED_RESPONSE),
            MockSDKResponse(MockClusterServicesApi.GET_NDMP_ENABLED_RESPONSE)])
        powerscale_module_mock.protocol_api.update_ndmp_settings_global = MagicMock(return_value=None)
        result = self._run_expect_fail()
        powerscale_module_mock.protocol_api.update_ndmp_settings_global.assert_called_once_with(
            ndmp_settings_global={'service': True})
        assert result['msg'] == MockClusterServicesApi.cli_only_message('isi_ph_rpcd')
        assert result['changed'] is True
        assert result['cluster_services_details']['ndmpd_service'] is True

    # U-CS-211: Only unsupported services: no PUT, both listed, changed false
    def test_only_unsupported_services(self, powerscale_module_mock):
        """Test only unsupported services lists all names with no change."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               {"isi_ph_rpcd_service": True, "isi_supportassist_service": False})
        result = self._run_expect_fail()
        assert result['msg'] == " ".join([MockClusterServicesApi.cli_only_message('isi_ph_rpcd'),
                                          MockClusterServicesApi.cli_only_message('isi_supportassist')])
        assert result['changed'] is False

    # U-CS-212: Mixed request in check mode: no PUT, same failure, changed true
    def test_mixed_check_mode(self, powerscale_module_mock):
        """Test a mixed request in check mode."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               {"ndmpd_service": True, "auditd_service": True})
        powerscale_module_mock.module.check_mode = True
        self._mock_service('protocol_api', 'get_ndmp_settings_global',
                           MockClusterServicesApi.GET_NDMP_DISABLED_RESPONSE, 'update_ndmp_settings_global')
        result = self._run_expect_fail()
        powerscale_module_mock.protocol_api.update_ndmp_settings_global.assert_not_called()
        assert result['msg'] == MockClusterServicesApi.AUDITD_MESSAGE
        assert result['changed'] is True

    # U-CS-213: Rerun of a mixed request: valid service unchanged, same failure
    def test_mixed_rerun_idempotent(self, powerscale_module_mock):
        """Test a rerun of a mixed request reports no change and the same failure."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS,
                               {"ndmpd_service": True, "isi_ph_rpcd_service": True})
        self._mock_service('protocol_api', 'get_ndmp_settings_global',
                           MockClusterServicesApi.GET_NDMP_ENABLED_RESPONSE, 'update_ndmp_settings_global')
        result = self._run_expect_fail()
        powerscale_module_mock.protocol_api.update_ndmp_settings_global.assert_not_called()
        assert result['msg'] == MockClusterServicesApi.cli_only_message('isi_ph_rpcd')
        assert result['changed'] is False
        assert result['cluster_services_details'] == {'ndmpd_service': True}

    # U-CS-214: Several valid and several unsupported: all PUTs made, each name listed once
    def test_mixed_multiple_valid_and_unsupported(self, powerscale_module_mock):
        """Test all valid changes land and every unsupported name is listed once."""
        self.set_module_params(MockClusterServicesApi.CLUSTER_SERVICES_COMMON_ARGS, {
            "snmp_service": True, "isi_migrate_service": False, "apache2_service": False,
            "isi_esrs_d_service": True, "isi_slow_op_monitor_d_service": True, "auditd_service": False})
        powerscale_module_mock.module._diff = True
        self._mock_service('protocol_api', 'get_snmp_settings',
                           MockClusterServicesApi.GET_SNMP_DISABLED_RESPONSE, 'update_snmp_settings')
        self._mock_service('sync_api', 'get_sync_settings',
                           MockClusterServicesApi.GET_SYNC_ON_RESPONSE, 'update_sync_settings')
        self._mock_service('protocol_api', 'get_http_settings',
                           MockClusterServicesApi.GET_HTTP_ENABLED_RESPONSE, 'update_http_settings')
        result = self._run_expect_fail()
        powerscale_module_mock.protocol_api.update_snmp_settings.assert_called_once_with(
            snmp_settings={'service': True})
        powerscale_module_mock.sync_api.update_sync_settings.assert_called_once_with(
            sync_settings={'service': 'off'})
        powerscale_module_mock.protocol_api.update_http_settings.assert_called_once_with(
            http_settings={'service': 'disabled'})
        expected = [MockClusterServicesApi.cli_only_message('isi_esrs_d'),
                    MockClusterServicesApi.cli_only_message('isi_slow_op_monitor_d'),
                    MockClusterServicesApi.AUDITD_MESSAGE]
        assert result['msg'] == " ".join(expected)
        for message in expected:
            assert result['msg'].count(message) == 1
        assert result['changed'] is True
        assert result['diff']['after'] == {'snmp_service': True, 'isi_migrate_service': False,
                                           'apache2_service': False}
