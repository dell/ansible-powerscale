# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the MPA Dell Approval module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import base64
import json

import pytest
from mock.mock import MagicMock
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.mpa_dell_approval \
    import MpaDellApproval, get_mpa_dell_approval_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_hardening_api as Mock
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_mpa_api as MockMpaApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase

TRUST_PATH = '/platform/23/mpa/trust-anchors'
REQUEST_ID = 'paareq43d57a6172a16de8'
SIGNED_PATH = '/platform/23/mpa/signed-approval/' + REQUEST_ID
REQUEST_PATH = '/platform/23/mpa/requests/' + REQUEST_ID
CERT = b'-----BEGIN CERTIFICATE-----\nMIIBdummySECRETcontent\n' \
       b'-----END CERTIFICATE-----\n'
SIGNED = {'signed_payload': 'cGF5bG9hZFNFQ1JFVA==',
          'signature': {'digest': 'ZGlnZXN0U0VDUkVU',
                        'cert_chain': 'Y2hhaW5TRUNSRVQ='}}
SECRETS = ('SECRET', 'U0VDUkVU', 'MIIBdummy')
ARGS = dict(Mock.BASE_ARGS, trust_anchor_path=None, trust_anchor_name=None,
            force=False, signed_approval_path=None, request_id=None,
            mpa_wait_for_approval=False, mpa_wait_timeout=600)


def anchors(*names):
    return {'certificates': [
        {'cert_name': n, 'cert_type': 'Digital_Sign',
         'serial_number': 'SN-%d' % i} for i, n in enumerate(names)]}


def error(status, message, code='AEC_FORBIDDEN'):
    return MockApiException(status, json.dumps(
        {'errors': [{'code': code, 'message': message}]}))


