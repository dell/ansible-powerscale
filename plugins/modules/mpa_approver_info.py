#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for retrieving MPA approver information on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: mpa_approver_info

version_added: '3.12.0'

short_description: Get Multi-Party Authorization approver information on PowerScale
description:
- Retrieve the Multi-Party Authorization (MPA) approvers registered on a
  PowerScale cluster.
- Approvers can be listed, filtered by registration status, or viewed by ID.
- This module requires OneFS 9.14 or later.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Sankaranarayanan RM (@sankaranarayanan-rm)

options:
  registration_status:
    description:
    - Return only approvers with this registration status.
    type: str
    choices: ['Registration_Initiated', 'Pending_Approval', 'Registered',
              'Registration_Denied']
  approver_id:
    description:
    - The ID of a single approver to retrieve.
    - The module fails if no approver with this ID exists.
    type: str

notes:
- This is a read-only info module and does not make any changes.
- The I(check_mode) is supported.
- Approvers cannot be registered, approved or removed with this module.
'''

EXAMPLES = r'''
- name: List all MPA approvers
  dellemc.powerscale.mpa_approver_info:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"

- name: List registered MPA approvers
  dellemc.powerscale.mpa_approver_info:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    registration_status: "Registered"

- name: View one MPA approver
  dellemc.powerscale.mpa_approver_info:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    approver_id: "alice"
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool

approvers:
    description: The list of MPA approvers.
    returned: always
    type: list
    contains:
        approver_id:
            description: The approver ID.
            type: str
        registration_status:
            description: The registration status of the approver.
            type: str
        creation_time:
            description: Creation time in Unix epoch seconds.
            type: int
        registration_update_time:
            description: Last registration update time in Unix epoch seconds.
            type: int
    sample: [
        {
            "approver_id": "alice",
            "registration_status": "Registered",
            "creation_time": 1700000000,
            "registration_update_time": 1700000100
        }
    ]
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils, mpa_utils

LOG = utils.get_logger('mpa_approver_info')

APPROVERS_PATH = mpa_utils.MPA_API_PATH + '/approvers'


class MpaApproverInfo(object):
    """Class with MPA approver info operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_mpa_approver_info_parameters())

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

    def get_approvers(self, registration_status):
        """Get the approvers, optionally filtered by registration status."""
        query = {}
        if registration_status:
            query['registration_status'] = registration_status
        response = mpa_utils.mpa_get(self.module, self.api_client,
                                     APPROVERS_PATH, query_params=query)
        return (response or {}).get('approvers') or []

    def perform_module_operation(self):
        """Perform the MPA approver info operation"""
        mpa_utils.check_onefs_version(self.module, self.api_client,
                                      self.isi_sdk)
        approver_id = self.module.params['approver_id']
        approvers = self.get_approvers(
            self.module.params['registration_status'])
        if approver_id:
            approvers = [a for a in approvers
                         if a.get('approver_id') == approver_id]
            if not approvers:
                msg = "MPA approver '%s' not found" % approver_id
                LOG.error(msg)
                self.module.fail_json(msg=msg)
        self.module.exit_json(changed=False, approvers=approvers)


def get_mpa_approver_info_parameters():
    """Provide parameters required for the MPA approver info module"""
    return {
        'registration_status': {
            'type': 'str',
            'choices': ['Registration_Initiated', 'Pending_Approval',
                        'Registered', 'Registration_Denied']},
        'approver_id': {'type': 'str'}
    }


def main():
    """Create the module object and perform the action"""
    obj = MpaApproverInfo()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
