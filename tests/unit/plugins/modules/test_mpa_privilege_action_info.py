# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the MPA Privilege Action Info module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy
import pytest
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules \
    .mpa_privilege_action_info import MpaPrivilegeActionInfo, \
    get_mpa_privilege_action_info_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_mpa_api as MockMpaApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase


class TestMpaPrivilegeActionInfo(PowerScaleUnitBase):
    get_module_args = MockMpaApi.PRIVILEGE_ACTION_INFO_ARGS

    @pytest.fixture
    def module_object(self):
        return MpaPrivilegeActionInfo

    @pytest.fixture(autouse=True)
    def onefs_version(self, powerscale_module_mock):
        self.set_release(powerscale_module_mock, MockMpaApi.RELEASE_9_15)

    @staticmethod
    def set_release(module_mock, release):
        module_mock.isi_sdk.ClusterApi.return_value.get_cluster_config \
            .return_value = MockSDKResponse(release)

    def result(self, module_mock):
        return module_mock.module.exit_json.call_args.kwargs

    def test_list_actions_flattened_with_creation_flags(
            self, powerscale_module_mock):
        """AC-006: gated actions listed with manual/auto creation flags."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.PRIVILEGE_ACTION_METADATA)
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['changed'] is False
        actions = result['privileged_actions']
        assert [a['action'] for a in actions] == [
            'delete_snapshot', 'modify_snapshot_name', 'apply_hardening']
        hardening = actions[2]
        assert hardening['service'] == 'hardening'
        assert hardening['display_name'] == 'Apply hardening'
        assert hardening['manual_creation'] is True
        assert hardening['auto_creation'] is True
        assert hardening['number_of_approvals_required'] == 2
        assert actions[0]['manual_creation'] is False
        args, _ = powerscale_module_mock.api_client.call_api.call_args
        assert args[0] == \
            '/platform/23/mpa/settings/privilege-action/metadata'
        assert args[3] == []

    def test_filters_sent_as_query(self, powerscale_module_mock):
        """AC-006: service, action and manual filters go to the cluster."""
        self.set_module_params(self.get_module_args, {
            'service': 'hardening', 'action': 'apply_hardening',
            'manual': True})
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.PRIVILEGE_ACTION_METADATA)
        powerscale_module_mock.perform_module_operation()
        args, _ = powerscale_module_mock.api_client.call_api.call_args
        assert dict(args[3]) == {'service': 'hardening',
                                 'action': 'apply_hardening',
                                 'manual': 'true'}

    def test_manual_false_filter_is_sent(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {'manual': False})
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.PRIVILEGE_ACTION_METADATA)
        powerscale_module_mock.perform_module_operation()
        args, _ = powerscale_module_mock.api_client.call_api.call_args
        assert dict(args[3]) == {'manual': 'false'}

    def test_empty_metadata(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.api_client.call_api.return_value = {
            'privileged-actions-metadata': []}
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['privileged_actions'] == []

    def test_action_without_request_metadata(self, powerscale_module_mock):
        """Missing optional keys are tolerated."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.api_client.call_api.return_value = {
            'privileged-actions-metadata': [{
                'service': 's', 'actions': [
                    {'action_metadata': {'id': 'a'}}]}]}
        powerscale_module_mock.perform_module_operation()
        action = self.result(powerscale_module_mock)[
            'privileged_actions'][0]
        assert action['action'] == 'a'
        assert action['manual_creation'] is None
        assert action['auto_creation'] is None

    def test_mpa_not_enabled_fails_clearly(self, powerscale_module_mock):
        """The cluster refuses the call when MPA is disabled."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.api_client.call_api.side_effect = \
            MockApiException(400, MockMpaApi.MPA_DISABLED_ERROR)
        self.capture_fail_json_call(
            'Multi-Party Authorization is not enabled',
            invoke_perform_module=True)

    def test_check_mode_is_read_only(self, powerscale_module_mock):
        """AC-013: check mode behaves identically and changes nothing."""
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.api_client.call_api.return_value = \
            copy.deepcopy(MockMpaApi.PRIVILEGE_ACTION_METADATA)
        powerscale_module_mock.perform_module_operation()
        assert len(self.result(powerscale_module_mock)[
            'privileged_actions']) == 3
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

    def test_argument_spec(self):
        spec = get_mpa_privilege_action_info_parameters()
        assert spec['service']['type'] == 'str'
        assert spec['action']['type'] == 'str'
        assert spec['manual']['type'] == 'bool'
