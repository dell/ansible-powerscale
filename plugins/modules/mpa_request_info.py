#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for retrieving MPA request information on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: mpa_request_info

version_added: '3.12.0'

short_description: Get Multi-Party Authorization request information on PowerScale
description:
- Retrieve the Multi-Party Authorization (MPA) requests on a PowerScale
  cluster.
- Requests can be listed, filtered, or viewed by ID.
- All result pages are collected automatically.
- This module requires OneFS 9.14 or later.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Sankaranarayanan RM (@sankaranarayanan-rm)

options:
  request_id:
    description:
    - The ID of a single MPA request to retrieve.
    - The module fails if no request with this ID exists.
    - When set, the list filters other than I(zone) are ignored.
    type: str
  status:
    description:
    - Return only requests with this status.
    type: str
    choices: ['approved', 'cancelled', 'completed', 'pending', 'rejected']
  action:
    description:
    - Return only requests for this privileged action, for example
      C(apply_hardening).
    type: str
  service:
    description:
    - Return only requests for actions owned by this service, for example
      C(hardening).
    type: str
  created_by:
    description:
    - Return only requests created by this user.
    type: str
  request_for:
    description:
    - Return only requests created for this user.
    type: str
  zone:
    description:
    - The access zone of the requests.
    type: str
  limit:
    description:
    - The number of requests to fetch per page.
    - All pages are returned regardless of this value.
    type: int

notes:
- This is a read-only info module and does not make any changes.
- The I(check_mode) is supported.
- Requests cannot be created, approved or cancelled with this module.
'''

EXAMPLES = r'''
- name: List all MPA requests
  dellemc.powerscale.mpa_request_info:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"

- name: List pending hardening requests created by the current user
  dellemc.powerscale.mpa_request_info:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    status: "pending"
    service: "hardening"
    created_by: "{{api_user}}"

- name: View one MPA request
  dellemc.powerscale.mpa_request_info:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    request_id: "{{request_id}}"
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool

requests:
    description: The list of MPA requests.
    returned: always
    type: list
    contains:
        id:
            description: The request ID.
            type: str
        action:
            description: The privileged action.
            type: str
        service:
            description: The service that owns the action.
            type: str
        status:
            description: The request status.
            type: str
        created_by:
            description: The user who created the request.
            type: str
        request_for:
            description: The user the request was created for.
            type: str
        creation_time:
            description: Creation time in Unix epoch seconds.
            type: int
        last_update_time:
            description: Last update time in Unix epoch seconds.
            type: int
        zone_id:
            description: The ID of the access zone of the request.
            type: int
        resource_type:
            description: The type of resource the action targets.
            type: str
        resource_ids:
            description: The resource IDs the action targets.
            type: list
        action_payload:
            description: The key/value payload of the action.
            type: list
        system_created:
            description: Whether the system created the request.
            type: bool
        approvals:
            description:
            - The approval decisions, including C(approval_valid_before).
            - Returned only when I(request_id) is set.
            type: list
        cluster_guid:
            description:
            - The cluster GUID.
            - Returned only when I(request_id) is set.
            type: str
    sample: [
        {
            "id": "req-1001",
            "action": "apply_hardening",
            "service": "hardening",
            "status": "pending",
            "created_by": "root",
            "request_for": "root",
            "creation_time": 1700001000,
            "last_update_time": 1700001000,
            "zone_id": 1,
            "resource_type": "profile",
            "resource_ids": ["root-lockdown"],
            "action_payload": [],
            "system_created": false
        }
    ]
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils, mpa_utils

LOG = utils.get_logger('mpa_request_info')

REQUESTS_PATH = mpa_utils.MPA_API_PATH + '/requests'
FILTERS = ('status', 'action', 'service', 'created_by', 'request_for', 'zone',
           'limit')


class MpaRequestInfo(object):
    """Class with MPA request info operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_mpa_request_info_parameters())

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

    def fail(self, msg):
        LOG.error(msg)
        self.module.fail_json(msg=msg)

    def get_request(self, request_id, zone):
        """Get one request by ID; fail when it does not exist."""
        path = '%s/%s' % (REQUESTS_PATH, request_id)
        query = {'zone': zone} if zone else {}
        try:
            response = mpa_utils.mpa_call(self.api_client, 'GET', path,
                                          query_params=query)
        except Exception as e:
            if getattr(e, 'status', None) == 404:
                self.fail("MPA request '%s' not found" % request_id)
            self.fail('GET %s failed with error: %s'
                      % (path, utils.determine_error(e)))
        requests = (response or {}).get('requests') or []
        if not requests:
            self.fail("MPA request '%s' not found" % request_id)
        return requests

    def list_requests(self, params):
        """List requests with filters, following every resume token."""
        query = {k: params[k] for k in FILTERS
                 if params.get(k) is not None}
        requests = []
        while True:
            response = mpa_utils.mpa_get(self.module, self.api_client,
                                         REQUESTS_PATH,
                                         query_params=query) or {}
            requests.extend(response.get('requests') or [])
            resume = response.get('resume')
            if not resume:
                return requests
            query = {'resume': resume}

    def perform_module_operation(self):
        """Perform the MPA request info operation"""
        mpa_utils.check_onefs_version(self.module, self.api_client,
                                      self.isi_sdk)
        params = self.module.params
        if params['request_id']:
            requests = self.get_request(params['request_id'], params['zone'])
        else:
            requests = self.list_requests(params)
        self.module.exit_json(changed=False, requests=requests)


def get_mpa_request_info_parameters():
    """Provide parameters required for the MPA request info module"""
    return {
        'request_id': {'type': 'str'},
        'status': {'type': 'str', 'choices': ['approved', 'cancelled', 'completed',
                                              'pending', 'rejected']},
        'action': {'type': 'str'},
        'service': {'type': 'str'},
        'created_by': {'type': 'str'},
        'request_for': {'type': 'str'},
        'zone': {'type': 'str'},
        'limit': {'type': 'int'}
    }


def main():
    """Create the module object and perform the action"""
    obj = MpaRequestInfo()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
