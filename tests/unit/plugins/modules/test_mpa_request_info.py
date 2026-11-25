# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the MPA Request Info module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy
import pytest
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.mpa_request_info \
    import MpaRequestInfo, get_mpa_request_info_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_mpa_api as MockMpaApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase


class TestMpaRequestInfo(PowerScaleUnitBase):
    get_module_args = MockMpaApi.REQUEST_INFO_ARGS

    @pytest.fixture
    def module_object(self):
        return MpaRequestInfo

    @pytest.fixture(autouse=True)
    def onefs_version(self, powerscale_module_mock):
        self.set_release(powerscale_module_mock, MockMpaApi.RELEASE_9_15)

    @staticmethod
    def set_release(module_mock, release):
        module_mock.isi_sdk.ClusterApi.return_value.get_cluster_config \
            .return_value = MockSDKResponse(release)

    def result(self, module_mock):
        return module_mock.module.exit_json.call_args.kwargs

    def calls(self, module_mock):
        return module_mock.api_client.call_api.call_args_list

    def test_list_all_requests(self, powerscale_module_mock):
        """AC-005: list all requests."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.REQUESTS)
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['changed'] is False
        assert [r['id'] for r in result['requests']] == \
            ['req-1001', 'req-1002']
        args = self.calls(powerscale_module_mock)[0].args
        assert args[0] == '/platform/23/mpa/requests'
        assert args[1] == 'GET'
        assert args[3] == []

    @pytest.mark.parametrize('params, expected', [
        ({'status': 'pending'}, [('status', 'pending')]),
        ({'action': 'apply_hardening'}, [('action', 'apply_hardening')]),
        ({'service': 'hardening'}, [('service', 'hardening')]),
        ({'created_by': 'root'}, [('created_by', 'root')]),
        ({'request_for': 'root'}, [('request_for', 'root')]),
        ({'zone': 'System'}, [('zone', 'System')]),
        ({'status': 'approved', 'service': 'hardening', 'limit': 10},
         [('status', 'approved'), ('service', 'hardening'),
          ('limit', 10)]),
    ])
    def test_filters_are_sent_as_query(self, powerscale_module_mock,
                                       params, expected):
        """AC-005: filters map to the documented query parameters."""
        self.set_module_params(self.get_module_args, params)
        powerscale_module_mock.api_client.call_api.return_value = {
            'requests': [MockMpaApi.REQUEST_PENDING], 'resume': None}
        powerscale_module_mock.perform_module_operation()
        query = self.calls(powerscale_module_mock)[0].args[3]
        assert sorted(query) == sorted(expected)

    def test_pagination_follows_resume(self, powerscale_module_mock):
        """AC-005: every page is collected; resume is sent alone."""
        self.set_module_params(self.get_module_args,
                               {'status': 'pending', 'limit': 1})
        powerscale_module_mock.api_client.call_api.side_effect = [
            {'requests': [MockMpaApi.REQUEST_PENDING], 'resume': 'tok-1'},
            {'requests': [MockMpaApi.REQUEST_APPROVED], 'resume': None},
        ]
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert [r['id'] for r in result['requests']] == \
            ['req-1001', 'req-1002']
        second = self.calls(powerscale_module_mock)[1].args
        assert second[3] == [('resume', 'tok-1')]

    def test_view_one_request(self, powerscale_module_mock):
        """AC-005: view one request with approvals and timestamps."""
        self.set_module_params(self.get_module_args,
                               {'request_id': 'req-1002'})
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.REQUEST_DETAIL)
        powerscale_module_mock.perform_module_operation()
        requests = self.result(powerscale_module_mock)['requests']
        assert len(requests) == 1
        request = requests[0]
        for key in ('action', 'status', 'created_by', 'creation_time',
                    'last_update_time', 'zone_id', 'approvals'):
            assert key in request
        assert request['approvals'][0]['approval_valid_before'] == \
            1700600000
        args = self.calls(powerscale_module_mock)[0].args
        assert args[0] == '/platform/23/mpa/requests/req-1002'
        assert args[3] == []

    def test_view_one_request_in_zone(self, powerscale_module_mock):
        """AC-005: the zone is passed when viewing one request."""
        self.set_module_params(self.get_module_args,
                               {'request_id': 'req-1002', 'zone': 'z1'})
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.REQUEST_DETAIL)
        powerscale_module_mock.perform_module_operation()
        assert self.calls(powerscale_module_mock)[0].args[3] == \
            [('zone', 'z1')]

    def test_request_not_found_404(self, powerscale_module_mock):
        """AC-005: a missing request fails with a not-found message."""
        self.set_module_params(self.get_module_args,
                               {'request_id': 'req-9999'})
        powerscale_module_mock.api_client.call_api.side_effect = \
            MockApiException(404, MockMpaApi.REQUEST_NOT_FOUND_ERROR)
        self.capture_fail_json_call(
            "MPA request 'req-9999' not found", invoke_perform_module=True)

    def test_request_not_found_empty(self, powerscale_module_mock):
        """AC-005: an empty response for one request is not-found."""
        self.set_module_params(self.get_module_args,
                               {'request_id': 'req-9999'})
        powerscale_module_mock.api_client.call_api.return_value = {
            'requests': []}
        self.capture_fail_json_call(
            "MPA request 'req-9999' not found", invoke_perform_module=True)

    def test_view_api_error_fails(self, powerscale_module_mock):
        """AC-005: other errors when viewing a request fail the module."""
        self.set_module_params(self.get_module_args,
                               {'request_id': 'req-1002'})
        powerscale_module_mock.api_client.call_api.side_effect = \
            MockApiException(500, 'internal failure')
        self.capture_fail_json_call('internal failure',
                                    invoke_perform_module=True)

    def test_list_api_error_fails(self, powerscale_module_mock):
        """AC-005: an API error when listing fails the module."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.api_client.call_api.side_effect = \
            MockApiException(400, MockMpaApi.MPA_DISABLED_ERROR)
        self.capture_fail_json_call('Multi-Party Authorization is not '
                                    'enabled', invoke_perform_module=True)

    def test_empty_list(self, powerscale_module_mock):
        """AC-005: no requests returns an empty list."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.api_client.call_api.return_value = {
            'requests': [], 'resume': None}
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['requests'] == []

    def test_check_mode_is_read_only(self, powerscale_module_mock):
        """AC-013: check mode issues only GET calls."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.REQUESTS)
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['changed'] is False
        methods = {c.args[1] for c in self.calls(powerscale_module_mock)}
        assert methods == {'GET'}

    def test_old_onefs_fails(self, powerscale_module_mock):
        """AC-013: OneFS older than 9.14 fails with the named message."""
        self.set_module_params(self.get_module_args, {})
        self.set_release(powerscale_module_mock, MockMpaApi.RELEASE_9_13)
        self.capture_fail_json_call(
            'This module requires OneFS 9.14 or later',
            invoke_perform_module=True)
        powerscale_module_mock.api_client.call_api.assert_not_called()

    def test_argument_spec(self):
        spec = get_mpa_request_info_parameters()
        assert spec['status']['choices'] == [
            'approved', 'cancelled', 'completed', 'pending', 'rejected']
        assert spec['limit']['type'] == 'int'
        for key in ('request_id', 'action', 'service', 'created_by',
                    'request_for', 'zone'):
            assert spec[key]['type'] == 'str'
        assert 'resume' not in spec
