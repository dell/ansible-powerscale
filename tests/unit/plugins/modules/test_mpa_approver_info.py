# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the MPA Approver Info module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy
import pytest
from mock.mock import MagicMock
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.mpa_approver_info \
    import MpaApproverInfo, get_mpa_approver_info_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_mpa_api as MockMpaApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase


class TestMpaApproverInfo(PowerScaleUnitBase):
    get_module_args = MockMpaApi.APPROVER_INFO_ARGS

    @pytest.fixture
    def module_object(self):
        return MpaApproverInfo

    @pytest.fixture(autouse=True)
    def onefs_version(self, powerscale_module_mock):
        self.set_release(powerscale_module_mock, MockMpaApi.RELEASE_9_15)

    @staticmethod
    def set_release(module_mock, release):
        module_mock.isi_sdk.ClusterApi.return_value.get_cluster_config \
            .return_value = MockSDKResponse(release)

    def result(self, module_mock):
        return module_mock.module.exit_json.call_args.kwargs

    def test_list_all_approvers(self, powerscale_module_mock):
        """AC-003: list all approvers."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.APPROVERS)
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['changed'] is False
        assert [a['approver_id'] for a in result['approvers']] == \
            ['alice', 'bob', 'carol']
        args, _ = powerscale_module_mock.api_client.call_api.call_args
        assert args[0] == '/platform/23/mpa/approvers'
        assert args[1] == 'GET'
        assert args[3] == []

    def test_filter_by_registration_status(self, powerscale_module_mock):
        """AC-003: filter approvers by registration status."""
        self.set_module_params(self.get_module_args,
                               {'registration_status': 'Registered'})
        powerscale_module_mock.api_client.call_api.return_value = {
            'approvers': MockMpaApi.APPROVERS['approvers'][:2]}
        powerscale_module_mock.perform_module_operation()
        args, _ = powerscale_module_mock.api_client.call_api.call_args
        assert args[3] == [('registration_status', 'Registered')]
        assert len(self.result(powerscale_module_mock)['approvers']) == 2

    def test_view_one_approver(self, powerscale_module_mock):
        """AC-003: view a single approver."""
        self.set_module_params(self.get_module_args, {'approver_id': 'bob'})
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.APPROVERS)
        powerscale_module_mock.perform_module_operation()
        approvers = self.result(powerscale_module_mock)['approvers']
        assert len(approvers) == 1
        assert approvers[0]['approver_id'] == 'bob'

    def test_approver_not_found_fails(self, powerscale_module_mock):
        """AC-003: an unknown approver fails with a clear message."""
        self.set_module_params(self.get_module_args, {'approver_id': 'zed'})
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.APPROVERS)
        self.capture_fail_json_call(
            "MPA approver 'zed' not found", invoke_perform_module=True)

    def test_empty_list(self, powerscale_module_mock):
        """AC-003: no approvers registered returns an empty list."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.api_client.call_api.return_value = {
            'approvers': []}
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['approvers'] == []

    def test_check_mode_is_read_only(self, powerscale_module_mock):
        """AC-013: check mode behaves identically and changes nothing."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.APPROVERS)
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['changed'] is False and len(result['approvers']) == 3
        methods = {c.args[1] for c in
                   powerscale_module_mock.api_client.call_api.call_args_list}
        assert methods == {'GET'}

    def test_old_onefs_fails(self, powerscale_module_mock):
        """AC-013: OneFS older than 9.14 fails with the named message."""
        self.set_module_params(self.get_module_args, {})
        self.set_release(powerscale_module_mock, MockMpaApi.RELEASE_9_13)
        self.capture_fail_json_call(
            'This module requires OneFS 9.14 or later',
            invoke_perform_module=True)
        powerscale_module_mock.api_client.call_api.assert_not_called()

    def test_api_error_fails(self, powerscale_module_mock):
        """AC-003: an API error fails the module."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.api_client.call_api.side_effect = \
            MockApiException(500, 'internal failure')
        self.capture_fail_json_call(
            'internal failure', invoke_perform_module=True)

    def test_argument_spec(self):
        spec = get_mpa_approver_info_parameters()
        assert spec['registration_status']['choices'] == [
            'Registration_Initiated', 'Pending_Approval', 'Registered',
            'Registration_Denied']
        assert spec['approver_id']['type'] == 'str'
