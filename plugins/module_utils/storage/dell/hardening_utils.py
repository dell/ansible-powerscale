# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.

# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Shared helpers for the hardening modules."""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import json

from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import mpa_utils

LIST_PATH = '/platform/16/hardening/list'
REPORTS_PATH = '/platform/16/hardening/reports'
NO_LICENSE_MESSAGE = 'Hardening license is not installed'
NO_REPORT_MESSAGE = 'No hardening report available'


def error_messages(error):
    """Return the error messages in a PAPI error body."""
    try:
        errors = json.loads(error.body).get('errors') or []
    except (AttributeError, TypeError, ValueError):
        return []
    return [item.get('message') or '' for item in errors
            if isinstance(item, dict)]


def is_license_error(error):
    return getattr(error, 'status', None) == 403 and any(
        'not currently installed' in message
        for message in error_messages(error))


def reboot_nodes(report):
    """Return the report nodes that still need a reboot.

    OneFS marks a node either in its status or, for a pending Root Lockdown
    reboot, in the message of a node rule that is not applied. That message
    only means a pending reboot while the profile is applied; once the profile
    is removed the same rule stays not applied, so it is ignored.
    """
    nodes = []
    for profile in (report or {}).get('profiles') or []:
        for node in profile.get('nodes') or []:
            rule_hint = profile.get('applied') and any(
                'reboot' in (r.get('error_message') or '').lower()
                for r in node.get('rules') or []
                if r.get('status') != 'Applied')
            if rule_hint or 'reboot' in (node.get('status') or '').lower():
                nodes.append(dict(profile=profile.get('name'),
                                  lnn=node.get('lnn'),
                                  name=node.get('name'),
                                  status=node.get('status')))
    return nodes


def report_time(report):
    """Return the newest rule-check time in a report, 0 when it has none."""
    times = [0]
    for profile in (report or {}).get('profiles') or []:
        times.append((profile.get('cluster_wide') or {}).get('time') or 0)
        times.extend(n.get('time') or 0 for n in profile.get('nodes') or [])
    return max(times)


def get_profiles(module, api_client):
    """Return the hardening profiles from the cluster."""
    return (mpa_utils.mpa_get(module, api_client, LIST_PATH) or {}) \
        .get('profiles') or []


def validate_profile(module, profiles, name):
    """Fail with the valid profile names when name is not on the cluster."""
    names = [p.get('name') for p in profiles]
    if name not in names:
        module.fail_json(msg='Unknown profile. Valid profiles: %s'
                         % ', '.join(names))
