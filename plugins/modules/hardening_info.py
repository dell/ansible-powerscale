#!/usr/bin/python
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for retrieving hardening information on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: hardening_info

version_added: '4.0.0'

short_description: Get security hardening information on PowerScale
description:
- Retrieve the security hardening profiles, the hardening service state and
  the latest hardening report on a PowerScale cluster.
- Lists the nodes that the report shows as still needing a reboot.
- This module requires OneFS 9.14 or later.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Sankaranarayanan RM (@sankaranarayanan-rm)

options:
  report_profile:
    description:
    - Return the report and the reboot-required nodes for this profile only.
    - The profile is validated against the profiles on the cluster.
    type: str

notes:
- This is a read-only info module and does not make any changes.
- The I(check_mode) is supported.
- When no report exists, or the Hardening license is not installed,
  I(reports) is C(null) with a message in I(reports_message) and the module
  does not fail.
- Nodes needing a reboot are taken from the report node statuses that
  mention a reboot.
'''

EXAMPLES = r'''
- name: Get hardening profiles, state and reports
  dellemc.powerscale.hardening_info:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"

- name: Get the root lockdown report only
  dellemc.powerscale.hardening_info:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    report_profile: "root-lockdown"
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool

profiles:
    description: The hardening profiles on the cluster.
    returned: always
    type: list
    contains:
        name:
            description: The profile name.
            type: str
        description:
            description: The profile description.
            type: str
        applied:
            description: Whether the profile is applied.
            type: bool
    sample: [
        {"name": "root-lockdown", "applied": true,
         "description": "Enable security settings that disable the root account."},
        {"name": "STIG", "applied": false,
         "description": "Enable all STIG security settings"}
    ]

applied_profiles:
    description: The names of the applied profiles.
    returned: always
    type: list
    sample: ["root-lockdown"]

state:
    description: The hardening service state, C(Available), C(Unavailable)
      or C(Running).
    returned: always
    type: str
    sample: "Available"

reports:
    description:
    - The latest hardening report, with cluster-wide and per-node rule
      results for each profile.
    - C(null) when no report exists or the Hardening license is not
      installed.
    returned: always
    type: dict
    sample: {
        "status": "Applied",
        "profiles": [{"name": "root-lockdown", "applied": true,
                      "status": "Applied", "cluster_wide": {}, "nodes": []}]
    }

reports_message:
    description: Why I(reports) is C(null), otherwise C(null).
    returned: always
    type: str
    sample: "Hardening license is not installed"

reboot_required_nodes:
    description: The nodes that the report shows as still needing a reboot.
    returned: always
    type: list
    contains:
        profile:
            description: The profile the node status belongs to.
            type: str
        lnn:
            description: The logical node number.
            type: int
        name:
            description: The node name.
            type: str
        status:
            description: The node status in the report.
            type: str
    sample: [{"profile": "root-lockdown", "lnn": 2, "name": "node-2",
              "status": "Reboot Required"}]
'''

import json

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils, mpa_utils

LOG = utils.get_logger('hardening_info')

LIST_PATH = '/platform/16/hardening/list'
STATE_PATH = '/platform/16/hardening/state'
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


class HardeningInfo(object):
    """Class with hardening info operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_hardening_info_parameters())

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

    def get_reports(self):
        """Return (report, message); report is None when unavailable."""
        try:
            response = mpa_utils.mpa_call(self.api_client, 'GET',
                                          REPORTS_PATH)
        except Exception as e:
            if is_license_error(e):
                LOG.info(NO_LICENSE_MESSAGE)
                return None, NO_LICENSE_MESSAGE
            if getattr(e, 'status', None) == 404:
                return None, NO_REPORT_MESSAGE
            self.module.fail_json(msg='GET %s failed with error: %s'
                                  % (REPORTS_PATH, utils.determine_error(e)))
        report = (response or {}).get('report')
        if not report or not report.get('profiles'):
            return None, NO_REPORT_MESSAGE
        return report, None

    @staticmethod
    def reboot_nodes(report):
        nodes = []
        for profile in (report or {}).get('profiles') or []:
            for node in profile.get('nodes') or []:
                if 'reboot' in (node.get('status') or '').lower():
                    nodes.append(dict(profile=profile.get('name'),
                                      lnn=node.get('lnn'),
                                      name=node.get('name'),
                                      status=node.get('status')))
        return nodes

    def perform_module_operation(self):
        """Perform the hardening info operation"""
        mpa_utils.check_onefs_version(self.module, self.api_client,
                                      self.isi_sdk)
        report_profile = self.module.params['report_profile']
        profiles = get_profiles(self.module, self.api_client)
        if report_profile:
            validate_profile(self.module, profiles, report_profile)
        state = ((mpa_utils.mpa_get(self.module, self.api_client,
                                    STATE_PATH) or {}).get('state') or {}) \
            .get('state')
        report, message = self.get_reports()
        if report and report_profile:
            report = dict(report, profiles=[
                p for p in report['profiles']
                if p.get('name') == report_profile])
        self.module.exit_json(
            changed=False, profiles=profiles,
            applied_profiles=[p['name'] for p in profiles if p.get('applied')],
            state=state, reports=report, reports_message=message,
            reboot_required_nodes=self.reboot_nodes(report))


def get_hardening_info_parameters():
    """Provide parameters required for the hardening info module"""
    return dict(report_profile=dict(type='str'))


def main():
    """Create the module object and perform the action"""
    obj = HardeningInfo()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
