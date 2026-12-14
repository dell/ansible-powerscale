# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the MPA Request module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy
import pytest
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.mpa_request \
    import MpaRequest, get_mpa_request_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_mpa_api as MockMpaApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase

REQUESTS = '/platform/23/mpa/requests'
METADATA = '/platform/23/mpa/settings/privilege-action/metadata'
HANDLER = ('ansible_collections.dellemc.powerscale.plugins.module_utils.'
           'storage.dell.mpa_handler.')
CREATE = {'action': 'apply_hardening', 'service': 'hardening',
          'resource_type': 'profile', 'resource_ids': ['root-lockdown']}


def pending(**overrides):
    return dict(copy.deepcopy(MockMpaApi.REQUEST_PENDING), **overrides)


def detail(**overrides):
    return {'requests': [pending(**overrides)]}


class FakeCluster(object):
    """Route call_api by method and path to canned responses."""

    def __init__(self, existing=None, metadata=None, after=None):
        self.existing = existing if existing is not None else []
        self.metadata = metadata or MockMpaApi.HARDENING_METADATA
        self.after = after or pending(id='req-2001')
        self.calls = []

    def __call__(self, path, method, *args, **kwargs):
        self.calls.append((method, path, args[1], kwargs.get('body')))
        if method == 'GET' and path == METADATA:
            return copy.deepcopy(self.metadata)
        if method == 'GET' and path == REQUESTS:
            return {'requests': copy.deepcopy(self.existing), 'resume': None}
        if method == 'POST':
            return {'id': self.after['id']}
        if method == 'GET':
            return {'requests': [copy.deepcopy(self.after)]}
        return None

    def methods(self):
        return [c[0] for c in self.calls]

    def writes(self):
        return [c for c in self.calls if c[0] in ('POST', 'PUT', 'DELETE')]


