#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing MPA requests on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: mpa_request

version_added: '3.12.0'

short_description: Manage Multi-Party Authorization requests on PowerScale
description:
- Create, update and cancel Multi-Party Authorization (MPA) requests on a
  PowerScale cluster.
- Optionally wait until a registered approver approves the request.
- This module requires OneFS 9.14 or later.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Sankaranarayanan RM (@sankaranarayanan-rm)

options:
  action:
    description:
    - The privileged action to request, for example C(apply_hardening).
    - Required with I(service) to create a request.
    type: str
  service:
    description:
    - The service that owns the privileged action, for example
      C(hardening).
    - Required with I(action) to create a request.
    type: str
  resource_type:
    description:
    - The type of resource the action targets.
    type: str
  resource_ids:
    description:
    - The resource IDs the action targets.
    - Can be updated while the request is pending.
    type: list
    elements: str
  request_for:
    description:
    - The user the request is created for.
    type: str
  action_payload:
    description:
    - Key/value pairs for the privileged action.
    - On update, only the values of keys that already exist on the request
      can be changed.
    type: list
    elements: dict
    suboptions:
      key:
        description:
        - The payload key.
        type: str
        required: true
      value:
        description:
        - The payload value.
        type: str
        required: true
  zone:
    description:
    - The access zone of the request.
    type: str
  request_id:
    description:
    - The ID of an existing request to update, wait on or cancel.
    - Required when I(state) is C(absent).
    - When set, I(action), I(service), I(resource_type) and I(request_for)
      are ignored.
    type: str
  state:
    description:
    - C(present) creates a request, or updates the request given by
      I(request_id).
    - C(absent) cancels the request given by I(request_id).
    type: str
    default: present
    choices: ['present', 'absent']
  mpa_wait_for_approval:
    description:
    - Wait until the request is approved, rejected or cancelled, or until
      I(mpa_wait_timeout) passes.
    - The module fails unless the request is approved.
    - Ignored in check mode and when I(state) is C(absent).
    type: bool
    default: false
  mpa_wait_timeout:
    description:
    - Seconds to wait for approval.
    type: int
    default: 600

notes:
- The I(check_mode) is supported.
- Creating a request is idempotent. A pending request created by
  I(api_user) with the same action, service, resource type, resource IDs,
  zone and, when given, I(request_for) and I(action_payload), is returned
  with C(changed=false). Requests created by other users are never reused.
- Actions that OneFS only creates automatically, such as
  C(delete_snapshot), cannot be requested manually.
- Requests cannot be approved or rejected with this module, and no
  parameter accepts an approver one-time code.
- Cancelling sends C(status=cancelled); OneFS has no request delete.
'''

EXAMPLES = r'''
- name: Request approval to apply the root lockdown hardening profile
  dellemc.powerscale.mpa_request:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    action: "apply_hardening"
    service: "hardening"
    resource_type: "profile"
    resource_ids:
      - "root-lockdown"
  register: mpa_req

- name: Wait for a human approver to approve the request
  dellemc.powerscale.mpa_request:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    request_id: "{{mpa_req.request.id}}"
    mpa_wait_for_approval: true
    mpa_wait_timeout: 1800

- name: Update the resources of a pending request
  dellemc.powerscale.mpa_request:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    request_id: "{{mpa_req.request.id}}"
    resource_ids:
      - "stig"

- name: Cancel a request
  dellemc.powerscale.mpa_request:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    request_id: "{{mpa_req.request.id}}"
    state: "absent"
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool

request:
    description:
    - The MPA request.
    - In check mode, for a request that would be created, the planned
      request body.
    returned: always
    type: dict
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
        approvals:
            description: The approval decisions.
            type: list
    sample: {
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
        "approvals": []
    }
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils, mpa_utils, mpa_handler

LOG = utils.get_logger('mpa_request')

REQUESTS_PATH = mpa_utils.MPA_API_PATH + '/requests'
METADATA_PATH = mpa_utils.MPA_API_PATH + \
    '/settings/privilege-action/metadata'
