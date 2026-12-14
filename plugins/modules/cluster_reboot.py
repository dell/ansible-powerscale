#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for rebooting PowerScale nodes or the cluster"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: cluster_reboot

version_added: '3.12.0'

short_description: Reboot a node or the whole PowerScale cluster
description:
- Reboot one node, or all nodes of a PowerScale cluster in a rolling
  reboot.
- A reboot is never implicit. The module fails, and makes no API call,
  unless I(confirm_reboot) is C(true).
- Use it, for example, after applying or removing the C(root-lockdown)
  hardening profile, which needs a cluster reboot to take full effect.
- This module requires OneFS 9.14 or later.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Sankaranarayanan RM (@sankaranarayanan-rm)

options:
  reboot_type:
    description:
    - C(rolling) reboots every node of the cluster through the upgrade
      framework, so that the cluster stays available.
    - C(node) reboots the single node given by I(node_lnn).
    type: str
    required: true
    choices: ['node', 'rolling']
  node_lnn:
    description:
    - The logical node number (LNN) of the node to reboot.
    - Required when I(reboot_type) is C(node).
    - Must be a node of the cluster.
    type: int
  confirm_reboot:
    description:
    - Must be C(true) for the module to reboot anything.
    - When C(false) or not set, the module fails without making any API
      call, also in check mode.
    type: bool
    default: false
  drain_timeout:
    description:
    - For a rolling reboot, the seconds to wait for SMB clients to
      disconnect from a node before rebooting it.
    - C(0) waits indefinitely.
    - When not set, nodes reboot regardless of connected SMB clients.
    type: int
  alert_timeout:
    description:
    - For a rolling reboot, the seconds after draining starts at which an
      alert is raised.
    - Must be less than I(drain_timeout).
    type: int

notes:
- The I(check_mode) is supported. It validates the request and makes no
  reboot call.
- A reboot is not idempotent; every confirmed run requests a reboot and
  returns C(changed=true).
- On OneFS 9.16 the rolling reboot is performed by the upgrade framework,
  which reboots one node per neighborhood at a time.
- The module returns once the reboot is requested. It does not wait for the
  nodes to come back.
- When the cluster runs in Root Lockdown Mode, connect as an administrator
  with the SystemAdmin role, because the root account is disabled.
- A node reboot requested through the node that the module is connected to
  can end the connection. Connect through a different node or the
  SmartConnect address.
'''

EXAMPLES = r'''
- name: Preview a rolling reboot of the cluster
  dellemc.powerscale.cluster_reboot:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    reboot_type: "rolling"
    confirm_reboot: true
  check_mode: true

- name: Rolling reboot, waiting up to 10 minutes for SMB clients per node
  dellemc.powerscale.cluster_reboot:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    reboot_type: "rolling"
    drain_timeout: 600
    alert_timeout: 300
    confirm_reboot: true

- name: Reboot node 2
  dellemc.powerscale.cluster_reboot:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    reboot_type: "node"
    node_lnn: 2
    confirm_reboot: true
'''

RETURN = r'''
changed:
    description: Whether a reboot was requested, or would be in check mode.
    returned: always
    type: bool
    sample: true

msg:
    description: What was done, or what would be done in check mode.
    returned: always
    type: str
    sample: "would perform rolling reboot"

reboot_type:
    description: The type of reboot.
    returned: always
    type: str
    sample: "rolling"

node_lnn:
    description: The node that was rebooted.
    returned: when I(reboot_type) is C(node)
    type: int
    sample: 2
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils, mpa_utils, mpa_handler

LOG = utils.get_logger('cluster_reboot')

NODES_PATH = '/platform/5/cluster/nodes'
NODE_REBOOT_PATH = NODES_PATH + '/%d/reboot'
ROLLING_REBOOT_PATH = '/platform/14/upgrade/cluster/rolling-reboot'
CONFIRM_ERROR = 'confirm_reboot must be true to perform a reboot'


