# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the MPA settings module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy
import pytest
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.mpa \
    import Mpa, get_mpa_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_mpa_api as MockMpaApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase

GLOBAL_PATH = '/platform/23/mpa/settings/global'
APPROVERS_PATH = '/platform/23/mpa/approvers'
DISABLED = {'mpa_enabled': False, 'last_update_time': -1}
ENABLED = {'mpa_enabled': True, 'last_update_time': 1700000000}
TWO_APPROVERS = {'approvers': MockMpaApi.APPROVERS['approvers'][:2]}
ONE_APPROVER = {'approvers': MockMpaApi.APPROVERS['approvers'][:1]}


class TestMpa(PowerScaleUnitBase):
    get_module_args = MockMpaApi.MPA_ARGS

    @pytest.fixture
    def module_object(self):
        return Mpa

    @pytest.fixture(autouse=True)
    def onefs_version(self, powerscale_module_mock):
        self.set_release(powerscale_module_mock, MockMpaApi.RELEASE_9_15)

    @staticmethod
    def set_release(module_mock, release):
        module_mock.isi_sdk.ClusterApi.return_value.get_cluster_config \
            .return_value = MockSDKResponse(release)

    @staticmethod
    def route(module_mock, responses):
        """Route call_api by (method, path); record every call."""
        def fake(path, method, *args, **kwargs):
            value = responses[(method, path)]
            if isinstance(value, list):
                value = value.pop(0)
            if isinstance(value, Exception):
                raise value
            return copy.deepcopy(value)
        module_mock.api_client.call_api.side_effect = fake

    @staticmethod
    def calls(module_mock):
        return [(c.args[1], c.args[0], c.kwargs.get('body'))
                for c in module_mock.api_client.call_api.call_args_list]

    def result(self, module_mock):
        return module_mock.module.exit_json.call_args.kwargs

    def enable_params(self, **extra):
        params = {'mpa_enabled': True, 'confirm_irreversible': True}
        params.update(extra)
        self.set_module_params(self.get_module_args, params)

    def test_enable_mpa(self, powerscale_module_mock):
        """AC-001: enabling MPA PUTs mpa_enabled and reports a change."""
        self.enable_params()
        self.route(powerscale_module_mock, {
            ('GET', GLOBAL_PATH): [DISABLED, ENABLED],
            ('GET', APPROVERS_PATH): TWO_APPROVERS,
            ('PUT', GLOBAL_PATH): {}})
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['changed'] is True
        assert result['mpa_settings']['mpa_enabled'] is True
        assert ('PUT', GLOBAL_PATH, {'mpa_enabled': True}) in \
            self.calls(powerscale_module_mock)

    def test_only_registered_approvers_counted(self, powerscale_module_mock):
        """AC-001: the approver check asks for Registered approvers."""
        self.enable_params()
        self.route(powerscale_module_mock, {
            ('GET', GLOBAL_PATH): [DISABLED, ENABLED],
            ('GET', APPROVERS_PATH): TWO_APPROVERS,
            ('PUT', GLOBAL_PATH): {}})
        powerscale_module_mock.perform_module_operation()
        approver_calls = [c for c in
                          powerscale_module_mock.api_client.call_api
                          .call_args_list if c.args[0] == APPROVERS_PATH]
        assert approver_calls[0].args[3] == [
            ('registration_status', 'Registered')]

    def test_idempotent_rerun(self, powerscale_module_mock):
        """AC-001: already enabled means no change and no PUT."""
        self.enable_params()
        self.route(powerscale_module_mock, {('GET', GLOBAL_PATH): ENABLED})
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['changed'] is False
        assert result['mpa_settings']['mpa_enabled'] is True
        assert all(c[0] == 'GET' for c in
                   self.calls(powerscale_module_mock))

    def test_idempotent_rerun_needs_no_confirmation(
            self, powerscale_module_mock):
        self.enable_params(confirm_irreversible=False)
        self.route(powerscale_module_mock, {('GET', GLOBAL_PATH): ENABLED})
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['changed'] is False

    def test_no_confirmation_fails_without_put(self, powerscale_module_mock):
        """AC-001: enabling needs confirm_irreversible and makes no PUT."""
        self.enable_params(confirm_irreversible=False)
        self.route(powerscale_module_mock, {
            ('GET', GLOBAL_PATH): DISABLED,
            ('GET', APPROVERS_PATH): TWO_APPROVERS})
        self.capture_fail_json_call(
            'confirm_irreversible', invoke_perform_module=True)
        assert all(c[0] == 'GET' for c in
                   self.calls(powerscale_module_mock))

    def test_fewer_than_two_approvers_fails_without_put(
            self, powerscale_module_mock):
        """AC-001: fewer than two registered approvers fails, no PUT."""
        self.enable_params()
        self.route(powerscale_module_mock, {
            ('GET', GLOBAL_PATH): DISABLED,
            ('GET', APPROVERS_PATH): ONE_APPROVER})
        self.capture_fail_json_call(
            'at least two registered approvers', invoke_perform_module=True)
        assert all(c[0] == 'GET' for c in
                   self.calls(powerscale_module_mock))

    def test_compliance_mode_refusal_fails(self, powerscale_module_mock):
        """AC-001: a Compliance Mode refusal from the cluster is surfaced."""
        self.enable_params()
        self.route(powerscale_module_mock, {
            ('GET', GLOBAL_PATH): DISABLED,
            ('GET', APPROVERS_PATH): TWO_APPROVERS,
            ('PUT', GLOBAL_PATH): MockApiException(
                403, '{"errors": [{"code": "AEC_FORBIDDEN", "message": '
                     '"MPA is not supported in Compliance Mode"}]}')})
        self.capture_fail_json_call(
            'Compliance Mode', invoke_perform_module=True)

    def test_other_put_error_fails(self, powerscale_module_mock):
        self.enable_params()
        self.route(powerscale_module_mock, {
            ('GET', GLOBAL_PATH): DISABLED,
            ('GET', APPROVERS_PATH): TWO_APPROVERS,
            ('PUT', GLOBAL_PATH): MockApiException(500, 'internal failure')})
        self.capture_fail_json_call(
            'Enabling MPA failed', invoke_perform_module=True)

    @pytest.mark.parametrize('current', [DISABLED, ENABLED])
    def test_disable_request_fails(self, powerscale_module_mock, current):
        """AC-002: disabling MPA fails and makes no PUT."""
        self.enable_params(mpa_enabled=False)
        self.route(powerscale_module_mock, {('GET', GLOBAL_PATH): current})
        self.capture_fail_json_call(
            'MPA cannot be disabled once enabled',
            invoke_perform_module=True)
        assert all(c[0] == 'GET' for c in
                   self.calls(powerscale_module_mock))

    def test_check_mode_makes_no_put(self, powerscale_module_mock):
        """AC-013: check mode predicts a change without a PUT."""
        self.enable_params()
        powerscale_module_mock.module.check_mode = True
        self.route(powerscale_module_mock, {
            ('GET', GLOBAL_PATH): DISABLED,
            ('GET', APPROVERS_PATH): TWO_APPROVERS})
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['changed'] is True
        assert all(c[0] == 'GET' for c in
                   self.calls(powerscale_module_mock))

    def test_check_mode_still_enforces_prerequisites(
            self, powerscale_module_mock):
        self.enable_params()
        powerscale_module_mock.module.check_mode = True
        self.route(powerscale_module_mock, {
            ('GET', GLOBAL_PATH): DISABLED,
            ('GET', APPROVERS_PATH): ONE_APPROVER})
        self.capture_fail_json_call(
            'at least two registered approvers', invoke_perform_module=True)

    def test_check_mode_idempotent(self, powerscale_module_mock):
        self.enable_params()
        powerscale_module_mock.module.check_mode = True
        self.route(powerscale_module_mock, {('GET', GLOBAL_PATH): ENABLED})
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['changed'] is False

    def test_old_onefs_fails(self, powerscale_module_mock):
        """AC-013: OneFS older than 9.14 fails with the named message."""
        self.enable_params()
        self.set_release(powerscale_module_mock, MockMpaApi.RELEASE_9_13)
        self.capture_fail_json_call(
            'This module requires OneFS 9.14 or later',
            invoke_perform_module=True)
        powerscale_module_mock.api_client.call_api.assert_not_called()

    def test_get_settings_error_fails(self, powerscale_module_mock):
        self.enable_params()
        self.route(powerscale_module_mock, {
            ('GET', GLOBAL_PATH): MockApiException(500, 'settings down')})
        self.capture_fail_json_call(
            'settings down', invoke_perform_module=True)

    def test_argument_spec(self):
        spec = get_mpa_parameters()
        assert spec['mpa_enabled']['required'] is True
        assert spec['mpa_enabled']['type'] == 'bool'
        assert spec['confirm_irreversible']['default'] is False
