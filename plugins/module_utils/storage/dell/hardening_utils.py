# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-

# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Shared helpers for the hardening modules."""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import mpa_utils

LIST_PATH = '/platform/16/hardening/list'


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
