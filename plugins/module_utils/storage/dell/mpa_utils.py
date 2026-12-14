# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.

# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Shared API layer for the Multi-Party Authorization (MPA) modules.

The isilon-sdk bindings have no typed methods for the MPA namespace, so the
helpers here call the SDK ``ApiClient.call_api()`` directly. This inherits the
authenticated session, TLS settings and CSRF handling of every other module.
"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils

MPA_API_PATH = '/platform/23/mpa'
MIN_ONEFS_VERSION = (9, 14)
VERSION_ERROR = 'This module requires OneFS 9.14 or later'


def mpa_call(api_client, method, path, body=None, query_params=None):
    """Call a PAPI endpoint and return the deserialized response.

    Exceptions propagate to the caller so that shared handlers can inspect
    the error body (for example to detect a pending MPA approval).
    :param api_client: the SDK ApiClient instance.
    :param method: HTTP method, e.g. 'GET', 'PUT', 'POST'.
    :param path: the PAPI resource path.
    :param body: optional JSON-serializable request body.
    :param query_params: optional dict of query parameters.
    :return: the deserialized response, or None for an empty response.
    """
    query = list((query_params or {}).items())
    return api_client.call_api(
        path, method, {}, query, {}, body=body, post_params=[], files={},
        response_type='object', auth_settings=['basicAuth'],
        _return_http_data_only=True, _preload_content=True)


def _call_or_fail(module, api_client, method, path, body=None,
                  query_params=None):
    try:
        return mpa_call(api_client, method, path, body, query_params)
    except Exception as e:
        module.fail_json(msg='%s %s failed with error: %s'
                         % (method, path, utils.determine_error(e)))


def mpa_get(module, api_client, path, query_params=None):
    """GET an MPA endpoint; any failure ends the module with fail_json."""
    return _call_or_fail(module, api_client, 'GET', path,
                         query_params=query_params)


def mpa_put(module, api_client, path, body, query_params=None):
    """PUT to an MPA endpoint; any failure ends the module with fail_json."""
    return _call_or_fail(module, api_client, 'PUT', path, body=body,
                         query_params=query_params)


def mpa_post(module, api_client, path, body, query_params=None):
    """POST to an MPA endpoint; any failure ends the module with fail_json."""
    return _call_or_fail(module, api_client, 'POST', path, body=body,
                         query_params=query_params)


def check_onefs_version(module, api_client, isi_sdk):
    """Fail the module when the cluster runs OneFS older than 9.14."""
    try:
        config = isi_sdk.ClusterApi(api_client).get_cluster_config().to_dict()
        release = config['onefs_version']['release']
        version = tuple(int(part) for part in release.split('.')[:2])
    except Exception as e:
        module.fail_json(msg='Unable to determine the OneFS version: %s'
                         % utils.determine_error(e))
    if version < MIN_ONEFS_VERSION:
        module.fail_json(msg=VERSION_ERROR)