class ClusterReboot(object):
    """Class with cluster reboot operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_cluster_reboot_parameters())

        self.module = AnsibleModule(
            argument_spec=self.module_params,
            supports_check_mode=True
        )
        self.require_confirmation()

        PREREQS_VALIDATE = utils.validate_module_pre_reqs(self.module.params)
        if PREREQS_VALIDATE \
                and not PREREQS_VALIDATE["all_packages_found"]:
            self.module.fail_json(
                msg=PREREQS_VALIDATE["error_message"])

        self.api_client = utils.get_powerscale_connection(self.module.params)
        self.isi_sdk = utils.get_powerscale_sdk()
        LOG.info('Got the isi_sdk instance for authorization on to PowerScale')

    def fail(self, msg, **kwargs):
        LOG.error(msg)
        self.module.fail_json(msg=msg, **kwargs)

    def require_confirmation(self):
        """Fail before any API call unless confirm_reboot is true."""
        if self.module.params['confirm_reboot'] is not True:
            self.fail(CONFIRM_ERROR)

    def validate(self):
        params = self.module.params
        if params['reboot_type'] == 'node':
            if params['node_lnn'] is None:
                self.fail('node_lnn is required when reboot_type is node')
            nodes = (mpa_utils.mpa_get(self.module, self.api_client,
                                       NODES_PATH) or {}).get('nodes') or []
            lnns = sorted(n.get('lnn') for n in nodes)
            if params['node_lnn'] not in lnns:
                self.fail('Node %s is not in the cluster. Valid node LNNs: %s'
                          % (params['node_lnn'],
                             ', '.join(str(n) for n in lnns)))
        elif params['alert_timeout'] is not None and \
                params['drain_timeout'] is not None and \
                params['alert_timeout'] >= params['drain_timeout']:
            self.fail('alert_timeout must be less than drain_timeout')

    def post(self, path, body, what):
        """POST a reboot through the shared MPA handler."""
        try:
            return mpa_handler.execute_with_mpa(
                self.module, self.api_client,
                lambda: mpa_utils.mpa_call(self.api_client, 'POST', path,
                                           body=body)) or {}
        except Exception as e:
            self.fail('%s failed: %s' % (what, utils.determine_error(e)))

    def reboot_node(self, lnn):
        what = 'Reboot of node %d' % lnn
        response = self.post(NODE_REBOOT_PATH % lnn, {}, what)
        errors = [e.get('message') or e.get('code') or str(e)
                  for e in response.get('errors') or []]
        if errors:
            self.fail('%s failed: %s' % (what, '; '.join(errors)))
        return '%s requested' % what

    def reboot_rolling(self):
        params = self.module.params
        body = {k: params[k] for k in ('drain_timeout', 'alert_timeout')
                if params[k] is not None}
        self.post(ROLLING_REBOOT_PATH, body, 'Rolling reboot')
        return 'Rolling reboot started'

    def perform_module_operation(self):
        """Perform the reboot operation"""
        self.require_confirmation()
        mpa_utils.check_onefs_version(self.module, self.api_client,
                                      self.isi_sdk)
        self.validate()
        params = self.module.params
        result = {'changed': True, 'reboot_type': params['reboot_type']}
        if params['reboot_type'] == 'node':
            result['node_lnn'] = params['node_lnn']
            if self.module.check_mode:
                result['msg'] = 'would reboot node %d' % params['node_lnn']
            else:
                result['msg'] = self.reboot_node(params['node_lnn'])
        elif self.module.check_mode:
            result['msg'] = 'would perform rolling reboot'
        else:
            result['msg'] = self.reboot_rolling()
        LOG.info(result['msg'])
        self.module.exit_json(**result)


def get_cluster_reboot_parameters():
    """Provide parameters required for the cluster reboot module"""
    return {
        'reboot_type': {'type': 'str', 'required': True,
                        'choices': ['node', 'rolling']},
        'node_lnn': {'type': 'int'},
        'confirm_reboot': {'type': 'bool', 'default': False},
        'drain_timeout': {'type': 'int'},
        'alert_timeout': {'type': 'int'}
    }


def main():
    """Create the module object and perform the action"""
    obj = ClusterReboot()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
