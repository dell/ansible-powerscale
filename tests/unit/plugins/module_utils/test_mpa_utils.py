# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the shared MPA API layer (mpa_utils) on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
from mock.mock import MagicMock

from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import mpa_utils
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse

UTILS_EXC = ('ansible_collections.dellemc.powerscale.plugins.module_utils.'
             'storage.dell.utils.ApiException')


@pytest.fixture(autouse=True)
def patch_api_exception(mocker):
    mocker.patch(UTILS_EXC, new=MockApiException)


@pytest.fixture
def module():
    mod = MagicMock()
    mod.fail_json = MagicMock(side_effect=SystemExit)
    return mod


@pytest.fixture
def api_client():
    return MagicMock()


class TestMpaCall:
    """Story ER-56398-mpa-foundation-info-modules: shared call helpers."""

    def test_get_calls_api_with_basic_auth(self, module, api_client):
        api_client.call_api.return_value = {'mpa_enabled': False}
        result = mpa_utils.mpa_get(module, api_client,
                                   '/platform/23/mpa/settings/global')
        assert result == {'mpa_enabled': False}
        args, kwargs = api_client.call_api.call_args
        assert args[0] == '/platform/23/mpa/settings/global'
        assert args[1] == 'GET'
        assert kwargs['auth_settings'] == ['basicAuth']
        assert kwargs['response_type'] == 'object'
        assert kwargs['body'] is None

    def test_get_passes_query_params(self, module, api_client):
        api_client.call_api.return_value = {'approvers': []}
        mpa_utils.mpa_get(module, api_client, '/platform/23/mpa/approvers',
                          query_params={'registration_status': 'Registered'})
        args = api_client.call_api.call_args[0]
        assert args[3] == [('registration_status', 'Registered')]

    def test_put_sends_body(self, module, api_client):
        api_client.call_api.return_value = None
        mpa_utils.mpa_put(module, api_client,
                          '/platform/23/mpa/settings/global',
                          {'mpa_enabled': True})
        args, kwargs = api_client.call_api.call_args
        assert args[1] == 'PUT'
        assert kwargs['body'] == {'mpa_enabled': True}

    def test_post_sends_body(self, module, api_client):
        api_client.call_api.return_value = {'id': 'abc'}
        result = mpa_utils.mpa_post(module, api_client,
                                    '/platform/23/mpa/requests',
                                    {'action': 'x'})
        assert result == {'id': 'abc'}
        args, kwargs = api_client.call_api.call_args
        assert args[1] == 'POST'
        assert kwargs['body'] == {'action': 'x'}
        assert args[3] == []

    @pytest.mark.parametrize('helper', ['mpa_put', 'mpa_post'])
    def test_write_helpers_pass_query_params(self, module, api_client,
                                             helper):
        api_client.call_api.return_value = None
        getattr(mpa_utils, helper)(module, api_client,
                                   '/platform/23/mpa/requests', {'a': 1},
                                   query_params={'zone': 'z1'})
        args, kwargs = api_client.call_api.call_args
        assert args[3] == [('zone', 'z1')]
        assert kwargs['body'] == {'a': 1}

    @pytest.mark.parametrize('helper,args', [
        ('mpa_get', ()), ('mpa_put', ({'a': 1},)), ('mpa_post', ({'a': 1},))])
    def test_api_error_normalised_to_fail_json(self, module, api_client,
                                               helper, args):
        api_client.call_api.side_effect = MockApiException(
            400, '{"errors": [{"code": "AEC_BAD_REQUEST", "message": "boom"}]}')
        with pytest.raises(SystemExit):
            getattr(mpa_utils, helper)(module, api_client, '/p', *args)
        msg = module.fail_json.call_args.kwargs['msg']
        assert 'boom' in msg and '/p' in msg

    def test_non_api_error_normalised(self, module, api_client):
        api_client.call_api.side_effect = ValueError('connection reset')
        with pytest.raises(SystemExit):
            mpa_utils.mpa_get(module, api_client, '/p')
        assert 'connection reset' in module.fail_json.call_args.kwargs['msg']

    def test_raw_call_raises_for_handler(self, api_client):
        api_client.call_api.side_effect = MockApiException(403, 'denied')
        with pytest.raises(MockApiException):
            mpa_utils.mpa_call(api_client, 'POST', '/p', body={})


class TestVersionGuard:
    """FR-A: OneFS < 9.14 fails with the named message."""

    @staticmethod
    def _sdk(release):
        sdk = MagicMock()
        sdk.ClusterApi.return_value.get_cluster_config.return_value = \
            MockSDKResponse({'onefs_version': {'release': release}})
        return sdk

    @pytest.mark.parametrize('release', ['9.14.0.0', '9.15.0.0', '9.16.1.2',
                                         '10.0.0.0'])  # ip-scan:ignore OneFS version, not an IP
    def test_supported_versions_pass(self, module, api_client, release):
        mpa_utils.check_onefs_version(module, api_client, self._sdk(release))
        module.fail_json.assert_not_called()

    @pytest.mark.parametrize('release', ['9.13.0.0', '9.7.0.0', '8.2.2.0'])
    def test_old_versions_fail(self, module, api_client, release):
        with pytest.raises(SystemExit):
            mpa_utils.check_onefs_version(module, api_client,
                                          self._sdk(release))
        assert module.fail_json.call_args.kwargs['msg'] == \
            'This module requires OneFS 9.14 or later'

    def test_version_lookup_failure_fails(self, module, api_client):
        sdk = MagicMock()
        sdk.ClusterApi.return_value.get_cluster_config.side_effect = \
            MockApiException(500, 'down')
        with pytest.raises(SystemExit):
            mpa_utils.check_onefs_version(module, api_client, sdk)
        assert 'OneFS version' in module.fail_json.call_args.kwargs['msg']
