#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for listing MPA privileged actions on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: mpa_privilege_action_info

version_added: '3.12.0'

short_description: Get Multi-Party Authorization privileged action information on PowerScale
description:
- List the privileged actions that Multi-Party Authorization (MPA) gates on a
  PowerScale cluster, with the service that owns each action and whether a
  request can be created manually or automatically.
- The metadata returned by the cluster is authoritative for the set of
  actions on that OneFS version.
- This module requires OneFS 9.14 or later.
- The cluster only returns this metadata when MPA is enabled.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Sankaranarayanan RM (@sankaranarayanan-rm)

options:
  service:
    description:
    - Return only the actions owned by this service or component.
    type: str
  action:
    description:
    - Return only the privileged action with this name.
    type: str
  manual:
    description:
    - When C(true), return only actions whose requests can be created
      manually through the UI, CLI or API.
    - When C(false), return only actions that cannot be created manually.
    type: bool

notes:
- This is a read-only info module and does not make any changes.
- The I(check_mode) is supported.
'''

EXAMPLES = r'''
- name: List all MPA privileged actions
  dellemc.powerscale.mpa_privilege_action_info:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"

- name: List the actions that can be requested manually
  dellemc.powerscale.mpa_privilege_action_info:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    manual: true

- name: List the actions of one service
  dellemc.powerscale.mpa_privilege_action_info:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    service: "snapshot"
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool

privileged_actions:
    description: The privileged actions gated by MPA.
    returned: always
    type: list
    contains:
        service:
            description: The service or component that owns the action.
            type: str
        service_display_name:
            description: Display name of the owning service.
            type: str
        action:
            description: The privileged action name.
            type: str
        display_name:
            description: Display name of the action.
            type: str
        description:
            description: Description of the action.
            type: str
        manual_creation:
            description: Whether a request can be created manually.
            type: bool
        auto_creation:
            description: Whether a request is created automatically when
                         the action is attempted.
            type: bool
        number_of_approvals_required:
            description: Approvals needed, when the cluster reports it.
            type: int
    sample: [
        {
            "service": "hardening",
            "service_display_name": "Hardening",
            "action": "apply_hardening",
            "display_name": "Apply hardening",
            "description": "Apply a hardening profile",
            "manual_creation": true,
            "auto_creation": true,
            "number_of_approvals_required": 2
        }
    ]
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils, mpa_utils

LOG = utils.get_logger('mpa_privilege_action_info')

METADATA_PATH = mpa_utils.MPA_API_PATH + \
    '/settings/privilege-action/metadata'


class MpaPrivilegeActionInfo(object):
    """Class with MPA privileged action info operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_mpa_privilege_action_info_parameters())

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

    def get_query(self):
        """Build the query parameters from the module filters."""
        params = self.module.params
        query = {}
        for key in ('service', 'action'):
            if params[key]:
                query[key] = params[key]
        if params['manual'] is not None:
            query['manual'] = 'true' if params['manual'] else 'false'
        return query

    @staticmethod
    def flatten(response):
        """Flatten the per-service metadata into one entry per action."""
        actions = []
        for service in (response or {}).get('privileged-actions-metadata') \
                or []:
            for item in service.get('actions') or []:
                meta = item.get('action_metadata') or {}
                creation = (item.get('request_metadata') or {}) \
                    .get('creation_mode') or {}
                entry = {
                    'service': service.get('service'),
                    'service_display_name': service.get('display_name'),
                    'action': meta.get('id'),
                    'display_name': meta.get('display_name'),
                    'description': meta.get('description'),
                    'manual_creation': creation.get('manual'),
                    'auto_creation': creation.get('auto'),
                }
                if meta.get('number_of_approvals_required') is not None:
                    entry['number_of_approvals_required'] = \
                        meta['number_of_approvals_required']
                actions.append(entry)
        return actions

    def perform_module_operation(self):
        """Perform the MPA privileged action info operation"""
        mpa_utils.check_onefs_version(self.module, self.api_client,
                                      self.isi_sdk)
        response = mpa_utils.mpa_get(self.module, self.api_client,
                                     METADATA_PATH,
                                     query_params=self.get_query())
        self.module.exit_json(changed=False,
                              privileged_actions=self.flatten(response))


def get_mpa_privilege_action_info_parameters():
    """Provide parameters required for the MPA privileged action module"""
    return {
        'service': {'type': 'str'},
        'action': {'type': 'str'},
        'manual': {'type': 'bool'}
    }


def main():
    """Create the module object and perform the action"""
    obj = MpaPrivilegeActionInfo()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
