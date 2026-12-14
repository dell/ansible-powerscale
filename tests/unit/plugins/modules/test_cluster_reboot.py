# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the Cluster Reboot module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.cluster_reboot \
    import ClusterReboot, get_cluster_reboot_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_hardening_api as Mock
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase

NODES_PATH = '/platform/5/cluster/nodes'
ROLLING_PATH = '/platform/14/upgrade/cluster/rolling-reboot'
NODES = {'nodes': [{'lnn': n, 'id': n} for n in (1, 2, 3, 4)], 'total': 4}
CONFIRM_ERROR = 'confirm_reboot must be true to perform a reboot'
ARGS = dict(Mock.BASE_ARGS, reboot_type='rolling', node_lnn=None,
            confirm_reboot=True, drain_timeout=None, alert_timeout=None)


def node_path(lnn):
    return '/platform/5/cluster/nodes/%d/reboot' % lnn


class TestClusterReboot(PowerScaleUnitBase):
    get_module_args = ARGS

    @pytest.fixture
    def module_object(self):
        return ClusterReboot

    @pytest.fixture(autouse=True)
    def onefs_version(self, powerscale_module_mock):
        self.set_release(powerscale_module_mock, Mock.RELEASE_9_15)

    @staticmethod
    def set_release(module_mock, release):
        module_mock.isi_sdk.ClusterApi.return_value.get_cluster_config \
            .return_value = MockSDKResponse(release)

    @staticmethod
    def cluster(module_mock, routes=None):
        base = {NODES_PATH: NODES, ('POST', ROLLING_PATH): {}}
        base.update(dict((('POST', node_path(n)), {'errors': []})
                         for n in (1, 2, 3, 4)))
        base.update(routes or {})
        module_mock.api_client.call_api.side_effect = Mock.FakeCluster(base)

    def run(self, module_mock, params=None):
        self.set_module_params(self.get_module_args, params or {})
        module_mock.perform_module_operation()
        return module_mock.module.exit_json.call_args.kwargs

    @staticmethod
    def posts(module_mock):
        return [(c.args[0], c.kwargs.get('body'))
                for c in module_mock.api_client.call_api.call_args_list
                if c.args[1] == 'POST']

    # Explicit reboot only (AC-015)

    def test_rolling_reboot(self, powerscale_module_mock):
        """AC-015: confirm_reboot true starts a rolling reboot."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock)
        assert result['changed'] is True
        assert result['msg'] == 'Rolling reboot started'
        assert result['reboot_type'] == 'rolling'
        assert self.posts(powerscale_module_mock) == [(ROLLING_PATH, {})]

    def test_rolling_reboot_drain_options(self, powerscale_module_mock):
        """AC-015: drain and alert timeouts are passed to the API."""
        self.cluster(powerscale_module_mock)
        self.run(powerscale_module_mock,
                 {'drain_timeout': 600, 'alert_timeout': 300})
        assert self.posts(powerscale_module_mock) == [
            (ROLLING_PATH, {'drain_timeout': 600, 'alert_timeout': 300})]

    def test_alert_timeout_must_be_below_drain(self, powerscale_module_mock):
        """AC-015: an alert timeout not below the drain timeout fails."""
        self.cluster(powerscale_module_mock)
        self.set_module_params(self.get_module_args,
                               {'drain_timeout': 300, 'alert_timeout': 300})
        self.capture_fail_json_call(
            'alert_timeout must be less than drain_timeout',
            invoke_perform_module=True)
        assert self.posts(powerscale_module_mock) == []

    def test_node_reboot(self, powerscale_module_mock):
        """AC-015: a node reboot calls the node reboot API."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock,
                          {'reboot_type': 'node', 'node_lnn': 2})
        assert result['changed'] is True
        assert result['msg'] == 'Reboot of node 2 requested'
        assert result['node_lnn'] == 2
        assert self.posts(powerscale_module_mock) == [(node_path(2), {})]

    def test_node_reboot_without_lnn_fails(self, powerscale_module_mock):
        """AC-015: a node reboot needs node_lnn."""
        self.cluster(powerscale_module_mock)
        self.set_module_params(self.get_module_args, {'reboot_type': 'node'})
        self.capture_fail_json_call('node_lnn is required',
                                    invoke_perform_module=True)
        assert self.posts(powerscale_module_mock) == []

    def test_unknown_node_fails(self, powerscale_module_mock):
        """AC-015: an LNN not in the cluster fails and lists valid LNNs."""
        self.cluster(powerscale_module_mock)
        self.set_module_params(self.get_module_args,
                               {'reboot_type': 'node', 'node_lnn': 9})
        self.capture_fail_json_call(
            'Node 9 is not in the cluster. Valid node LNNs: 1, 2, 3, 4',
            invoke_perform_module=True)
        assert self.posts(powerscale_module_mock) == []

    def test_node_reboot_error_fails(self, powerscale_module_mock):
        """AC-015: node errors in the reboot response fail the module."""
        self.cluster(powerscale_module_mock, {
            ('POST', node_path(3)): {'errors': [
                {'code': 'AEC_EXCEPTION', 'message': 'node is down'}]}})
        self.set_module_params(self.get_module_args,
                               {'reboot_type': 'node', 'node_lnn': 3})
        self.capture_fail_json_call('Reboot of node 3 failed: node is down',
                                    invoke_perform_module=True)

    def test_rolling_reboot_api_error_fails(self, powerscale_module_mock):
        """AC-015: an API error fails with the cluster message."""
        self.cluster(powerscale_module_mock, {
            ('POST', ROLLING_PATH): MockApiException(
                400, '{"errors": [{"code": "AEC_CONFLICT", "message": '
                     '"An upgrade is in progress"}]}')})
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call(
            'Rolling reboot failed: ', invoke_perform_module=True)
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert 'An upgrade is in progress' in msg

    @pytest.mark.parametrize('confirm', [False, None])
    @pytest.mark.parametrize('params', [
        {}, {'reboot_type': 'node', 'node_lnn': 1}])
    def test_no_confirm_no_api_call(self, powerscale_module_mock, confirm,
                                    params):
        """AC-015: without confirm_reboot true no API call is made."""
        self.cluster(powerscale_module_mock)
        self.set_module_params(self.get_module_args,
                               dict(params, confirm_reboot=confirm))
        self.capture_fail_json_call(CONFIRM_ERROR,
                                    invoke_perform_module=True)
        powerscale_module_mock.api_client.call_api.assert_not_called()
        powerscale_module_mock.isi_sdk.ClusterApi.assert_not_called()

    def test_no_confirm_in_check_mode_fails(self, powerscale_module_mock):
        """AC-015: the guard also applies in check mode."""
        self.cluster(powerscale_module_mock)
        powerscale_module_mock.module.check_mode = True
        self.set_module_params(self.get_module_args,
                               {'confirm_reboot': False})
        self.capture_fail_json_call(CONFIRM_ERROR,
                                    invoke_perform_module=True)

    def test_mpa_pending_surfaces_request_id(self, powerscale_module_mock):
        """AC-015: if the reboot is MPA-gated, the request ID is returned."""
        self.cluster(powerscale_module_mock, {
            ('POST', ROLLING_PATH): MockApiException(
                403, Mock.MPA_PENDING_ERROR)})
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call('MPA request req-2001 is pending',
                                    invoke_perform_module=True)
        kwargs = powerscale_module_mock.module.fail_json.call_args.kwargs
        assert kwargs['mpa_request_id'] == 'req-2001'

    # Check mode (AC-013)

    def test_check_mode_rolling(self, powerscale_module_mock):
        """AC-013: check mode makes no reboot call."""
        self.cluster(powerscale_module_mock)
        powerscale_module_mock.module.check_mode = True
        result = self.run(powerscale_module_mock)
        assert result['changed'] is True
        assert result['msg'] == 'would perform rolling reboot'
        assert self.posts(powerscale_module_mock) == []

    def test_check_mode_node(self, powerscale_module_mock):
        """AC-013: check mode for a node reboot names the node."""
        self.cluster(powerscale_module_mock)
        powerscale_module_mock.module.check_mode = True
        result = self.run(powerscale_module_mock,
                          {'reboot_type': 'node', 'node_lnn': 4})
        assert result['msg'] == 'would reboot node 4'
        assert self.posts(powerscale_module_mock) == []

    def test_check_mode_validates_node(self, powerscale_module_mock):
        """AC-013: check mode still validates the node LNN."""
        self.cluster(powerscale_module_mock)
        powerscale_module_mock.module.check_mode = True
        self.set_module_params(self.get_module_args,
                               {'reboot_type': 'node', 'node_lnn': 9})
        self.capture_fail_json_call('Node 9 is not in the cluster',
                                    invoke_perform_module=True)

    def test_old_onefs_fails(self, powerscale_module_mock):
        """AC-013: OneFS older than 9.14 fails with the named message."""
        self.cluster(powerscale_module_mock)
        self.set_module_params(self.get_module_args, {})
        self.set_release(powerscale_module_mock, Mock.RELEASE_9_13)
        self.capture_fail_json_call(
            'This module requires OneFS 9.14 or later',
            invoke_perform_module=True)
        assert self.posts(powerscale_module_mock) == []

    def test_argument_spec(self):
        spec = get_cluster_reboot_parameters()
        assert spec['reboot_type'] == {'type': 'str', 'required': True,
                                       'choices': ['node', 'rolling']}
        assert spec['node_lnn'] == {'type': 'int'}
        assert spec['confirm_reboot'] == {'type': 'bool', 'default': False}
        assert spec['drain_timeout'] == {'type': 'int'}
        assert spec['alert_timeout'] == {'type': 'int'}
