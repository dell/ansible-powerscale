# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the shared MPA handler on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import json
import pytest
from mock.mock import MagicMock

from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import mpa_handler
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_mpa_api as Mock

UTILS_EXC = ('ansible_collections.dellemc.powerscale.plugins.module_utils.'
             'storage.dell.utils.ApiException')
REQUEST_ID = 'a1b2c3d4-0001-4e5f-8a9b-123456789abc'


def pending_error(request_id=REQUEST_ID):
    body = {'errors': [{
        'code': 'AEC_FORBIDDEN',
        'message': 'Multi-Party Authorization approval is required. '
                   'MPA request id: %s' % request_id}]}
    return MockApiException(403, json.dumps(body))


@pytest.fixture(autouse=True)
def patch_api_exception(mocker):
    mocker.patch(UTILS_EXC, new=MockApiException)


@pytest.fixture
def module():
    mod = MagicMock()
    mod.fail_json = MagicMock(side_effect=SystemExit)
    return mod


class FakeClock:
    """Deterministic clock: sleep() advances time."""

    def __init__(self):
        self.now = 0.0

    def time(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds


def set_statuses(statuses):
    """Return a lookup callable yielding successive request statuses."""
    return MagicMock(side_effect=[{'status': s} for s in statuses])


class TestDetection:
    def test_pending_response_detected_and_id_unchanged(self):
        assert mpa_handler.get_pending_request_id(pending_error()) == \
            REQUEST_ID

    def test_structured_request_id_field(self):
        body = {'errors': [{'code': 'AEC_FORBIDDEN',
                            'message': 'MPA approval required',
                            'request_id': 'REQ-42-xyz'}]}
        exc = MockApiException(403, json.dumps(body))
        assert mpa_handler.get_pending_request_id(exc) == 'REQ-42-xyz'

    # The OneFS message, as published by Dell (CLI output of
    # 'isi snapshot delete', and the matching isi_papi_d.log entry).
    @pytest.mark.parametrize('message', [
        'Delete Snapshot is a privileged action . A request '
        'paareq43d57a6172a16de8 to perform this action is pending approval. '
        'Check Multi-Party Authorization to view the status of the request.',
        'Delete Snapshot is a privileged action. A request '
        'paareq43d57a6172a16de8 to perform this action is pending approval. '
        'Check Multi-Party Authorization to view status of the request.',
    ])
    def test_onefs_pending_message_detected(self, message):
        body = {'errors': [{'code': 'AEC_FORBIDDEN', 'message': message}]}
        exc = MockApiException(403, json.dumps(body))
        assert mpa_handler.get_pending_request_id(exc) == \
            'paareq43d57a6172a16de8'

    def test_live_onefs_reply_detected(self):
        """The reply captured from a live OneFS 9.16 cluster, byte for byte."""
        exc = MockApiException(403, Mock.LIVE_PENDING_BODY)
        assert mpa_handler.get_pending_request_id(exc) == \
            Mock.LIVE_PENDING_REQUEST_ID

    @pytest.mark.parametrize('exc', [
        MockApiException(404, '{"errors": [{"code": "AEC_NOT_FOUND", '
                              '"message": "Path not found."}]}'),
        MockApiException(400, '{"errors": [{"code": "AEC_BAD_REQUEST", '
                              '"message": "Invalid privileged action '
                              'TestAction for service TestService"}]}'),
        MockApiException(400, '{"errors": [{"code": "AEC_BAD_REQUEST", '
                              '"message": "This action only allows '
                              'automatic request creation"}]}'),
        MockApiException(500, 'not json'),
        MockApiException(403, None),
        ValueError('boom')])
    def test_non_mpa_errors_not_detected(self, exc):
        assert mpa_handler.get_pending_request_id(exc) is None


class TestExecuteWithMpa:
    def test_success_without_mpa_passes_through(self, module):
        op = MagicMock(return_value={'ok': True})
        assert mpa_handler.execute_with_mpa(module, MagicMock(), op) == \
            {'ok': True}
        op.assert_called_once()

    def test_non_mpa_error_reraised(self, module):
        err = MockApiException(500, 'other failure')
        op = MagicMock(side_effect=err)
        with pytest.raises(MockApiException):
            mpa_handler.execute_with_mpa(module, MagicMock(), op)

    def test_live_reply_fails_with_request_id(self, module):
        """A live pending reply gives the request ID and status pending."""
        op = MagicMock(side_effect=MockApiException(
            403, Mock.LIVE_PENDING_BODY))
        with pytest.raises(SystemExit):
            mpa_handler.execute_with_mpa(module, MagicMock(), op)
        kwargs = module.fail_json.call_args.kwargs
        assert kwargs['mpa_request_id'] == Mock.LIVE_PENDING_REQUEST_ID
        assert kwargs['mpa_request_status'] == 'pending'

    def test_pending_without_wait_fails_with_request_id(self, module):
        op = MagicMock(side_effect=pending_error())
        with pytest.raises(SystemExit):
            mpa_handler.execute_with_mpa(module, MagicMock(), op)
        kwargs = module.fail_json.call_args.kwargs
        assert REQUEST_ID in kwargs['msg']
        assert 'pending' in kwargs['msg']
        assert kwargs['mpa_request_id'] == REQUEST_ID
        assert kwargs['mpa_request_status'] == 'pending'
        op.assert_called_once()

    def test_wait_polls_then_retries_once_after_approval(self, module):
        clock = FakeClock()
        op = MagicMock(side_effect=[pending_error(), {'done': True}])
        lookup = set_statuses(['pending', 'pending', 'approved'])
        result = mpa_handler.execute_with_mpa(
            module, MagicMock(), op, wait=True, timeout=600,
            poll_interval=10, get_request=lookup, sleep=clock.sleep,
            clock=clock.time)
        assert result == {'done': True}
        assert op.call_count == 2
        assert lookup.call_count == 3

    @pytest.mark.parametrize('status', ['rejected', 'cancelled', 'expired'])
    def test_terminal_status_fails_without_retry(self, module, status):
        clock = FakeClock()
        op = MagicMock(side_effect=pending_error())
        with pytest.raises(SystemExit):
            mpa_handler.execute_with_mpa(
                module, MagicMock(), op, wait=True, timeout=600,
                poll_interval=10, get_request=set_statuses([status]),
                sleep=clock.sleep, clock=clock.time)
        kwargs = module.fail_json.call_args.kwargs
        assert REQUEST_ID in kwargs['msg'] and status in kwargs['msg']
        assert kwargs['mpa_request_status'] == status
        op.assert_called_once()

    def test_completed_status_fails_without_retry(self, module):
        clock = FakeClock()
        op = MagicMock(side_effect=pending_error())
        with pytest.raises(SystemExit):
            mpa_handler.execute_with_mpa(
                module, MagicMock(), op, wait=True, timeout=600,
                poll_interval=10, get_request=set_statuses(['completed']),
                sleep=clock.sleep, clock=clock.time)
        assert 'already completed' in module.fail_json.call_args.kwargs['msg']
        op.assert_called_once()

    def test_timeout_fails_with_request_id_and_pending(self, module):
        clock = FakeClock()
        op = MagicMock(side_effect=pending_error())
        lookup = MagicMock(return_value={'status': 'pending'})
        with pytest.raises(SystemExit):
            mpa_handler.execute_with_mpa(
                module, MagicMock(), op, wait=True, timeout=30,
                poll_interval=10, get_request=lookup, sleep=clock.sleep,
                clock=clock.time)
        kwargs = module.fail_json.call_args.kwargs
        assert REQUEST_ID in kwargs['msg']
        assert 'timed out' in kwargs['msg']
        assert kwargs['mpa_request_status'] == 'pending'
        op.assert_called_once()

    def test_retry_failure_propagates(self, module):
        clock = FakeClock()
        op = MagicMock(side_effect=[pending_error(),
                                    MockApiException(500, 'retry failed')])
        with pytest.raises(MockApiException):
            mpa_handler.execute_with_mpa(
                module, MagicMock(), op, wait=True, timeout=60,
                poll_interval=10, get_request=set_statuses(['approved']),
                sleep=clock.sleep, clock=clock.time)
        assert op.call_count == 2

    def test_poll_lookup_failure_fails(self, module):
        clock = FakeClock()
        op = MagicMock(side_effect=pending_error())
        lookup = MagicMock(side_effect=MockApiException(500, 'lookup down'))
        with pytest.raises(SystemExit):
            mpa_handler.execute_with_mpa(
                module, MagicMock(), op, wait=True, timeout=60,
                poll_interval=10, get_request=lookup, sleep=clock.sleep,
                clock=clock.time)
        assert REQUEST_ID in module.fail_json.call_args.kwargs['msg']

    def test_default_lookup_uses_requests_endpoint(self, module, mocker):
        clock = FakeClock()
        get = mocker.patch(
            'ansible_collections.dellemc.powerscale.plugins.module_utils.'
            'storage.dell.mpa_utils.mpa_call',
            return_value={'requests': [{'id': REQUEST_ID,
                                        'status': 'approved'}]})
        op = MagicMock(side_effect=[pending_error(), 'ok'])
        assert mpa_handler.execute_with_mpa(
            module, MagicMock(), op, wait=True, timeout=60,
            poll_interval=10, sleep=clock.sleep, clock=clock.time) == 'ok'
        assert get.call_args.args[1] == 'GET'
        assert get.call_args.args[2] == \
            '/platform/23/mpa/requests/%s' % REQUEST_ID


class TestWaitForRequest:
    """wait_for_request polls a known request ID without a gated retry."""

    def test_returns_request_once_approved(self, module):
        clock = FakeClock()
        lookup = set_statuses(['pending', 'pending', 'approved'])
        request = mpa_handler.wait_for_request(
            module, MagicMock(), REQUEST_ID, timeout=60, poll_interval=10,
            get_request=lookup, sleep=clock.sleep, clock=clock.time)
        assert request['status'] == 'approved'
        assert lookup.call_count == 3
        assert clock.now == 20

    @pytest.mark.parametrize('status', ['rejected', 'cancelled', 'completed'])
    def test_returns_terminal_request(self, module, status):
        clock = FakeClock()
        request = mpa_handler.wait_for_request(
            module, MagicMock(), REQUEST_ID, timeout=60, poll_interval=10,
            get_request=set_statuses([status]), sleep=clock.sleep,
            clock=clock.time)
        assert request['status'] == status
        module.fail_json.assert_not_called()

    def test_timeout_fails_with_request_id(self, module):
        clock = FakeClock()
        with pytest.raises(SystemExit):
            mpa_handler.wait_for_request(
                module, MagicMock(), REQUEST_ID, timeout=15,
                poll_interval=10,
                get_request=MagicMock(return_value={'status': 'pending'}),
                sleep=clock.sleep, clock=clock.time)
        kwargs = module.fail_json.call_args.kwargs
        assert kwargs['mpa_request_id'] == REQUEST_ID
        assert kwargs['mpa_request_status'] == 'pending'
        assert 'timed out after 15 seconds' in kwargs['msg']

    def test_lookup_failure_fails(self, module):
        clock = FakeClock()
        with pytest.raises(SystemExit):
            mpa_handler.wait_for_request(
                module, MagicMock(), REQUEST_ID, timeout=60,
                poll_interval=10,
                get_request=MagicMock(side_effect=Exception('boom')),
                sleep=clock.sleep, clock=clock.time)
        assert 'unable to read the request status' in \
            module.fail_json.call_args.kwargs['msg']


class TestModuleIntegration:
    """Helpers for MPA-aware existing modules (Story 5)."""

    def test_mpa_parameters(self):
        assert mpa_handler.mpa_parameters() == {
            'mpa_wait_for_approval': {'type': 'bool', 'default': False},
            'mpa_wait_timeout': {'type': 'int', 'default': 600}}

    def test_run_gated_passes_wait_settings(self, module, mocker):
        module.params = {'mpa_wait_for_approval': True,
                         'mpa_wait_timeout': 42}
        execute = mocker.patch.object(mpa_handler, 'execute_with_mpa',
                                      return_value='ok')
        op = MagicMock()
        client = MagicMock()
        assert mpa_handler.run_gated(module, client, op) == 'ok'
        execute.assert_called_once_with(module, client, op, wait=True,
                                        timeout=42)

    @pytest.mark.parametrize('params', [
        {}, {'mpa_wait_for_approval': None, 'mpa_wait_timeout': None}])
    def test_run_gated_defaults(self, module, mocker, params):
        """Modules called without the new keys keep today's behaviour."""
        module.params = params
        execute = mocker.patch.object(mpa_handler, 'execute_with_mpa')
        mpa_handler.run_gated(module, MagicMock(), MagicMock())
        assert execute.call_args.kwargs == {'wait': False, 'timeout': 600}

    def test_run_gated_without_mpa_calls_operation_once(self, module):
        module.params = {}
        op = MagicMock(return_value='done')
        client = MagicMock()
        assert mpa_handler.run_gated(module, client, op) == 'done'
        op.assert_called_once_with()
        client.call_api.assert_not_called()
