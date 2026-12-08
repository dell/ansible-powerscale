# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.

# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Shared Multi-Party Authorization (MPA) detect, poll and retry handler.

An MPA-aware module wraps its gated PAPI call in ``execute_with_mpa``. When the
cluster answers with a pending-approval error, the handler surfaces the MPA
request ID unchanged. With ``wait=True`` it polls the request until it is
approved, then retries the original operation exactly once.
"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import json
import re
import time

from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import mpa_utils

REQUEST_ID_KEYS = ('mpa_request_id', 'request_id', 'id')
ONEFS_PENDING_MESSAGE = re.compile(
    r'\bA request (\S+) to perform this action is pending approval\b',
    re.IGNORECASE)
MPA_MESSAGE = re.compile(r'multi-party|\bmpa\b', re.IGNORECASE)
REQUEST_ID_IN_MESSAGE = re.compile(
    r'request[\s_-]*id\W+([A-Za-z0-9][A-Za-z0-9_-]*)', re.IGNORECASE)


def get_pending_request_id(error):
    """Return the MPA request ID of a pending-approval error, else None."""
    try:
        errors = json.loads(error.body).get('errors', [])
    except (AttributeError, TypeError, ValueError):
        return None
    for item in errors if isinstance(errors, list) else []:
        for key in REQUEST_ID_KEYS:
            if item.get(key):
                return str(item[key])
        message = item.get('message') or ''
        match = ONEFS_PENDING_MESSAGE.search(message)
        if match:
            return match.group(1)
        match = REQUEST_ID_IN_MESSAGE.search(message)
        if match and MPA_MESSAGE.search(message):
            return match.group(1)
    return None


def _lookup_request(api_client, request_id):
    response = mpa_utils.mpa_call(
        api_client, 'GET', '%s/requests/%s' % (mpa_utils.MPA_API_PATH,
                                               request_id))
    return ((response or {}).get('requests') or [{}])[0]


def _fail(module, request_id, status, detail):
    module.fail_json(
        msg='MPA request %s is %s: %s' % (request_id, status, detail),
        mpa_request_id=request_id, mpa_request_status=status)


def wait_for_request(module, api_client, request_id, timeout=600,
                     poll_interval=10, get_request=None, sleep=time.sleep,
                     clock=time.time):
    """Poll an MPA request until it leaves the pending state.

    :param request_id: the MPA request ID to poll.
    :param get_request: callable(request_id) returning the request dict.
    :return: the last request dict read, whose status is not pending.
    Fails the module with the request ID on timeout or lookup failure.
    """
    lookup = get_request or (lambda rid: _lookup_request(api_client, rid))
    deadline = clock() + timeout
    while True:
        try:
            request = lookup(request_id) or {}
        except Exception as error:
            _fail(module, request_id, 'unknown',
                  'unable to read the request status: %s' % error)
        if request.get('status', 'pending') != 'pending':
            return request
        if clock() + poll_interval > deadline:
            _fail(module, request_id, 'pending',
                  'timed out after %s seconds waiting for approval'
                  % timeout)
        sleep(poll_interval)


def execute_with_mpa(module, api_client, operation, wait=False, timeout=600,
                     poll_interval=10, get_request=None, sleep=time.sleep,
                     clock=time.time):
    """Run a gated operation, handling a pending MPA approval.

    :param operation: zero-argument callable performing the gated PAPI call;
        it must raise on error.
    :param wait: poll for approval and retry once when True.
    :param timeout: seconds to wait for approval.
    :param poll_interval: seconds between polls.
    :param get_request: callable(request_id) returning the request dict.
    :return: the operation result.
    """
    try:
        return operation()
    except Exception as error:
        request_id = get_pending_request_id(error)
        if request_id is None:
            raise
    if not wait:
        _fail(module, request_id, 'pending',
              'approval is required before this operation can run')
    status = wait_for_request(module, api_client, request_id, timeout,
                              poll_interval, get_request, sleep,
                              clock).get('status')
    if status == 'approved':
        return operation()
    if status == 'completed':
        _fail(module, request_id, status,
              'the request already completed and cannot be reused')
    _fail(module, request_id, status, 'the operation was not retried')


def mpa_parameters():
    """Argument spec entries shared by MPA-aware modules."""
    return {
        'mpa_wait_for_approval': {'type': 'bool', 'default': False},
        'mpa_wait_timeout': {'type': 'int', 'default': 600}
    }


def run_gated(module, api_client, operation):
    """Run a gated operation with the module's MPA wait settings.

    Non-MPA errors are raised unchanged, so callers keep their own error
    handling. Missing settings default to no waiting and 600 seconds.
    """
    params = module.params
    return execute_with_mpa(
        module, api_client, operation,
        wait=bool(params.get('mpa_wait_for_approval')),
        timeout=params.get('mpa_wait_timeout') or 600)
