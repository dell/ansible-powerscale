# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the Hardening module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.hardening \
    import Hardening, get_hardening_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_hardening_api as Mock
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_mpa_api as MpaMock
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase

HANDLER = 'ansible_collections.dellemc.powerscale.plugins.module_utils.' \
          'storage.dell.mpa_handler.'
REQUEST_PATH = '/platform/23/mpa/requests/req-2001'


def mpa_pending():
    return MockApiException(403, Mock.MPA_PENDING_ERROR)


def request(status):
    return {'requests': [{'id': 'req-2001', 'status': status}]}


class TestHardening(PowerScaleUnitBase):
    get_module_args = Mock.HARDENING_ARGS

    @pytest.fixture
    def module_object(self):
        return Hardening

    @pytest.fixture(autouse=True)
    def onefs_version(self, powerscale_module_mock):
        self.set_release(powerscale_module_mock, Mock.RELEASE_9_15)

    @staticmethod
    def set_release(module_mock, release):
        module_mock.isi_sdk.ClusterApi.return_value.get_cluster_config \
            .return_value = MockSDKResponse(release)

    @staticmethod
    def cluster(module_mock, routes=None, root_lockdown=False, stig=False,
                **path_routes):
        base = {Mock.LIST_PATH: Mock.profiles(root_lockdown, stig),
                ('POST', Mock.APPLY_PATH): Mock.APPLY_RESPONSE,
                ('POST', Mock.DISABLE_PATH): Mock.DISABLE_RESPONSE}
        base.update(Mock.ALL_PREREQS_MET)
        base.update(routes or {})
        base.update(path_routes)
        fake = Mock.FakeCluster(base)
        module_mock.api_client.call_api.side_effect = fake
        return fake

    def run(self, module_mock, params=None):
        self.set_module_params(self.get_module_args, params or {})
        module_mock.perform_module_operation()
        return module_mock.module.exit_json.call_args.kwargs

    @staticmethod
    def posts(module_mock):
        return [(c.args[0], c.kwargs.get('body'))
                for c in module_mock.api_client.call_api.call_args_list
                if c.args[1] == 'POST']

    # Apply and remove (AC-008)

    def test_apply(self, powerscale_module_mock):
        """AC-008: an unapplied profile is applied."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock)
        assert result['changed'] is True
        assert result['message'] == 'Hardening profile applied'
        assert self.posts(powerscale_module_mock) == [
            (Mock.APPLY_PATH, {'profile': 'root-lockdown'})]

    def test_apply_idempotent(self, powerscale_module_mock):
        """AC-008: an applied profile is not applied again."""
        self.cluster(powerscale_module_mock, root_lockdown=True)
        result = self.run(powerscale_module_mock)
        assert result['changed'] is False
        assert self.posts(powerscale_module_mock) == []

    def test_remove(self, powerscale_module_mock):
        """AC-008: an applied profile is removed."""
        self.cluster(powerscale_module_mock, stig=True)
        result = self.run(powerscale_module_mock,
                          {'profile': 'STIG', 'action': 'remove'})
        assert result['changed'] is True
        assert result['message'] == 'Hardening profile disabled'
        assert self.posts(powerscale_module_mock) == [
            (Mock.DISABLE_PATH, {'profile': 'STIG'})]

    def test_remove_idempotent(self, powerscale_module_mock):
        """AC-008: an unapplied profile is not removed again."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock,
                          {'profile': 'STIG', 'action': 'remove'})
        assert result['changed'] is False
        assert self.posts(powerscale_module_mock) == []

    def test_remove_force_runs_when_not_applied(self, powerscale_module_mock):
        """The second root-lockdown disable runs although it shows removed."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock, {'action': 'remove',
                                                   'force': True})
        assert result['changed'] is True
        assert result['message'] == 'Hardening profile disabled'
        assert self.posts(powerscale_module_mock) == [
            (Mock.DISABLE_PATH, {'profile': 'root-lockdown'})]

    def test_remove_force_check_mode(self, powerscale_module_mock):
        """Check mode reports a change for a forced remove and posts nothing."""
        self.cluster(powerscale_module_mock)
        powerscale_module_mock.module.check_mode = True
        result = self.run(powerscale_module_mock, {'action': 'remove',
                                                   'force': True})
        assert result['changed'] is True
        assert self.posts(powerscale_module_mock) == []

    def test_remove_force_through_mpa(self, powerscale_module_mock):
        """A forced remove is held for MPA like any other remove."""
        self.cluster(powerscale_module_mock, {
            ('POST', Mock.DISABLE_PATH): mpa_pending()})
        self.set_module_params(self.get_module_args,
                               {'action': 'remove', 'force': True})
        self.capture_fail_json_call('req-2001', invoke_perform_module=True)

    def test_apply_ignores_force(self, powerscale_module_mock):
        """force does not make an apply of an applied profile run again."""
        self.cluster(powerscale_module_mock, root_lockdown=True)
        result = self.run(powerscale_module_mock, {'force': True})
        assert result['changed'] is False
        assert self.posts(powerscale_module_mock) == []

    def test_remove_without_force_stays_idempotent(self,
                                                   powerscale_module_mock):
        """Without force a removed profile is not removed again."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock, {'action': 'remove'})
        assert result['changed'] is False
        assert self.posts(powerscale_module_mock) == []

    def test_result_includes_profile_state(self, powerscale_module_mock):
        """AC-008: the result reports the profile and applied state."""
        self.cluster(powerscale_module_mock, root_lockdown=True)
        result = self.run(powerscale_module_mock)
        assert result['profile'] == {
            'name': 'root-lockdown', 'applied': True,
            'description': 'Enable security settings that disable the root '
                           'account.'}

    def test_unknown_profile(self, powerscale_module_mock):
        """AC-008: an unknown profile fails and lists the valid ones."""
        self.cluster(powerscale_module_mock)
        self.set_module_params(self.get_module_args, {'profile': 'bogus'})
        self.capture_fail_json_call(
            'Unknown profile. Valid profiles: root-lockdown, STIG',
            invoke_perform_module=True)
        assert self.posts(powerscale_module_mock) == []

    @pytest.mark.parametrize('profile, applied', [
        ('root-lockdown', {'stig': True}),
        ('STIG', {'root_lockdown': True}),
    ])
    def test_mutual_exclusivity(self, powerscale_module_mock, profile,
                                applied):
        """AC-008: root-lockdown and STIG cannot both be applied."""
        self.cluster(powerscale_module_mock, **applied)
        self.set_module_params(self.get_module_args, {'profile': profile})
        self.capture_fail_json_call(
            'STIG and root-lockdown cannot both be applied simultaneously',
            invoke_perform_module=True)
        assert self.posts(powerscale_module_mock) == []

    def test_remove_ignores_exclusivity(self, powerscale_module_mock):
        """AC-008: removing a profile is allowed while the other is on."""
        self.cluster(powerscale_module_mock, root_lockdown=True, stig=True)
        result = self.run(powerscale_module_mock,
                          {'profile': 'STIG', 'action': 'remove'})
        assert result['changed'] is True

    def test_apply_error_fails(self, powerscale_module_mock):
        """AC-008: a non-MPA API error fails with the cluster message."""
        self.cluster(powerscale_module_mock, {
            ('POST', Mock.APPLY_PATH): MockApiException(
                403, Mock.LICENSE_NOT_INSTALLED_ERROR)})
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call(
            "Failed to apply hardening profile 'root-lockdown'",
            invoke_perform_module=True)
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert 'not currently installed' in msg

    def test_apply_required_rules_failed_fails(self, powerscale_module_mock):
        """Live OneFS: a 2xx reply with failed required rules is a failure."""
        self.cluster(powerscale_module_mock, {
            ('POST', Mock.APPLY_PATH): Mock.APPLY_RULES_FAILED_RESPONSE})
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call(
            "Hardening profile 'root-lockdown' was not applied: Required "
            "rules failed before apply. The compadmin user must have a valid "
            "shell.", invoke_perform_module=True)

    # Check mode (AC-013)

    @pytest.mark.parametrize('params, applied', [
        ({}, {}),
        ({'profile': 'STIG', 'action': 'remove'}, {'stig': True}),
    ])
    def test_check_mode(self, powerscale_module_mock, params, applied):
        """AC-013: check mode makes no POST and returns changed: true."""
        self.cluster(powerscale_module_mock, **applied)
        powerscale_module_mock.module.check_mode = True
        result = self.run(powerscale_module_mock, params)
        assert result['changed'] is True
        assert self.posts(powerscale_module_mock) == []

    def test_check_mode_idempotent(self, powerscale_module_mock):
        """AC-013: check mode reports no change when none is needed."""
        self.cluster(powerscale_module_mock, root_lockdown=True)
        powerscale_module_mock.module.check_mode = True
        assert self.run(powerscale_module_mock)['changed'] is False

    def test_old_onefs_fails(self, powerscale_module_mock):
        """AC-013: OneFS older than 9.14 fails with the named message."""
        self.set_module_params(self.get_module_args, {})
        self.set_release(powerscale_module_mock, Mock.RELEASE_9_13)
        self.capture_fail_json_call(
            'This module requires OneFS 9.14 or later',
            invoke_perform_module=True)
        powerscale_module_mock.api_client.call_api.assert_not_called()

    # check_prerequisites (AC-010)

    def test_prerequisites_met(self, powerscale_module_mock):
        """AC-010: all prerequisites met continues with the apply."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock,
                          {'check_prerequisites': True})
        assert result['changed'] is True
        assert result['prerequisites'] == {'met': True, 'missing': []}
        assert len(self.posts(powerscale_module_mock)) == 1

    @pytest.mark.parametrize('routes, missing', [
        ({Mock.HARDENING_LICENSE_PATH:
          Mock.license_status('HARDENING', 'Unlicensed')},
         ['Hardening license is not active']),
        ({Mock.SMARTLOCK_LICENSE_PATH:
          Mock.license_status('SMARTLOCK', 'Expired')},
         ['SmartLock license is not active']),
        ({Mock.COMPADMIN_PATH: Mock.user(False)},
         ['compadmin user is not enabled']),
        ({Mock.SECURITYADMIN_PATH: Mock.members('auditor')},
         ['No user has both the SystemAdmin and SecurityAdmin roles']),
    ])
    def test_prerequisite_missing(self, powerscale_module_mock, routes,
                                  missing):
        """AC-010: each missing prerequisite is named; no change is made."""
        self.cluster(powerscale_module_mock, **routes)
        self.set_module_params(self.get_module_args,
                               {'check_prerequisites': True})
        self.capture_fail_json_call(
            'Root Lockdown prerequisites not met: %s' % missing[0],
            invoke_perform_module=True)
        kwargs = powerscale_module_mock.module.fail_json.call_args.kwargs
        assert kwargs['missing_prerequisites'] == missing
        assert self.posts(powerscale_module_mock) == []

    def test_all_prerequisites_missing(self, powerscale_module_mock):
        """AC-010: every missing prerequisite is named together."""
        self.cluster(powerscale_module_mock, {
            Mock.HARDENING_LICENSE_PATH:
                Mock.license_status('HARDENING', 'Unlicensed'),
            Mock.SMARTLOCK_LICENSE_PATH:
                Mock.license_status('SMARTLOCK', 'Unlicensed'),
            Mock.COMPADMIN_PATH: Mock.user(False),
            Mock.SYSTEMADMIN_PATH: Mock.members()})
        self.set_module_params(self.get_module_args,
                               {'check_prerequisites': True})
        self.capture_fail_json_call('Root Lockdown prerequisites not met',
                                    invoke_perform_module=True)
        kwargs = powerscale_module_mock.module.fail_json.call_args.kwargs
        assert kwargs['missing_prerequisites'] == [
            'Hardening license is not active',
            'SmartLock license is not active',
            'compadmin user is not enabled',
            'No user has both the SystemAdmin and SecurityAdmin roles']

    @pytest.mark.parametrize('shell', ['/bin/zsh', '/usr/local/bin/zsh', None])
    def test_prerequisite_compadmin_shell_ok(self, powerscale_module_mock,
                                             shell):
        """A valid, or unreported, compadmin shell passes."""
        self.cluster(powerscale_module_mock,
                     {Mock.COMPADMIN_PATH: Mock.user(True, shell)})
        self.set_module_params(self.get_module_args,
                               {'check_prerequisites': True})
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args.kwargs
        assert result['prerequisites']['met'] is True

    def test_prerequisite_compadmin_shell_nologin(self,
                                                  powerscale_module_mock):
        """Live OneFS: compadmin with /usr/sbin/nologin is named with a fix."""
        self.cluster(powerscale_module_mock, {
            Mock.COMPADMIN_PATH: Mock.user(True, '/usr/sbin/nologin')})
        self.set_module_params(self.get_module_args,
                               {'check_prerequisites': True})
        self.capture_fail_json_call(
            "compadmin shell is '/usr/sbin/nologin', expected one of "
            "/bin/zsh, /usr/local/bin/zsh; run: isi auth users modify "
            "compadmin --shell /usr/local/bin/zsh",
            invoke_perform_module=True)
        assert self.posts(powerscale_module_mock) == []

    def test_prerequisite_role_through_group(self, powerscale_module_mock):
        """Live OneFS: a user holding both roles through a group counts."""
        self.cluster(powerscale_module_mock, {
            Mock.SYSTEMADMIN_PATH: Mock.role_group_members('GID:2000', 'g'),
            Mock.SECURITYADMIN_PATH: Mock.members('admin', 'ansadmin'),
            Mock.GROUP_PATH: Mock.members('ansadmin')})
        self.set_module_params(self.get_module_args,
                               {'check_prerequisites': True})
        module_mock = powerscale_module_mock
        module_mock.perform_module_operation()
        result = module_mock.module.exit_json.call_args.kwargs
        assert result['prerequisites'] == {'met': True, 'missing': []}

    def test_prerequisite_group_without_overlap(self, powerscale_module_mock):
        """A group whose users lack the other role does not satisfy it."""
        self.cluster(powerscale_module_mock, {
            Mock.SYSTEMADMIN_PATH: Mock.role_group_members('GID:2000', 'g'),
            Mock.SECURITYADMIN_PATH: Mock.members('auditor'),
            Mock.GROUP_PATH: Mock.members('ansadmin')})
        self.set_module_params(self.get_module_args,
                               {'check_prerequisites': True})
        self.capture_fail_json_call(
            'No user has both the SystemAdmin and SecurityAdmin roles',
            invoke_perform_module=True)

    def test_prerequisite_compadmin_missing(self, powerscale_module_mock):
        """AC-010: a missing compadmin user is named."""
        self.cluster(powerscale_module_mock, {
            Mock.COMPADMIN_PATH: MockApiException(404, 'not found')})
        self.set_module_params(self.get_module_args,
                               {'check_prerequisites': True})
        self.capture_fail_json_call('compadmin user is not enabled',
                                    invoke_perform_module=True)

    def test_prerequisite_read_error_fails(self, powerscale_module_mock):
        """AC-010: an error reading a prerequisite fails; no change."""
        self.cluster(powerscale_module_mock, {
            Mock.SMARTLOCK_LICENSE_PATH: MockApiException(
                403, Mock.PRIVILEGE_ERROR)})
        self.set_module_params(self.get_module_args,
                               {'check_prerequisites': True})
        self.capture_fail_json_call('Privilege check failed',
                                    invoke_perform_module=True)
        assert self.posts(powerscale_module_mock) == []

    def test_prerequisites_checked_in_check_mode(self,
                                                 powerscale_module_mock):
        """AC-010: check mode still validates prerequisites."""
        self.cluster(powerscale_module_mock, {
            Mock.HARDENING_LICENSE_PATH:
                Mock.license_status('HARDENING', 'Unlicensed')})
        powerscale_module_mock.module.check_mode = True
        self.set_module_params(self.get_module_args,
                               {'check_prerequisites': True})
        self.capture_fail_json_call('Hardening license is not active',
                                    invoke_perform_module=True)

    def test_prerequisites_not_checked_by_default(self,
                                                  powerscale_module_mock):
        """AC-010: without check_prerequisites no prerequisite is read."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock)
        paths = {c.args[0] for c in
                 powerscale_module_mock.api_client.call_api.call_args_list}
        assert Mock.HARDENING_LICENSE_PATH not in paths
        assert 'prerequisites' not in result

    def test_prerequisites_ignored_on_remove(self, powerscale_module_mock):
        """AC-010: prerequisites apply to apply only, not remove."""
        self.cluster(powerscale_module_mock, {
            Mock.HARDENING_LICENSE_PATH:
                Mock.license_status('HARDENING', 'Unlicensed')},
            root_lockdown=True)
        result = self.run(powerscale_module_mock, {
            'action': 'remove', 'check_prerequisites': True})
        assert result['changed'] is True

    # MPA handling (AC-008)

    def test_mpa_pending_fails_with_request_id(self, powerscale_module_mock):
        """AC-008: MPA enabled and no approved request fails with the ID."""
        self.cluster(powerscale_module_mock, {
            ('POST', Mock.APPLY_PATH): mpa_pending()})
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call('MPA request req-2001 is pending',
                                    invoke_perform_module=True)
        kwargs = powerscale_module_mock.module.fail_json.call_args.kwargs
        assert kwargs['mpa_request_id'] == 'req-2001'
        assert kwargs['mpa_request_status'] == 'pending'
        assert len(self.posts(powerscale_module_mock)) == 1

    def test_mpa_live_reply_fails_with_request_id(self, powerscale_module_mock):
        """The reply captured live on OneFS 9.16 gives the real request ID."""
        self.cluster(powerscale_module_mock, {
            ('POST', Mock.APPLY_PATH): MockApiException(
                403, MpaMock.LIVE_PENDING_BODY)})
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call(
            'MPA request %s is pending' % MpaMock.LIVE_PENDING_REQUEST_ID,
            invoke_perform_module=True)
        kwargs = powerscale_module_mock.module.fail_json.call_args.kwargs
        assert kwargs['mpa_request_id'] == MpaMock.LIVE_PENDING_REQUEST_ID

    def test_mpa_approved_request_applies(self, powerscale_module_mock):
        """AC-008: with an approved request the operation is applied."""
        self.cluster(powerscale_module_mock)
        assert self.run(powerscale_module_mock)['changed'] is True

    def test_mpa_wait_then_retry_once(self, powerscale_module_mock):
        """AC-008: wait polls the request and retries once after approval."""
        self.cluster(powerscale_module_mock, {
            ('POST', Mock.APPLY_PATH): [mpa_pending(), Mock.APPLY_RESPONSE],
            REQUEST_PATH: request('approved')})
        result = self.run(powerscale_module_mock,
                          {'mpa_wait_for_approval': True})
        assert result['changed'] is True
        assert result['message'] == 'Hardening profile applied'
        assert len(self.posts(powerscale_module_mock)) == 2

    def test_mpa_wait_on_remove(self, powerscale_module_mock):
        """AC-008: remove is MPA-aware in the same way as apply."""
        self.cluster(powerscale_module_mock, {
            ('POST', Mock.DISABLE_PATH): [mpa_pending(),
                                          Mock.DISABLE_RESPONSE],
            REQUEST_PATH: request('approved')}, root_lockdown=True)
        result = self.run(powerscale_module_mock, {
            'action': 'remove', 'mpa_wait_for_approval': True})
        assert result['changed'] is True
        assert len(self.posts(powerscale_module_mock)) == 2

    def test_mpa_wait_passes_timeout(self, powerscale_module_mock, mocker):
        """AC-008: mpa_wait_timeout is passed to the shared handler."""
        self.cluster(powerscale_module_mock)
        execute = mocker.patch(HANDLER + 'execute_with_mpa',
                               return_value=Mock.APPLY_RESPONSE)
        self.run(powerscale_module_mock,
                 {'mpa_wait_for_approval': True, 'mpa_wait_timeout': 42})
        assert execute.call_args.kwargs['wait'] is True
        assert execute.call_args.kwargs['timeout'] == 42

    @pytest.mark.parametrize('status', ['rejected', 'cancelled', 'expired'])
    def test_mpa_wait_terminal_no_retry(self, powerscale_module_mock,
                                        status):
        """AC-008: rejection, cancellation and expiry fail with no retry."""
        self.cluster(powerscale_module_mock, {
            ('POST', Mock.APPLY_PATH): mpa_pending(),
            REQUEST_PATH: request(status)})
        self.set_module_params(self.get_module_args,
                               {'mpa_wait_for_approval': True})
        self.capture_fail_json_call('MPA request req-2001 is %s' % status,
                                    invoke_perform_module=True)
        assert len(self.posts(powerscale_module_mock)) == 1

    def test_mpa_wait_timeout(self, powerscale_module_mock):
        """AC-008: timeout fails with the request ID and pending status."""
        self.cluster(powerscale_module_mock, {
            ('POST', Mock.APPLY_PATH): mpa_pending(),
            REQUEST_PATH: request('pending')})
        self.set_module_params(self.get_module_args, {
            'mpa_wait_for_approval': True, 'mpa_wait_timeout': 1})
        self.capture_fail_json_call('timed out after 1 seconds',
                                    invoke_perform_module=True)
        kwargs = powerscale_module_mock.module.fail_json.call_args.kwargs
        assert kwargs['mpa_request_id'] == 'req-2001'
        assert kwargs['mpa_request_status'] == 'pending'
        assert len(self.posts(powerscale_module_mock)) == 1

    def test_mpa_not_waited_in_check_mode(self, powerscale_module_mock,
                                          mocker):
        """AC-013: check mode never calls the gated operation."""
        self.cluster(powerscale_module_mock)
        powerscale_module_mock.module.check_mode = True
        execute = mocker.patch(HANDLER + 'execute_with_mpa')
        self.run(powerscale_module_mock, {'mpa_wait_for_approval': True})
        execute.assert_not_called()

    def test_argument_spec(self):
        spec = get_hardening_parameters()
        assert spec['profile'] == {'type': 'str', 'required': True}
        assert spec['action'] == {'type': 'str', 'required': True,
                                  'choices': ['apply', 'remove']}
        assert spec['check_prerequisites'] == {'type': 'bool',
                                               'default': False}
        assert spec['force'] == {'type': 'bool', 'default': False}
        assert spec['mpa_wait_for_approval'] == {'type': 'bool',
                                                 'default': False}
        assert spec['mpa_wait_timeout'] == {'type': 'int', 'default': 600}
