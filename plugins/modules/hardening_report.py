#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for creating a hardening report on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: hardening_report

version_added: '3.12.0'

short_description: Create a security hardening report on PowerScale
description:
- Create a new hardening report on a PowerScale cluster and wait until the
  cluster has generated it.
- OneFS creates a report only after a profile is applied or removed, and does
  not refresh it after a node reboots, so the report keeps showing the state
  from before the reboot. Use this module to read the current state, for
  example after the Root Lockdown reboot.
- Returns the new report and the nodes that still need a reboot.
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
  wait_timeout:
    description:
    - Seconds to wait for the cluster to generate the new report. A report
      counts as new when its newest rule-check time differs from the previous
      report, because the cluster clock can step back after a reboot.
    - The module fails when the report is not generated in this time.
    type: int
    default: 300

notes:
- The I(check_mode) is supported. Check mode creates no report and returns
  C(changed=true) with the existing report.
- Every run creates a report, so the module always reports C(changed=true).
- Creating a report is not a Multi-Party Authorization privileged action.
- The cluster must be reachable, so with a rolling reboot retry the task
  until the nodes are back.
'''

EXAMPLES = r'''
- name: Create a hardening report
  dellemc.powerscale.hardening_report:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"

- name: Create the root lockdown report until no node needs a reboot
  dellemc.powerscale.hardening_report:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    report_profile: "root-lockdown"
    wait_timeout: 120
  register: rlm_report
  until: rlm_report is succeeded and
         rlm_report.reboot_required_nodes | length == 0
  retries: 30
  delay: 30
'''

RETURN = r'''
changed:
    description: Whether or not a report was created.
    returned: always
    type: bool

reports:
    description:
    - The new hardening report, with cluster-wide and per-node rule results
      for each profile.
    - In check mode, the existing report, or C(null) when there is none.
    returned: always
    type: dict
    sample: {
        "profiles": [{"name": "root-lockdown", "applied": true,
                      "status": "Compliant", "cluster_wide": {},
                      "nodes": []}]
    }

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
    sample: [{"profile": "root-lockdown", "lnn": 2, "name": "Node 2",
              "status": "Not Compliant"}]
'''

import time

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils, mpa_utils
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    .hardening_utils import get_profiles, validate_profile, \
    is_license_error, reboot_nodes, report_time, REPORTS_PATH, \
    NO_LICENSE_MESSAGE

LOG = utils.get_logger('hardening_report')

POLL_SECONDS = 5


class HardeningReport(object):
    """Class with hardening report operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_hardening_report_parameters())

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

    def request(self, method):
        """Call the reports endpoint, failing with the cluster message."""
        try:
            return mpa_utils.mpa_call(
                self.api_client, method, REPORTS_PATH,
                body={} if method == 'POST' else None) or {}
        except Exception as e:
            if method == 'GET' and getattr(e, 'status', None) == 404:
                return {}
            msg = NO_LICENSE_MESSAGE if is_license_error(e) else \
                '%s %s failed with error: %s' % (
                    method, REPORTS_PATH, utils.determine_error(e))
            LOG.error(msg)
            self.module.fail_json(msg=msg)

    def get_report(self):
        return self.request('GET').get('report')

    def wait_for_new_report(self, before):
        """Return the report once it differs from the one before."""
        timeout = self.module.params['wait_timeout']
        deadline = time.time() + timeout
        while True:
            report = self.get_report()
            if report and report_time(report) != before:
                return report
            if time.time() >= deadline:
                msg = 'The new hardening report was not generated within ' \
                      '%s seconds' % timeout
                LOG.error(msg)
                self.module.fail_json(msg=msg)
            time.sleep(POLL_SECONDS)

    def perform_module_operation(self):
        """Perform the hardening report operation"""
        mpa_utils.check_onefs_version(self.module, self.api_client,
                                      self.isi_sdk)
        report_profile = self.module.params['report_profile']
        if report_profile:
            validate_profile(self.module, get_profiles(
                self.module, self.api_client), report_profile)
        before_report = self.get_report()
        if self.module.check_mode:
            report = before_report
        else:
            self.request('POST')
            report = self.wait_for_new_report(report_time(before_report))
            LOG.info('Created a new hardening report')
        if report and report_profile:
            report = dict(report, profiles=[
                p for p in report['profiles']
                if p.get('name') == report_profile])
        self.module.exit_json(
            changed=True, reports=report,
            reboot_required_nodes=reboot_nodes(report))


def get_hardening_report_parameters():
    """Provide parameters required for the hardening report module"""
    return {
        'report_profile': {'type': 'str'},
        'wait_timeout': {'type': 'int', 'default': 300}
    }


def main():
    """Create the module object and perform the action"""
    obj = HardeningReport()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
