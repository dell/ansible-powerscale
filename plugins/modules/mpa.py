#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing Multi-Party Authorization on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: mpa

version_added: '3.12.0'

short_description: Manage Multi-Party Authorization on PowerScale
description:
- Enable Multi-Party Authorization (MPA) on a PowerScale cluster.
- Enabling MPA cannot be undone. OneFS does not allow MPA to be disabled once
  it is enabled, and the module fails when disabling is requested.
- The module fails, and makes no change, when fewer than two approvers are
  registered, or when the cluster refuses because it is in Compliance Mode.
- This module requires OneFS 9.14 or later.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Sankaranarayanan RM (@sankaranarayanan-rm)

options:
  mpa_enabled:
    description:
    - Whether MPA is enabled.
    - Only C(true) is accepted. A request for C(false) fails, because MPA
      cannot be disabled once enabled.
    type: bool
    required: true
  confirm_irreversible:
    description:
    - Confirms that you understand enabling MPA is irreversible.
    - Required when the module has to enable MPA. It is not needed when MPA
      is already enabled.
    type: bool
    default: false

notes:
- The I(check_mode) is supported.
- Retention periods for MPA requests are not configurable with this module.
- The module does not register approvers or approve requests.
'''

EXAMPLES = r'''
- name: Enable MPA (cannot be undone)
  dellemc.powerscale.mpa:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    mpa_enabled: true
    confirm_irreversible: true

- name: Preview enabling MPA in check mode
  dellemc.powerscale.mpa:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    mpa_enabled: true
    confirm_irreversible: true
  check_mode: true
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool

mpa_settings:
    description: The MPA global settings.
    returned: always
    type: dict
    contains:
        mpa_enabled:
            description: Whether MPA is enabled.
            type: bool
        last_update_time:
            description: Time of the last MPA state update, in Unix epoch
                         seconds.
            type: int
    sample: {
        "mpa_enabled": true,
        "last_update_time": 1700000000
    }
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils, mpa_utils

LOG = utils.get_logger('mpa')

GLOBAL_PATH = mpa_utils.MPA_API_PATH + '/settings/global'
APPROVERS_PATH = mpa_utils.MPA_API_PATH + '/approvers'
MIN_APPROVERS = 2


class Mpa(object):
    """Class with MPA settings operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_mpa_parameters())

        self.module = AnsibleModule(
            argument_spec=self.module_params,
            supports_check_mode=True
        )

        PREREQS_VALIDATE = utils.validate_module_pre_reqs(self.module.params)
        if PREREQS_VALIDATE \
                and not PREREQS_VALIDATE["all_packages_found"]:
            self.module.fail_json(
                msg=PREREQS_VALIDATE["error_message"])

        self.api_client = utils.get_powerscale_connection(self.module.params)
        self.isi_sdk = utils.get_powerscale_sdk()
        LOG.info('Got the isi_sdk instance for authorization on to PowerScale')

    def get_settings(self):
        """Get the MPA global settings."""
        return mpa_utils.mpa_get(self.module, self.api_client,
                                 GLOBAL_PATH) or {}

    def count_registered_approvers(self):
        """Count the approvers whose registration is complete."""
        response = mpa_utils.mpa_get(
            self.module, self.api_client, APPROVERS_PATH,
            query_params={'registration_status': 'Registered'})
        return len((response or {}).get('approvers') or [])

    def enable_mpa(self):
        """Enable MPA; the cluster refusal is reported with its reason."""
        try:
            mpa_utils.mpa_call(self.api_client, 'PUT', GLOBAL_PATH,
                               body={'mpa_enabled': True})
        except Exception as e:
            error = utils.determine_error(e)
            if 'compliance' in error.lower():
                msg = 'The cluster refused to enable MPA because it is in ' \
                      'Compliance Mode: %s' % error
            else:
                msg = 'Enabling MPA failed with error: %s' % error
            LOG.error(msg)
            self.module.fail_json(msg=msg)

    def perform_module_operation(self):
        """Perform the MPA operation"""
        params = self.module.params
        mpa_utils.check_onefs_version(self.module, self.api_client,
                                      self.isi_sdk)
        if not params['mpa_enabled']:
            msg = 'MPA cannot be disabled once enabled'
            LOG.error(msg)
            self.module.fail_json(msg=msg)

        settings = self.get_settings()
        if settings.get('mpa_enabled'):
            self.module.exit_json(changed=False, mpa_settings=settings)
        else:
            self.enable_mpa_with_checks(params, settings)

    def enable_mpa_with_checks(self, params, settings):
        """Validate the preconditions and enable MPA"""
        if not params['confirm_irreversible']:
            msg = 'Enabling MPA is irreversible. Set confirm_irreversible ' \
                  'to true to proceed.'
            LOG.error(msg)
            self.module.fail_json(msg=msg)
        approvers = self.count_registered_approvers()
        if approvers < MIN_APPROVERS:
            msg = 'MPA requires at least two registered approvers, but ' \
                  '%s found' % approvers
            LOG.error(msg)
            self.module.fail_json(msg=msg)

        if not self.module.check_mode:
            self.enable_mpa()
            settings = self.get_settings()
            LOG.info('MPA enabled')
        else:
            settings = dict(settings, mpa_enabled=True)
        self.module.exit_json(changed=True, mpa_settings=settings)


def get_mpa_parameters():
    """Provide parameters required for the MPA module"""
    return {
        'mpa_enabled': {'type': 'bool', 'required': True},
        'confirm_irreversible': {'type': 'bool', 'default': False}
    }


def main():
    """Create the module object and perform the action"""
    obj = Mpa()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