class TestMpaDellApproval(PowerScaleUnitBase):
    get_module_args = ARGS

    @pytest.fixture
    def module_object(self):
        return MpaDellApproval

    @pytest.fixture(autouse=True)
    def onefs_version(self, powerscale_module_mock):
        powerscale_module_mock.api_client = MagicMock()
        self.set_release(powerscale_module_mock, Mock.RELEASE_9_15)

    @staticmethod
    def set_release(module_mock, release):
        module_mock.isi_sdk.ClusterApi.return_value.get_cluster_config \
            .return_value = MockSDKResponse(release)

    @pytest.fixture
    def cert_file(self, tmp_path):
        path = tmp_path / 'dell_root_ca.pem'
        path.write_bytes(CERT)
        return str(path)

    @pytest.fixture
    def signed_file(self, tmp_path):
        path = tmp_path / 'signed_approval.json'
        path.write_text(json.dumps(SIGNED))
        return str(path)

    @staticmethod
    def cluster(module_mock, routes=None):
        base = {('GET', TRUST_PATH): anchors(),
                ('POST', TRUST_PATH): {'serial_number': 'SN-NEW'},
                ('PUT', SIGNED_PATH): None,
                REQUEST_PATH: [MockMpaApi.mpa_request_status('pending'),
                               MockMpaApi.mpa_request_status('approved')]}
        base.update(routes or {})
        module_mock.api_client.call_api.side_effect = Mock.FakeCluster(base)

    def run(self, module_mock, params):
        self.set_module_params(self.get_module_args, params)
        module_mock.perform_module_operation()
        return module_mock.module.exit_json.call_args.kwargs

    @staticmethod
    def calls(module_mock, method):
        return [c for c in module_mock.api_client.call_api.call_args_list
                if c.args[1] == method]

    def assert_no_secrets(self, module_mock, *paths):
        """AC-012: no content or path in results, failures or logs."""
        mock = module_mock.module
        text = repr(mock.exit_json.call_args_list) + \
            repr(mock.fail_json.call_args_list)
        for secret in SECRETS + paths:
            assert secret not in text

    # Trust anchor (AC-007)

    def test_upload_trust_anchor(self, powerscale_module_mock, cert_file):
        """AC-007: the file is sent Base64 encoded with Digital_Sign."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock, {
            'trust_anchor_path': cert_file, 'trust_anchor_name': 'dell-ca'})
        assert result['changed'] is True
        assert result['trust_anchor'] == {
            'name': 'dell-ca', 'uploaded': True, 'serial_number': 'SN-NEW'}
        post = self.calls(powerscale_module_mock, 'POST')[0]
        assert post.args[0] == TRUST_PATH
        assert post.kwargs['body'] == {
            'cert_data': base64.b64encode(CERT).decode('ascii'),
            'cert_type': 'Digital_Sign', 'cert_name': 'dell-ca'}
        assert post.args[3] == []
        self.assert_no_secrets(powerscale_module_mock, cert_file)

    def test_upload_without_name(self, powerscale_module_mock, cert_file):
        """AC-007: without a name, cert_name is omitted and no GET is made."""
        self.cluster(powerscale_module_mock)
        self.run(powerscale_module_mock, {'trust_anchor_path': cert_file})
        assert 'cert_name' not in \
            self.calls(powerscale_module_mock, 'POST')[0].kwargs['body']
        assert self.calls(powerscale_module_mock, 'GET') == []

    def test_existing_name_is_idempotent(self, powerscale_module_mock,
                                         cert_file):
        """AC-013: a trust anchor with the same name is not uploaded again."""
        self.cluster(powerscale_module_mock, {
            ('GET', TRUST_PATH): anchors('other', 'dell-ca')})
        result = self.run(powerscale_module_mock, {
            'trust_anchor_path': cert_file, 'trust_anchor_name': 'dell-ca'})
        assert result['changed'] is False
        assert result['trust_anchor'] == {
            'name': 'dell-ca', 'uploaded': False, 'serial_number': 'SN-1'}
        assert self.calls(powerscale_module_mock, 'POST') == []

    def test_force_uploads_again(self, powerscale_module_mock, cert_file):
        """AC-007: force uploads even when the name exists."""
        self.cluster(powerscale_module_mock, {
            ('GET', TRUST_PATH): anchors('dell-ca')})
        result = self.run(powerscale_module_mock, {
            'trust_anchor_path': cert_file, 'trust_anchor_name': 'dell-ca',
            'force': True})
        assert result['changed'] is True
        assert self.calls(powerscale_module_mock, 'POST')[0].args[3] == \
            [('force', True)]

    def test_trust_anchor_missing_privilege(self, powerscale_module_mock,
                                            cert_file):
        """AC-007: a missing privilege fails naming it."""
        self.cluster(powerscale_module_mock, {('POST', TRUST_PATH): error(
            403, 'Privilege check failed.')})
        self.set_module_params(self.get_module_args,
                               {'trust_anchor_path': cert_file})
        self.capture_fail_json_call('requires ISI_PRIV_MPA_SETTINGS_GLOBAL',
                                    invoke_perform_module=True)
        self.assert_no_secrets(powerscale_module_mock, cert_file)

    def test_trust_anchor_held_by_mpa(self, powerscale_module_mock,
                                      cert_file):
        """AC-007, Story 6: a held upload fails with the MPA request ID."""
        self.cluster(powerscale_module_mock, {('POST', TRUST_PATH): MockApiException(
            403, MockMpaApi.mpa_pending_body('Upload Trust Anchor'))})
        self.set_module_params(self.get_module_args,
                               {'trust_anchor_path': cert_file})
        self.capture_fail_json_call(MockMpaApi.MPA_PENDING_MSG,
                                    invoke_perform_module=True)
        kwargs = powerscale_module_mock.module.fail_json.call_args.kwargs
        assert kwargs['mpa_request_id'] == MockMpaApi.MPA_REQUEST_ID

    def test_trust_anchor_waits_for_mpa(self, powerscale_module_mock,
                                        cert_file):
        """AC-007, Story 6: with waiting, the upload completes after approval."""
        self.cluster(powerscale_module_mock, {
            ('POST', TRUST_PATH): [MockApiException(
                403, MockMpaApi.mpa_pending_body('Upload Trust Anchor')),
                {'serial_number': 'SN-NEW'}],
            '/platform/23/mpa/requests/' + MockMpaApi.MPA_REQUEST_ID:
                MockMpaApi.mpa_request_status('approved')})
        result = self.run(powerscale_module_mock, {
            'trust_anchor_path': cert_file, 'mpa_wait_for_approval': True})
        assert result['trust_anchor']['serial_number'] == 'SN-NEW'
        assert len(self.calls(powerscale_module_mock, 'POST')) == 2

    def test_unreadable_trust_anchor(self, powerscale_module_mock, tmp_path):
        """AC-012: an unreadable file fails without naming the path."""
        missing = str(tmp_path / 'no_such_SECRET_file.pem')
        self.set_module_params(self.get_module_args,
                               {'trust_anchor_path': missing})
        self.capture_fail_json_call('Unable to read the trust anchor file',
                                    invoke_perform_module=True)
        self.assert_no_secrets(powerscale_module_mock, missing)

    def test_trust_anchor_too_large(self, powerscale_module_mock, tmp_path):
        """AC-007: the API limit is 8192 Base64 characters."""
        path = tmp_path / 'big.pem'
        path.write_bytes(b'x' * 6200)
        self.set_module_params(self.get_module_args,
                               {'trust_anchor_path': str(path)})
        self.capture_fail_json_call('larger than the 8192',
                                    invoke_perform_module=True)

    # Signed approval (AC-007)

    def test_upload_signed_approval(self, powerscale_module_mock,
                                    signed_file):
        """AC-007: the file fields are sent and the request is approved."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock, {
            'signed_approval_path': signed_file, 'request_id': REQUEST_ID})
        assert result['changed'] is True
        assert result['signed_approval'] == {
            'request_id': REQUEST_ID, 'uploaded': True, 'status': 'approved'}
        put = self.calls(powerscale_module_mock, 'PUT')[0]
        assert put.args[0] == SIGNED_PATH
        assert put.kwargs['body'] == SIGNED
        self.assert_no_secrets(powerscale_module_mock, signed_file)

    @pytest.mark.parametrize('status', ['approved', 'completed'])
    def test_already_approved_is_idempotent(self, powerscale_module_mock,
                                            signed_file, status):
        """AC-013: an approved request is not uploaded again."""
        self.cluster(powerscale_module_mock, {
            REQUEST_PATH: MockMpaApi.mpa_request_status(status)})
        result = self.run(powerscale_module_mock, {
            'signed_approval_path': signed_file, 'request_id': REQUEST_ID})
        assert result['changed'] is False
        assert result['signed_approval']['status'] == status
        assert self.calls(powerscale_module_mock, 'PUT') == []

    @pytest.mark.parametrize('status', ['rejected', 'cancelled'])
    def test_closed_request_fails(self, powerscale_module_mock, signed_file,
                                  status):
        """AC-007: only a pending request can receive a signed approval."""
        self.cluster(powerscale_module_mock, {
            REQUEST_PATH: MockMpaApi.mpa_request_status(status)})
        self.set_module_params(self.get_module_args, {
            'signed_approval_path': signed_file, 'request_id': REQUEST_ID})
        self.capture_fail_json_call(
            'MPA request %s is %s' % (REQUEST_ID, status),
            invoke_perform_module=True)
        assert self.calls(powerscale_module_mock, 'PUT') == []

    def test_invalid_signature(self, powerscale_module_mock, signed_file):
        """AC-007: an invalid signature fails; the request stays pending."""
        self.cluster(powerscale_module_mock, {
            ('PUT', SIGNED_PATH): error(
                400, 'Signature verification failed for request',
                'AEC_BAD_REQUEST'),
            REQUEST_PATH: MockMpaApi.mpa_request_status('pending')})
        self.set_module_params(self.get_module_args, {
            'signed_approval_path': signed_file, 'request_id': REQUEST_ID})
        self.capture_fail_json_call('Signature verification failed',
                                    invoke_perform_module=True)
        kwargs = powerscale_module_mock.module.fail_json.call_args.kwargs
        assert kwargs['mpa_request_id'] == REQUEST_ID
        assert kwargs['mpa_request_status'] == 'pending'
        self.assert_no_secrets(powerscale_module_mock, signed_file)

    def test_signed_approval_missing_privilege(self, powerscale_module_mock,
                                               signed_file):
        """AC-007: a missing privilege fails naming it."""
        self.cluster(powerscale_module_mock, {('PUT', SIGNED_PATH): error(
            403, 'Privilege check failed.')})
        self.set_module_params(self.get_module_args, {
            'signed_approval_path': signed_file, 'request_id': REQUEST_ID})
        self.capture_fail_json_call('requires ISI_PRIV_SIGNED_APPROVAL_UPLOAD',
                                    invoke_perform_module=True)

    @pytest.mark.parametrize('content', [
        'not json SECRET', json.dumps({'signed_payload': 'U0VDUkVU'}),
        json.dumps({'signed_payload': 'x', 'signature': {'digest': 'y'}}),
        json.dumps(['U0VDUkVU']),
    ])
    def test_malformed_signed_approval(self, powerscale_module_mock,
                                       tmp_path, content):
        """AC-012: a malformed file fails without echoing its content."""
        path = tmp_path / 'bad.json'
        path.write_text(content)
        self.cluster(powerscale_module_mock)
        self.set_module_params(self.get_module_args, {
            'signed_approval_path': str(path), 'request_id': REQUEST_ID})
        self.capture_fail_json_call(
            'The signed approval file must be JSON with signed_payload and '
            'signature (digest, cert_chain)', invoke_perform_module=True)
        self.assert_no_secrets(powerscale_module_mock, str(path))
        assert self.calls(powerscale_module_mock, 'PUT') == []

    # Both, check mode, version (AC-012, AC-013)

    def test_both_uploads(self, powerscale_module_mock, cert_file,
                          signed_file):
        """AC-007: one run can upload both."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock, {
            'trust_anchor_path': cert_file, 'signed_approval_path': signed_file,
            'request_id': REQUEST_ID})
        assert result['trust_anchor']['uploaded'] is True
        assert result['signed_approval']['uploaded'] is True

    def test_check_mode_no_upload(self, powerscale_module_mock, cert_file,
                                  signed_file):
        """AC-013: check mode makes no upload and returns changed: true."""
        self.cluster(powerscale_module_mock)
        powerscale_module_mock.module.check_mode = True
        result = self.run(powerscale_module_mock, {
            'trust_anchor_path': cert_file, 'trust_anchor_name': 'dell-ca',
            'signed_approval_path': signed_file, 'request_id': REQUEST_ID})
        assert result['changed'] is True
        assert self.calls(powerscale_module_mock, 'POST') == []
        assert self.calls(powerscale_module_mock, 'PUT') == []
        assert result['signed_approval']['status'] == 'pending'

    def test_old_onefs_fails(self, powerscale_module_mock, cert_file):
        """AC-013: OneFS older than 9.14 fails with the named message."""
        self.set_module_params(self.get_module_args,
                               {'trust_anchor_path': cert_file})
        self.set_release(powerscale_module_mock, Mock.RELEASE_9_13)
        self.capture_fail_json_call(
            'This module requires OneFS 9.14 or later',
            invoke_perform_module=True)
        powerscale_module_mock.api_client.call_api.assert_not_called()

    def test_argument_spec(self):
        spec = get_mpa_dell_approval_parameters()
        assert spec['trust_anchor_path'] == {'type': 'path', 'no_log': True}
        assert spec['signed_approval_path'] == {'type': 'path',
                                                'no_log': True}
        assert spec['trust_anchor_name'] == {'type': 'str'}
        assert spec['force'] == {'type': 'bool', 'default': False}
        assert spec['request_id'] == {'type': 'str'}
        assert spec['mpa_wait_for_approval'] == {'type': 'bool',
                                                 'default': False}
        assert spec['mpa_wait_timeout'] == {'type': 'int', 'default': 600}
        assert not any('otp' in k or 'totp' in k for k in spec)

    def test_trust_anchor_other_error(self, powerscale_module_mock, cert_file):
        """AC-007: other API errors fail with the cluster message."""
        self.cluster(powerscale_module_mock, {('POST', TRUST_PATH): error(
            400, 'Trust anchor already exists', 'AEC_CONFLICT')})
        self.set_module_params(self.get_module_args,
                               {'trust_anchor_path': cert_file})
        self.capture_fail_json_call(
            'Uploading the trust anchor failed: Trust anchor already exists',
            invoke_perform_module=True)

    @pytest.mark.parametrize('response, message', [
        (MockApiException(404, 'not found'), "MPA request '%s' not found"),
        ({'requests': []}, "MPA request '%s' not found"),
        (MockApiException(500, 'internal failure'), 'Reading MPA request %s failed'),
    ])
    def test_request_lookup_failures(self, powerscale_module_mock,
                                     signed_file, response, message):
        """AC-007: a missing or unreadable request fails clearly."""
        self.cluster(powerscale_module_mock, {REQUEST_PATH: response})
        self.set_module_params(self.get_module_args, {
            'signed_approval_path': signed_file, 'request_id': REQUEST_ID})
        self.capture_fail_json_call(message % REQUEST_ID,
                                    invoke_perform_module=True)
        assert self.calls(powerscale_module_mock, 'PUT') == []

    def test_non_string_field_fails(self, powerscale_module_mock, tmp_path):
        """AC-012: a field that is not a non-empty string is rejected."""
        path = tmp_path / 'bad.json'
        path.write_text(json.dumps({'signed_payload': 5, 'signature': {
            'digest': 'x', 'cert_chain': ''}}))
        self.set_module_params(self.get_module_args, {
            'signed_approval_path': str(path), 'request_id': REQUEST_ID})
        self.capture_fail_json_call('The signed approval file must be JSON',
                                    invoke_perform_module=True)