class TestMpaRequest(PowerScaleUnitBase):
    get_module_args = MockMpaApi.REQUEST_ARGS

    @pytest.fixture
    def module_object(self):
        return MpaRequest

    @pytest.fixture(autouse=True)
    def onefs_version(self, powerscale_module_mock):
        self.set_release(powerscale_module_mock, MockMpaApi.RELEASE_9_15)

    @staticmethod
    def set_release(module_mock, release):
        module_mock.isi_sdk.ClusterApi.return_value.get_cluster_config \
            .return_value = MockSDKResponse(release)

    def cluster(self, module_mock, **kwargs):
        fake = FakeCluster(**kwargs)
        module_mock.api_client.call_api.side_effect = fake
        return fake

    def result(self, module_mock):
        return module_mock.module.exit_json.call_args.kwargs

    def fail_kwargs(self, module_mock):
        return module_mock.module.fail_json.call_args.kwargs

    # ---- create ----------------------------------------------------------

    def test_create_request(self, powerscale_module_mock):
        """AC-004: a new request is created and returned."""
        self.set_module_params(self.get_module_args, dict(CREATE))
        fake = self.cluster(powerscale_module_mock)
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['changed'] is True
        assert result['request']['id'] == 'req-2001'
        posts = [c for c in fake.calls if c[0] == 'POST']
        assert len(posts) == 1
        assert posts[0][1] == REQUESTS
        assert posts[0][3] == CREATE
        lookup = [c for c in fake.calls if c[0] == 'GET'
                  and c[1] == REQUESTS][0]
        assert sorted(lookup[2]) == sorted([
            ('status', 'pending'), ('action', 'apply_hardening'),
            ('service', 'hardening'), ('created_by', 'root')])

    def test_create_sends_optional_fields_and_zone(self,
                                                   powerscale_module_mock):
        """AC-004: optional fields go in the body, zone in the query."""
        params = dict(CREATE, request_for='alice', zone='z1',
                      action_payload=[{'key': 'profile',
                                       'value': 'root-lockdown'}])
        self.set_module_params(self.get_module_args, params)
        fake = self.cluster(powerscale_module_mock)
        powerscale_module_mock.perform_module_operation()
        post = [c for c in fake.calls if c[0] == 'POST'][0]
        assert post[2] == [('zone', 'z1')]
        assert post[3]['request_for'] == 'alice'
        assert post[3]['action_payload'] == [
            {'key': 'profile', 'value': 'root-lockdown'}]
        assert 'zone' not in post[3]

    def test_create_is_idempotent_for_own_pending_request(
            self, powerscale_module_mock):
        """AC-004: a matching pending request by the same user is reused."""
        self.set_module_params(self.get_module_args, dict(
            CREATE, resource_ids=['root-lockdown']))
        fake = self.cluster(powerscale_module_mock,
                            existing=[pending()])
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['changed'] is False
        assert result['request']['id'] == 'req-1001'
        assert fake.writes() == []

    def test_other_users_pending_request_not_reused(
            self, powerscale_module_mock):
        """AC-004: a pending request from another user is never reused."""
        self.set_module_params(self.get_module_args, dict(CREATE))
        fake = self.cluster(powerscale_module_mock,
                            existing=[pending(created_by='alice')])
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['changed'] is True
        assert [c[0] for c in fake.writes()] == ['POST']

    @pytest.mark.parametrize('existing', [
        {'resource_ids': ['other']},
        {'resource_type': 'other'},
        {'request_for': 'bob'},
        {'action_payload': [{'key': 'profile', 'value': 'stig'}]},
    ])
    def test_non_matching_pending_request_not_reused(
            self, powerscale_module_mock, existing):
        """AC-004: a pending request with different targets is not reused."""
        params = dict(CREATE, request_for='root',
                      action_payload=[{'key': 'profile',
                                       'value': 'root-lockdown'}])
        self.set_module_params(self.get_module_args, params)
        fake = self.cluster(powerscale_module_mock,
                            existing=[pending(**existing)])
        powerscale_module_mock.perform_module_operation()
        assert [c[0] for c in fake.writes()] == ['POST']

    def test_create_check_mode_makes_no_write(self, powerscale_module_mock):
        """AC-013: check mode reports changed and makes no POST."""
        self.set_module_params(self.get_module_args, dict(CREATE))
        powerscale_module_mock.module.check_mode = True
        fake = self.cluster(powerscale_module_mock)
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['changed'] is True
        assert fake.writes() == []

    def test_automatic_only_action_fails(self, powerscale_module_mock):
        """AC-004: actions without manual creation fail before POST."""
        self.set_module_params(self.get_module_args, {
            'action': 'delete_snapshot', 'service': 'snapshot'})
        fake = self.cluster(powerscale_module_mock,
                            metadata=MockMpaApi.SNAPSHOT_METADATA)
        self.capture_fail_json_call(
            'This action only allows automatic request creation',
            invoke_perform_module=True)
        assert fake.writes() == []

    @pytest.mark.parametrize('params', [
        {'action': 'apply_hardening'}, {'service': 'hardening'}, {}])
    def test_create_requires_action_and_service(self, powerscale_module_mock,
                                                params):
        """AC-004: creating needs both action and service."""
        self.set_module_params(self.get_module_args, params)
        fake = self.cluster(powerscale_module_mock)
        self.capture_fail_json_call(
            'action and service are required to create an MPA request',
            invoke_perform_module=True)
        assert fake.calls == []

    def test_create_api_error_fails(self, powerscale_module_mock):
        """AC-004: a POST error fails the module."""
        self.set_module_params(self.get_module_args, dict(CREATE))
        fake = self.cluster(powerscale_module_mock)

        def failing(path, method, *args, **kwargs):
            if method == 'POST':
                raise MockApiException(400, 'bad request body')
            return fake(path, method, *args, **kwargs)
        powerscale_module_mock.api_client.call_api.side_effect = failing
        self.capture_fail_json_call('bad request body',
                                    invoke_perform_module=True)

    def test_duplicate_check_follows_resume(self, powerscale_module_mock):
        """AC-004: the duplicate check reads every page of pending requests."""
        self.set_module_params(self.get_module_args, dict(CREATE))
        responses = iter([
            {'requests': [pending(resource_ids=['other'])],
             'resume': 'tok-1'},
            {'requests': [pending()], 'resume': None}])
        powerscale_module_mock.api_client.call_api.side_effect = \
            lambda *a, **k: next(responses)
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['changed'] is False
        assert result['request']['id'] == 'req-1001'
        second = powerscale_module_mock.api_client.call_api \
            .call_args_list[1].args
        assert second[3] == [('resume', 'tok-1')]

    def test_metadata_for_other_actions_is_ignored(self,
                                                   powerscale_module_mock):
        """AC-004: only the requested service/action metadata is checked."""
        self.set_module_params(self.get_module_args, dict(CREATE))
        fake = self.cluster(
            powerscale_module_mock,
            metadata=MockMpaApi.PRIVILEGE_ACTION_METADATA)
        powerscale_module_mock.perform_module_operation()
        assert [c[0] for c in fake.writes()] == ['POST']

    def test_unknown_action_is_left_to_the_cluster(self,
                                                   powerscale_module_mock):
        """AC-004: an action missing from metadata is sent to OneFS."""
        self.set_module_params(self.get_module_args, dict(
            CREATE, action='future_action'))
        fake = self.cluster(powerscale_module_mock)
        powerscale_module_mock.perform_module_operation()
        assert [c[0] for c in fake.writes()] == ['POST']

    # ---- update ----------------------------------------------------------

    def test_update_pending_request(self, powerscale_module_mock):
        """AC-004: a pending request's resources and payload are updated."""
        self.set_module_params(self.get_module_args, {
            'request_id': 'req-1001', 'resource_ids': ['a', 'b'],
            'action_payload': [{'key': 'profile', 'value': 'stig'}]})
        fake = self.cluster(powerscale_module_mock, after=pending())
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['changed'] is True
        puts = [c for c in fake.calls if c[0] == 'PUT']
        assert len(puts) == 1
        assert puts[0][1] == REQUESTS + '/req-1001'
        assert puts[0][3] == {
            'resource_ids': ['a', 'b'],
            'action_payload': [{'key': 'profile', 'value': 'stig'}]}

    def test_update_is_idempotent(self, powerscale_module_mock):
        """AC-004: an unchanged update makes no PUT."""
        self.set_module_params(self.get_module_args, {
            'request_id': 'req-1001', 'resource_ids': ['root-lockdown'],
            'action_payload': [{'key': 'profile',
                                'value': 'root-lockdown'}]})
        fake = self.cluster(powerscale_module_mock, after=pending())
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['changed'] is False
        assert result['request']['id'] == 'req-1001'
        assert fake.writes() == []

    def test_update_unknown_payload_key_fails(self, powerscale_module_mock):
        """AC-004: only values of existing payload keys can change."""
        self.set_module_params(self.get_module_args, {
            'request_id': 'req-1001',
            'action_payload': [{'key': 'new', 'value': 'x'}]})
        fake = self.cluster(powerscale_module_mock, after=pending())
        self.capture_fail_json_call(
            "action_payload key 'new' does not exist on MPA request "
            "'req-1001'", invoke_perform_module=True)
        assert fake.writes() == []

    @pytest.mark.parametrize('status', ['approved', 'completed', 'rejected',
                                        'cancelled'])
    def test_update_non_pending_fails(self, powerscale_module_mock, status):
        """AC-004: only pending requests can be updated."""
        self.set_module_params(self.get_module_args, {
            'request_id': 'req-1001', 'resource_ids': ['a']})
        fake = self.cluster(powerscale_module_mock,
                            after=pending(status=status))
        self.capture_fail_json_call('Only pending requests can be updated',
                                    invoke_perform_module=True)
        assert self.fail_kwargs(powerscale_module_mock)['mpa_request_id'] \
            == 'req-1001'
        assert fake.writes() == []

    def test_update_check_mode_makes_no_write(self, powerscale_module_mock):
        """AC-013: check mode reports changed and makes no PUT."""
        self.set_module_params(self.get_module_args, {
            'request_id': 'req-1001', 'resource_ids': ['a']})
        powerscale_module_mock.module.check_mode = True
        fake = self.cluster(powerscale_module_mock, after=pending())
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['changed'] is True
        assert fake.writes() == []

    def test_request_not_found_fails(self, powerscale_module_mock):
        """AC-004: an unknown request ID fails with a not-found message."""
        self.set_module_params(self.get_module_args,
                               {'request_id': 'req-9999'})
        powerscale_module_mock.api_client.call_api.side_effect = \
            MockApiException(404, MockMpaApi.REQUEST_NOT_FOUND_ERROR)
        self.capture_fail_json_call("MPA request 'req-9999' not found",
                                    invoke_perform_module=True)

    def test_request_lookup_error_fails(self, powerscale_module_mock):
        """AC-004: other lookup errors fail the module."""
        self.set_module_params(self.get_module_args,
                               {'request_id': 'req-1001'})
        powerscale_module_mock.api_client.call_api.side_effect = \
            MockApiException(500, 'lookup down')
        self.capture_fail_json_call('lookup down',
                                    invoke_perform_module=True)

    def test_request_empty_response_not_found(self, powerscale_module_mock):
        """AC-004: an empty single-request response is not-found."""
        self.set_module_params(self.get_module_args,
                               {'request_id': 'req-9999'})
        powerscale_module_mock.api_client.call_api.return_value = {
            'requests': []}
        self.capture_fail_json_call("MPA request 'req-9999' not found",
                                    invoke_perform_module=True)

    # ---- cancel ----------------------------------------------------------

    @pytest.mark.parametrize('status', ['pending', 'approved'])
    def test_cancel_sends_put_status_cancelled(self, powerscale_module_mock,
                                               status):
        """AC-004: cancel is a PUT with status cancelled, never DELETE."""
        self.set_module_params(self.get_module_args, {
            'request_id': 'req-1001', 'state': 'absent', 'zone': 'z1'})
        fake = self.cluster(powerscale_module_mock,
                            after=pending(status=status))
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['changed'] is True
        assert fake.writes() == [
            ('PUT', REQUESTS + '/req-1001', [('zone', 'z1')],
             {'status': 'cancelled'})]

    def test_cancel_already_cancelled_is_idempotent(self,
                                                    powerscale_module_mock):
        """AC-004: cancelling a cancelled request changes nothing."""
        self.set_module_params(self.get_module_args, {
            'request_id': 'req-1001', 'state': 'absent'})
        fake = self.cluster(powerscale_module_mock,
                            after=pending(status='cancelled'))
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['changed'] is False
        assert fake.writes() == []

    @pytest.mark.parametrize('status', ['completed', 'rejected'])
    def test_cancel_finished_request_fails(self, powerscale_module_mock,
                                           status):
        """AC-004: completed or rejected requests cannot be cancelled."""
        self.set_module_params(self.get_module_args, {
            'request_id': 'req-1001', 'state': 'absent'})
        fake = self.cluster(powerscale_module_mock,
                            after=pending(status=status))
        self.capture_fail_json_call(
            "MPA request 'req-1001' is %s and cannot be cancelled" % status,
            invoke_perform_module=True)
        assert fake.writes() == []

    def test_cancel_check_mode_makes_no_write(self, powerscale_module_mock):
        """AC-013: check mode reports changed and makes no PUT."""
        self.set_module_params(self.get_module_args, {
            'request_id': 'req-1001', 'state': 'absent'})
        powerscale_module_mock.module.check_mode = True
        fake = self.cluster(powerscale_module_mock, after=pending())
        powerscale_module_mock.perform_module_operation()
        assert self.result(powerscale_module_mock)['changed'] is True
        assert fake.writes() == []

    # ---- wait ------------------------------------------------------------

    def test_wait_returns_approved(self, powerscale_module_mock, mocker):
        """AC-004: waiting returns the approved request."""
        self.set_module_params(self.get_module_args, dict(
            CREATE, mpa_wait_for_approval=True, mpa_wait_timeout=120))
        self.cluster(powerscale_module_mock)
        wait = mocker.patch(HANDLER + 'wait_for_request',
                            return_value=pending(id='req-2001',
                                                 status='approved'))
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['request']['status'] == 'approved'
        assert wait.call_args.args[2] == 'req-2001'
        assert wait.call_args.kwargs['timeout'] == 120

    def test_wait_uses_zone_for_polling(self, powerscale_module_mock, mocker):
        """AC-004: polling reads the request in the requested zone."""
        self.set_module_params(self.get_module_args, dict(
            CREATE, zone='z1', mpa_wait_for_approval=True))
        fake = self.cluster(powerscale_module_mock)
        wait = mocker.patch(HANDLER + 'wait_for_request',
                            return_value=pending(status='approved'))
        powerscale_module_mock.perform_module_operation()
        wait.call_args.kwargs['get_request']('req-2001')
        assert fake.calls[-1][:3] == ('GET', REQUESTS + '/req-2001',
                                      [('zone', 'z1')])

    @pytest.mark.parametrize('status', ['rejected', 'cancelled',
                                        'completed'])
    def test_wait_terminal_status_fails(self, powerscale_module_mock, mocker,
                                        status):
        """AC-004: rejection or cancellation fails with ID and status."""
        self.set_module_params(self.get_module_args, dict(
            CREATE, mpa_wait_for_approval=True))
        self.cluster(powerscale_module_mock)
        mocker.patch(HANDLER + 'wait_for_request',
                     return_value=pending(id='req-2001', status=status))
        self.capture_fail_json_call('MPA request req-2001 is %s' % status,
                                    invoke_perform_module=True)
        kwargs = self.fail_kwargs(powerscale_module_mock)
        assert kwargs['mpa_request_id'] == 'req-2001'
        assert kwargs['mpa_request_status'] == status

    def test_wait_timeout_fails_with_request_id(self, powerscale_module_mock,
                                                mocker):
        """AC-004: timeout fails with the request ID and pending status."""
        self.set_module_params(self.get_module_args, dict(
            CREATE, mpa_wait_for_approval=True, mpa_wait_timeout=1))
        self.cluster(powerscale_module_mock,
                     after=pending(id='req-2001'))
        mocker.patch(HANDLER + 'time.sleep')
        self.capture_fail_json_call('timed out after 1 seconds',
                                    invoke_perform_module=True)
        kwargs = self.fail_kwargs(powerscale_module_mock)
        assert kwargs['mpa_request_id'] == 'req-2001'
        assert kwargs['mpa_request_status'] == 'pending'

    def test_wait_skipped_in_check_mode(self, powerscale_module_mock,
                                        mocker):
        """AC-013: check mode never waits."""
        self.set_module_params(self.get_module_args, dict(
            CREATE, mpa_wait_for_approval=True))
        powerscale_module_mock.module.check_mode = True
        self.cluster(powerscale_module_mock)
        wait = mocker.patch(HANDLER + 'wait_for_request')
        powerscale_module_mock.perform_module_operation()
        wait.assert_not_called()

    def test_wait_on_existing_request(self, powerscale_module_mock, mocker):
        """AC-004: waiting works for an existing request by ID."""
        self.set_module_params(self.get_module_args, {
            'request_id': 'req-1001', 'mpa_wait_for_approval': True})
        fake = self.cluster(powerscale_module_mock, after=pending())
        mocker.patch(HANDLER + 'wait_for_request',
                     return_value=pending(status='approved'))
        powerscale_module_mock.perform_module_operation()
        result = self.result(powerscale_module_mock)
        assert result['changed'] is False
        assert result['request']['status'] == 'approved'
        assert fake.writes() == []

    # ---- version and AC-012 ------------------------------------------------

    def test_old_onefs_fails(self, powerscale_module_mock):
        """AC-013: OneFS older than 9.14 fails with the named message."""
        self.set_module_params(self.get_module_args, dict(CREATE))
        self.set_release(powerscale_module_mock, MockMpaApi.RELEASE_9_13)
        self.capture_fail_json_call(
            'This module requires OneFS 9.14 or later',
            invoke_perform_module=True)
        powerscale_module_mock.api_client.call_api.assert_not_called()

    def test_no_parameter_accepts_a_one_time_code(self):
        """AC-012: no parameter accepts or stores an approver code."""
        spec = get_mpa_request_parameters()
        for name in spec:
            assert not any(word in name for word in
                           ('totp', 'otp', 'code', 'passcode', 'token'))
        assert spec['state']['choices'] == ['present', 'absent']

    def test_argument_spec(self):
        spec = get_mpa_request_parameters()
        assert spec['state'] == dict(type='str', default='present',
                                     choices=['present', 'absent'])
        assert spec['resource_ids'] == dict(type='list', elements='str')
        assert spec['action_payload']['type'] == 'list'
        assert spec['action_payload']['elements'] == 'dict'
        assert spec['action_payload']['options'] == dict(
            key=dict(type='str', required=True, no_log=False),
            value=dict(type='str', required=True))
        assert spec['mpa_wait_for_approval'] == dict(type='bool',
                                                     default=False)
        assert spec['mpa_wait_timeout'] == dict(type='int', default=600)