CANCELLABLE = ('pending', 'approved')


class MpaRequest(object):
    """Class with MPA request operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_mpa_request_parameters())

        self.module = AnsibleModule(
            argument_spec=self.module_params,
            required_if=[('state', 'absent', ['request_id'])],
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

    def fail(self, msg, request=None):
        LOG.error(msg)
        extra = {}
        if request:
            extra = {'mpa_request_id': request.get('id'),
                     'mpa_request_status': request.get('status')}
        self.module.fail_json(msg=msg, **extra)

    def zone_query(self):
        zone = self.module.params['zone']
        return {'zone': zone} if zone else {}

    def get_request(self, request_id):
        """Get one request by ID; fail when it does not exist."""
        path = '%s/%s' % (REQUESTS_PATH, request_id)
        try:
            response = mpa_utils.mpa_call(self.api_client, 'GET', path,
                                          query_params=self.zone_query())
        except Exception as e:
            if getattr(e, 'status', None) == 404:
                self.fail("MPA request '%s' not found" % request_id)
            self.fail('GET %s failed with error: %s'
                      % (path, utils.determine_error(e)))
        requests = (response or {}).get('requests') or []
        if not requests:
            self.fail("MPA request '%s' not found" % request_id)
        return requests[0]

    @staticmethod
    def payload_dict(payload):
        return {item['key']: item['value'] for item in payload or []}

    def matches(self, request, body):
        """Whether an existing pending request satisfies the create body."""
        if request.get('resource_type') != body.get('resource_type'):
            return False
        if sorted(request.get('resource_ids') or []) != \
                sorted(body.get('resource_ids') or []):
            return False
        if 'request_for' in body and \
                request.get('request_for') != body['request_for']:
            return False
        if 'action_payload' in body and \
                self.payload_dict(request.get('action_payload')) != \
                self.payload_dict(body['action_payload']):
            return False
        return True

    def find_own_pending(self, body):
        """Find a matching pending request created by the connecting user."""
        query = dict(self.zone_query(), status='pending',
                     action=body['action'], service=body['service'],
                     created_by=self.module.params['api_user'])
        while True:
            response = mpa_utils.mpa_get(self.module, self.api_client,
                                         REQUESTS_PATH,
                                         query_params=query) or {}
            for request in response.get('requests') or []:
                if request.get('created_by') == \
                        self.module.params['api_user'] \
                        and self.matches(request, body):
                    return request
            if not response.get('resume'):
                return None
            query = {'resume': response['resume']}

    @staticmethod
    def action_metadata(response, service, action):
        """Yield the metadata entries for the given service and action."""
        for svc in response.get('privileged-actions-metadata') or []:
            if svc.get('service') != service:
                continue
            for item in svc.get('actions') or []:
                if (item.get('action_metadata') or {}).get('id') == action:
                    yield item

    def check_manual_creation(self, service, action):
        """Fail when OneFS only creates requests for the action itself."""
        response = mpa_utils.mpa_get(
            self.module, self.api_client, METADATA_PATH,
            query_params={'service': service, 'action': action}) or {}
        for item in self.action_metadata(response, service, action):
            creation = (item.get('request_metadata') or {}) \
                .get('creation_mode') or {}
            if creation.get('manual') is False:
                self.fail('This action only allows automatic request '
                          'creation: %s/%s' % (service, action))

    def create_body(self):
        params = self.module.params
        body = {k: params[k] for k in
                ('action', 'service', 'resource_type', 'resource_ids',
                 'request_for', 'action_payload')
                if params[k] is not None}
        return body

    def create(self):
        """Create a request, or return the matching pending one."""
        params = self.module.params
        if not (params['action'] and params['service']):
            self.fail('action and service are required to create an MPA '
                      'request')
        body = self.create_body()
        existing = self.find_own_pending(body)
        if existing:
            return False, existing
        self.check_manual_creation(body['service'], body['action'])
        if self.module.check_mode:
            return True, body
        response = mpa_utils.mpa_post(self.module, self.api_client,
                                      REQUESTS_PATH, body,
                                      query_params=self.zone_query()) or {}
        LOG.info('Created MPA request %s', response.get('id'))
        return True, self.get_request(response.get('id'))

    def update_body(self, request):
        """Build the PUT body for the requested changes, if any."""
        params = self.module.params
        body = {}
        if params['resource_ids'] is not None and \
                sorted(params['resource_ids']) != \
                sorted(request.get('resource_ids') or []):
            body['resource_ids'] = params['resource_ids']
        if params['action_payload'] is not None:
            current = self.payload_dict(request.get('action_payload'))
            merged = dict(current)
            for item in params['action_payload']:
                if item['key'] not in current:
                    self.fail("action_payload key '%s' does not exist on MPA "
                              "request '%s'" % (item['key'], request['id']),
                              request)
                merged[item['key']] = item['value']
            if merged != current:
                body['action_payload'] = [
                    {'key': k, 'value': v} for k, v in merged.items()]
        return body

    def put(self, request_id, body):
        mpa_utils.mpa_put(self.module, self.api_client,
                          '%s/%s' % (REQUESTS_PATH, request_id), body,
                          query_params=self.zone_query())

    def update(self, request_id):
        """Update a pending request, or return it unchanged."""
        request = self.get_request(request_id)
        body = self.update_body(request)
        if not body:
            return False, request
        if request.get('status') != 'pending':
            self.fail('Only pending requests can be updated; MPA request '
                      "'%s' is %s" % (request_id, request.get('status')),
                      request)
        if self.module.check_mode:
            return True, dict(request, **body)
        self.put(request_id, body)
        return True, self.get_request(request_id)

    def cancel(self, request_id):
        """Cancel a request with PUT status cancelled."""
        request = self.get_request(request_id)
        status = request.get('status')
        if status == 'cancelled':
            return False, request
        if status not in CANCELLABLE:
            self.fail("MPA request '%s' is %s and cannot be cancelled"
                      % (request_id, status), request)
        if self.module.check_mode:
            return True, dict(request, status='cancelled')
        self.put(request_id, {'status': 'cancelled'})
        return True, self.get_request(request_id)

    def wait(self, request):
        """Wait for approval; fail unless the request ends up approved."""
        if request.get('status') == 'pending':
            request = mpa_handler.wait_for_request(
                self.module, self.api_client, request['id'],
                timeout=self.module.params['mpa_wait_timeout'],
                get_request=self.get_request)
        if request.get('status') != 'approved':
            self.fail('MPA request %s is %s: the request was not approved'
                      % (request.get('id'), request.get('status')), request)
        return request

    def perform_module_operation(self):
        """Perform the MPA request operation"""
        mpa_utils.check_onefs_version(self.module, self.api_client,
                                      self.isi_sdk)
        params = self.module.params
        if params['state'] == 'absent':
            changed, request = self.cancel(params['request_id'])
        elif params['request_id']:
            changed, request = self.update(params['request_id'])
        else:
            changed, request = self.create()
        if params['mpa_wait_for_approval'] and params['state'] == 'present' \
                and not self.module.check_mode:
            request = self.wait(request)
        self.module.exit_json(changed=changed, request=request)


def get_mpa_request_parameters():
    """Provide parameters required for the MPA request module"""
    return {
        'action': {'type': 'str'},
        'service': {'type': 'str'},
        'resource_type': {'type': 'str'},
        'resource_ids': {'type': 'list', 'elements': 'str'},
        'request_for': {'type': 'str'},
        'action_payload': {
            'type': 'list', 'elements': 'dict',
            'options': {'key': {'type': 'str', 'required': True, 'no_log': False},
                        'value': {'type': 'str', 'required': True}}},
        'zone': {'type': 'str'},
        'request_id': {'type': 'str'},
        'state': {'type': 'str', 'default': 'present',
                  'choices': ['present', 'absent']},
        'mpa_wait_for_approval': {'type': 'bool', 'default': False},
        'mpa_wait_timeout': {'type': 'int', 'default': 600}
    }


def main():
    """Create the module object and perform the action"""
    obj = MpaRequest()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
