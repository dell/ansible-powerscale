#!/usr/bin/python
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2020-2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

""" Ansible module for managing Smart Quota on PowerScale"""
from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

DOCUMENTATION = r'''
---
module: smartquota

version_added: '1.2.0'

short_description: Manage Smart Quotas on PowerScale

description:
- Manages Smart Quotas on a PowerScale storage system. This includes
  getting details, modifying, creating and deleting Smart Quotas.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- P Srinivas Rao (@srinivas-rao5) <ansible.team@dell.com>
- Kritika Bhateja(@Kritika-Bhateja-03) <ansible.team.dell.com>)

options:
  path:
    description:
    - The path on which the quota will be imposed.
    - For system access zone, the path is absolute. For all other access
      zones, the path is a relative path from the base of the access zone.
    type: str
    required: true
  quota_type:
    description:
    - The type of quota which will be imposed on the path.
    type: str
    required: true
    choices: ['user', 'group', 'directory', 'default-user', 'default-group', 'default-directory']
  user_name:
    description:
    - The name of the user account for which
      quota operations will be performed.
    type: str
  group_name:
    description:
    - The name of the group for which quota operations will be performed.
    type: str
  access_zone:
    description:
    - This option mentions the zone in which the user/group exists.
    - For a non-system access zone, the path relative to the non-system
      Access Zone's base directory has to be given.
    - For a system access zone, the absolute path has to be given.
    type: str
    default: 'system'
  provider_type:
    description:
    - This option defines the type which is used to
      authenticate the user/group.
    - If the I(provider_type) is 'ads' then the domain name of the Active
      Directory Server has to be mentioned in the I(user_name).
      The format for the I(user_name) should be 'DOMAIN_NAME\user_name'
      or "DOMAIN_NAME\\user_name".
    - This option acts as a filter for all operations except creation.
    type: str
    default: 'local'
    choices: [ 'local', 'file', 'ldap', 'ads', 'nis']
  description:
    description:
    - A description of the quota.
    - Maximum length is 1024 characters.
    type: str
  labels:
    description:
    - A string of labels for the quota, comma-separated.
    - Maximum length is 1024 characters.
    type: str
  force:
    description:
    - Whether to force creation of a quota on the root of /ifs.
    type: bool
  quota:
    description:
    - Specifies Smart Quota parameters.
    type: dict
    suboptions:
      include_snapshots:
        description:
        - Whether to include the snapshots in the quota or not.
        type: bool
        default: False
      include_overheads:
        description:
        - Whether to include the data protection overheads
          in the quota or not.
        - If not passed during quota creation then quota will be created
          excluding the overheads.
        - This parameter is supported for SDK 8.1.1
        type: bool
      thresholds_on:
        description:
        - For SDK 9.0.0 the parameter I(include_overheads) is deprecated and
          I(thresholds_on) is used.
        type: str
        choices: [ 'app_logical_size', 'fs_logical_size', 'physical_size']
      advisory_limit_size:
        description:
        - The threshold value after which the advisory notification
          will be sent.
        type: float
      soft_limit_size:
        description:
        - Threshold value after which the soft limit exceeded notification
          will be sent and the I(soft_grace) period will start.
        - Write access will be restricted after the grace period expires.
        - Both I(soft_grace_period) and either I(soft_limit_size) or
          I(percent_soft) are required to modify soft threshold for the quota.
        - Mutually exclusive with I(percent_soft).
        type: float
      soft_grace_period:
        description:
        - Grace Period after the soft limit for quota is exceeded.
        - After the grace period, the write access to the quota will be
          restricted.
        - Required when I(soft_limit_size) or I(percent_soft) is set.
        type: int
      period_unit:
        description:
        - Unit of the time period for I(soft_grace_period).
        - For months the number of days is assumed to be 30 days.
        - This parameter is required only if the I(soft_grace_period),
          is specified.
        type: str
        choices: ['days', 'weeks', 'months']
      hard_limit_size:
        description:
        - Threshold value after which a hard limit exceeded
          notification will be sent.
        - Write access will be restricted after the hard limit is exceeded.
        type: float
      cap_unit:
        description:
        - Unit of storage for the hard, soft and advisory limits.
        - This parameter is required if any of the hard, soft or advisory
          limits is specified.
        type: str
        choices: ['GB', 'TB']
      percent_soft:
        description:
        - The soft threshold as a percentage of the hard limit.
        - Must be between 0.01 and 99.99.
        - Mutually exclusive with I(soft_limit_size).
        - Requires I(hard_limit_size) to be set.
        - Both I(soft_grace_period) and either I(soft_limit_size) or
          I(percent_soft) are required to modify soft threshold for the quota.
        type: float
      percent_advisory:
        description:
        - The advisory threshold as a percentage of the hard limit.
        - Must be between 0.01 and 99.99.
        - Mutually exclusive with I(advisory_limit_size).
        - Requires I(hard_limit_size) to be set.
        type: float
      container:
         description:
         - If C(true), SMB shares using the quota directory see
           the quota thresholds as share size.
         type: bool
         default: false
  quota_notification_rules:
    description:
    - List of notification rules to configure for the Smart Quota.
    - Each rule defines a I(condition) and I(threshold) at which it triggers,
      along with one or more actions.
    - Set to an empty list to delete all custom notification rules for the
      quota and revert it to the global default notification rules.
    - This parameter requires the quota to already exist, or to be created
      in the same task via I(quota).
    type: list
    elements: dict
    suboptions:
      id:
        description:
        - The system-assigned Id of an existing notification rule.
        - Required to update or delete a specific rule. Omit when creating
          a new rule.
        type: str
      condition:
        description:
        - The condition that triggers the notification rule.
        - This field cannot be changed after the rule is created; changing
          it will delete and recreate the rule.
        type: str
        choices: ['exceeded', 'denied', 'violated', 'expired']
      threshold:
        description:
        - The quota threshold that the rule monitors.
        - This field cannot be changed after the rule is created; changing
          it will delete and recreate the rule.
        type: str
        choices: ['hard', 'soft', 'advisory']
      action_alert:
        description:
        - Whether to send a cluster alert when the rule matches.
        type: bool
      action_email_owner:
        description:
        - Whether to email the quota domain owner when the rule matches.
        type: bool
      action_email_address:
        description:
        - List of email addresses to notify when the rule matches.
        type: list
        elements: str
      holdoff:
        description:
        - Time in seconds to wait before sending another notification after the
          rule has triggered.
        - Required for instant notification conditions (C(exceeded), C(denied)).
        - Mutually exclusive with I(schedule).
        type: int
      schedule:
        description:
        - The isidate compatible natural language description of the schedule
          on which recurring notifications are sent, for example
          C(every day at 2am) or C(every Sunday at 2am).
        - Required for ongoing notification conditions (C(violated), C(expired)).
        - Mutually exclusive with I(holdoff).
        type: str
      state:
        description:
        - Whether this specific notification rule should exist or not.
        - C(present) creates the rule if I(id) is not given, or updates it
          if I(id) matches an existing rule.
        - C(absent) deletes the rule identified by I(id).
        choices: ['absent', 'present']
        type: str
        default: 'present'
  state:
    description:
    - Define whether the Smart Quota should exist or not.
    - C(present) - indicates that the Smart Quota should exist on the system.
    - C(absent) - indicates that the Smart Quota should not exist on the
      system.
    choices: ['absent', 'present']
    type: str
    required: true

notes:
- To perform any operation, path, quota_type and state are
  mandatory parameters.
- There can be two quotas for each type per directory, one with snapshots
  included and one without snapshots included.
- Once the limits are assigned, then the quota cannot be converted to
  accounting. Only modification to the threshold limits is permitted.
- Running with C(--diff) returns C(diff.before)/C(diff.after) reflecting
  the I(quota_notification_rules) state immediately before and after the
  change. I(quota) threshold changes are not currently reflected in
  C(diff).
- I(quota_notification_rules) requires the target quota to already exist,
  or to be created in the same task via I(quota). If a quota is created
  in the same task and its notification rule(s) then fail to be created,
  the module fails with an error explicitly stating that the quota was
  created but its notification rules were not; the quota is not rolled
  back.
attributes:
  check_mode:
    description: Runs task to validate without performing action on the target machine.
    support: full
  diff_mode:
    description: Runs the task to report the changes made or to be made.
    support: full
'''
EXAMPLES = r'''
- name: Create a Quota for a User excluding snapshot
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "user"
    user_name: "{{user_name}}"
    access_zone: "sample-zone"
    provider_type: "local"
    quota:
      include_overheads: false
      advisory_limit_size: "{{advisory_limit_size}}"
      soft_limit_size: "{{soft_limit_size}}"
      soft_grace_period: "{{soft_grace_period}}"
      period_unit: "{{period_unit}}"
      hard_limit_size: "{{hard_limit_size}}"
      cap_unit: "{{cap_unit}}"
    state: "present"

- name: Create a Quota for a Directory for accounting includes snapshots
    and data protection overheads
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "directory"
    quota:
      include_snapshots: true
      include_overheads: true
    state: "present"

- name: Create default-user Quota for a Directory with snaps and overheads
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "default-user"
    quota:
      include_snapshots: true
      include_overheads: true
    state: "present"

- name: Get a Quota Details for a Group
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "group"
    group_name: "{{user_name}}"
    access_zone: "sample-zone"
    provider_type: "local"
    quota:
      include_snapshots: true
    state: "present"

- name: Update Quota for a User
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "user"
    user_name: "{{user_name}}"
    access_zone: "sample-zone"
    provider_type: "local"
    quota:
      include_snapshots: true
      include_overheads: true
      advisory_limit_size: "{{new_advisory_limit_size}}"
      hard_limit_size: "{{new_hard_limit_size}}"
      cap_unit: "{{cap_unit}}"
    state: "present"

- name: Modify Soft Limit and Grace period of default-user Quota
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "default-user"
    access_zone: "sample-zone"
    quota:
      include_snapshots: true
      include_overheads: true
      soft_limit_size: "{{soft_limit_size}}"
      cap_unit: "{{cap_unit}}"
      soft_grace_period: "{{soft_grace_period}}"
      period_unit: "{{period_unit}}"
    state: "present"

- name: Delete a Quota for a Directory
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "directory"
    quota:
      include_snapshots: true
    state: "absent"

- name: Delete Quota for a default-group
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "default-group"
    quota:
      include_snapshots: true
    state: "absent"

- name: Create a default-directory Quota with description and labels
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "default-directory"
    description: "Production data quota"
    labels: "prod,tier1"
    quota:
      thresholds_on: "fs_logical_size"
      hard_limit_size: 10
      cap_unit: "TB"
      include_snapshots: false
    state: "present"

- name: Create a Quota with percent-based thresholds and force
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "directory"
    force: true
    quota:
      thresholds_on: "fs_logical_size"
      hard_limit_size: 10
      cap_unit: "TB"
      percent_soft: 80.0
      percent_advisory: 50.0
      soft_grace_period: 14
      period_unit: "days"
      include_snapshots: false
    state: "present"

- name: Update description and labels on an existing Quota
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "directory"
    description: "Updated quota description"
    labels: "updated,labels"
    quota:
      include_snapshots: false
    state: "present"

- name: Create a notification rule for a Quota
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "directory"
    quota_notification_rules:
      - condition: "exceeded"
        threshold: "advisory"
        action_alert: true
    state: "present"

- name: Create a notification rule for the violated condition with a schedule
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "directory"
    quota_notification_rules:
      - condition: "violated"
        threshold: "advisory"
        schedule: "every day at 2am"
        action_email_address:
          - "admin@example.com"
    state: "present"

- name: Update a notification rule's actions by id
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "directory"
    quota_notification_rules:
      - id: "<notification_rule_id>"
        action_alert: false
        action_email_owner: true
    state: "present"

- name: Delete a specific notification rule by id
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "directory"
    quota_notification_rules:
      - id: "<notification_rule_id>"
        state: "absent"
    state: "present"

- name: Delete all notification rules for a Quota
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "directory"
    quota_notification_rules: []
    state: "present"

- name: Create a Quota and its notification rules in a single task
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "directory"
    quota:
      thresholds_on: "fs_logical_size"
      hard_limit_size: 10
      cap_unit: "TB"
      include_snapshots: false
    quota_notification_rules:
      - condition: "exceeded"
        threshold: "hard"
        action_alert: true
        action_email_owner: true
    state: "present"

- name: Preview a notification rule change with check_mode and diff
  dellemc.powerscale.smartquota:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    quota_type: "directory"
    quota_notification_rules:
      - condition: "exceeded"
        threshold: "advisory"
        action_alert: true
    state: "present"
  check_mode: true
  diff: true
'''
RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool
    sample: "true"

diff:
    description:
    - The before/after state of the parameters that changed when running in
      diff mode.
    - Covers quota notification rules (the original scope of this field),
      and, since Story-74631-part1 Phase 5, also quota create, threshold
      changes (hard/soft/advisory), enforcement flag changes, and delete.
    - Secret (C(no_log)) parameters, and any other sensitive values
      documented as excluded for this module, are never included.
    returned: When diff mode is enabled and a change is detected.
    type: dict
    contains:
        before:
            description: The state before the change. For a notification
                rules change this is a list of the rules before the change;
                for other changes this is a dict of the differing keys.
            type: raw
        after:
            description: The state after the change. For a notification
                rules change this is a list of the rules after the change;
                for other changes this is a dict of the differing keys.
            type: raw
    sample: {
        "before": [],
        "after": [
            {
                "action_alert": true,
                "action_email_address": null,
                "action_email_owner": false,
                "condition": "exceeded",
                "id": "id1",
                "threshold": "advisory"
            }
        ]
    }

quota_details:
    description: The quota details.
    type: complex
    returned: When Quota exists.
    contains:
        id:
            description: The ID of the Quota.
            type: str
            sample: "2nQKAAEAAAAAAAAAAAAAQIMCAAAAAAAA"
        enforced:
            description: Whether the limits are enforced on Quota or not.
            type: bool
            sample: true
        container:
            description: If C(true), SMB shares using the quota directory see the quota thresholds as share size.
            type: bool
            sample: true
        thresholds:
            description: Includes information about all the limits imposed on quota.
                         The limits are mentioned in bytes and I(soft_grace) is in seconds.
            type: dict
            sample: {
                    "advisory": 3221225472,
                    "advisory(GB)": "3.0",
                    "advisory_exceeded": false,
                    "advisory_last_exceeded": 0,
                    "hard": 6442450944,
                    "hard(GB)": "6.0",
                    "hard_exceeded": false,
                    "hard_last_exceeded": 0,
                    "soft": 5368709120,
                    "soft(GB)": "5.0",
                    "soft_exceeded": false,
                    "soft_grace": 3024000,
                    "soft_last_exceeded": 0
                }
        type:
            description: The type of Quota.
            type: str
            sample: "directory"
        usage:
            description: The Quota usage.
            type: dict
            sample: {
                    "inodes": 1,
                    "logical": 0,
                    "physical": 2048
                }
        notification_rules:
            description: The list of notification rules configured for the Quota.
            type: list
            elements: dict
            sample: [
                    {
                        "action_alert": true,
                        "action_email_address": null,
                        "action_email_owner": false,
                        "condition": "exceeded",
                        "id": "id1",
                        "threshold": "advisory"
                    }
                ]
    sample:
      {
        "container": true,
        "description": "",
        "efficiency_ratio": null,
        "enforced": false,
        "id": "iddd",
        "include_snapshots": false,
        "labels": "",
        "linked": false,
        "notifications": "default",
        "path": "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER",
        "persona": {
          "id": "UID:9355",
          "name": "test_user_12",
          "type": "user"
        },
        "ready": true,
        "reduction_ratio": null,
        "thresholds": {
          "advisory": null,
          "advisory_exceeded": false,
          "advisory_last_exceeded": null,
          "hard": null,
          "hard_exceeded": false,
          "hard_last_exceeded": null,
          "percent_advisory": null,
          "percent_soft": null,
          "soft": null,
          "soft_exceeded": false,
          "soft_grace": null,
          "soft_last_exceeded": null
        },
        "thresholds_on": "applogicalsize",
        "type": "user",
        "usage": {
          "applogical": 0,
          "applogical_ready": true,
          "fslogical": 0,
          "fslogical_ready": true,
          "fsphysical": 0,
          "fsphysical_ready": false,
          "inodes": 0,
          "inodes_ready": true,
          "physical": 0,
          "physical_data": 0,
          "physical_data_ready": true,
          "physical_protection": 0,
          "physical_protection_ready": true,
          "physical_ready": true,
          "shadow_refs": 0,
          "shadow_refs_ready": true
        }
      }
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils
# Story-74631-part1 Phase 5: shared diff utility extends smartquota.py
# diff coverage beyond notification-rules-only to create/threshold/
# enforcement/delete.
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import check_diff_utils
import re
import copy

LOG = utils.get_logger('smartquota')


class SmartQuota(object):
    """Class with Smart Quota operations"""

    def __init__(self):
        """ Define all parameters required by this module"""

        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_smartquota_parameters())
        mut_ex_args = [['group_name', 'user_name']]
        req_if_args = [
            ['quota_type', 'user', ['user_name']],
            ['quota_type', 'group', ['group_name']]
        ]

        # initialize the ansible module
        self.module = AnsibleModule(argument_spec=self.module_params,
                                    supports_check_mode=True,
                                    mutually_exclusive=mut_ex_args,
                                    required_if=req_if_args)

        # result is a dictionary that contains changed status and
        # smart quota details
        self.result = {"changed": False}
        # Tracks whether the quota itself was created during this
        # invocation (combined quota + notification-rules creation), so
        # that a subsequent notification-rule failure can report a clear,
        # specific error rather than a generic API failure message.
        self._quota_just_created = False
        PREREQS_VALIDATE = utils.validate_module_pre_reqs(self.module.params)
        if PREREQS_VALIDATE \
                and not PREREQS_VALIDATE["all_packages_found"]:
            self.module.fail_json(
                msg=PREREQS_VALIDATE["error_message"])

        self.api_client = utils.get_powerscale_connection(self.module.params)
        self.auth_api_instance = utils.isi_sdk.AuthApi(self.api_client)
        self.zone_summary_api = utils.isi_sdk.ZonesSummaryApi(
            self.api_client)
        self.quota_api_instance = utils.isi_sdk.QuotaApi(self.api_client)

        LOG.info('Got the isi_sdk instance for Smart Quota Operations')
        check_mode_msg = f'Check mode flag is {self.module.check_mode}'
        LOG.info(check_mode_msg)

    def get_zone_base_path(self, access_zone):
        """
        Get the base path of the Access Zone.
        :param access_zone: Name of the Access Zone.
        :return: Base Path of the Access Zone.
        """
        try:
            zone_path = (self.zone_summary_api.
                         get_zones_summary_zone(access_zone)).to_dict()
            zone_base_path = zone_path['summary']['path']
            LOG.debug("Successfully got zone_base_path for %s is %s",
                      access_zone, zone_base_path)
            return zone_base_path
        except Exception as e:
            error_message = 'Unable to fetch base path of Access Zone %s' \
                            ',failed with error: %s' \
                            % (access_zone, determine_error(e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    @staticmethod
    def _build_threshold_kwargs(quota_dict):
        """Build threshold kwargs from quota_dict."""
        if not quota_dict:
            return {}
        kwargs = {
            'advisory': quota_dict.get('advisory'),
            'hard': quota_dict.get('hard'),
            'soft': quota_dict.get('soft'),
            'soft_grace': quota_dict.get('soft_grace')
        }
        for pct_key in ('percent_soft', 'percent_advisory'):
            if quota_dict.get(pct_key) is not None:
                kwargs[pct_key] = quota_dict[pct_key]
        return kwargs

    @staticmethod
    def _get_quota_defaults(quota_dict, quota_type):
        """Get default values for enforced, include_snapshots, and container."""
        enforced = bool(quota_dict and (
            quota_dict.get('hard') or quota_dict.get('soft') or quota_dict.get('advisory')))
        include_snapshots = (quota_dict or {}).get('include_snapshots', False) or False
        container = False
        if quota_dict and quota_dict.get('container') is not None and quota_type == "directory":
            container = quota_dict['container']
        return enforced, include_snapshots, container

    def _merge_diff_into_result(self, partial_diff):
        """Merge a partial before/after diff dict into self.result['diff'].

        Story-74631-part1 Phase 5: additive merge so the quota diff
        (create/threshold/enforcement/delete) and the pre-existing
        notification-rules diff can coexist in one invocation.
        """
        if not partial_diff:
            return
        if not (partial_diff.get('before') or partial_diff.get('after')):
            return
        existing = self.result.get('diff') or {'before': {}, 'after': {}}
        before = dict(existing.get('before') or {})
        after = dict(existing.get('after') or {})
        before.update(partial_diff.get('before') or {})
        after.update(partial_diff.get('after') or {})
        self.result['diff'] = {'before': before, 'after': after}

    def _build_quota_create_diff(self, quota_dict):
        """Build the create diff: before={}, after={desired thresholds}."""
        if not getattr(self.module, '_diff', False):
            return None
        threshold_kwargs = self._build_threshold_kwargs(quota_dict)
        enforced = self._get_quota_defaults(quota_dict, None)[0]
        after = {
            'advisory_limit_bytes': threshold_kwargs.get('advisory'),
            'hard_limit_bytes': threshold_kwargs.get('hard'),
            'soft_limit_bytes': threshold_kwargs.get('soft'),
            'enforced': enforced,
        }
        return check_diff_utils.compute_diff({}, after)

    def _build_quota_update_diff(self, quota_dict, quota_details, enforce_limit):
        """Build the update diff: differing threshold/enforcement keys."""
        if not getattr(self.module, '_diff', False):
            return None
        current_thresholds = quota_details.get('thresholds') or {}
        before = {
            'advisory_limit_bytes': current_thresholds.get('advisory'),
            'hard_limit_bytes': current_thresholds.get('hard'),
            'soft_limit_bytes': current_thresholds.get('soft'),
            'enforced': quota_details.get('enforced'),
        }
        desired = quota_dict or {}
        after = {
            'advisory_limit_bytes': desired.get('advisory', before['advisory_limit_bytes']),
            'hard_limit_bytes': desired.get('hard', before['hard_limit_bytes']),
            'soft_limit_bytes': desired.get('soft', before['soft_limit_bytes']),
            'enforced': enforce_limit,
        }
        return check_diff_utils.compute_diff(before, after)

    def _build_quota_delete_diff(self, quota_details):
        """Build the delete diff: before={thresholds/enforced}, after={}."""
        if not getattr(self.module, '_diff', False):
            return None
        thresholds = (quota_details or {}).get('thresholds') or {}
        before = {
            'advisory_limit_bytes': thresholds.get('advisory'),
            'hard_limit_bytes': thresholds.get('hard'),
            'soft_limit_bytes': thresholds.get('soft'),
            'enforced': (quota_details or {}).get('enforced'),
        }
        return check_diff_utils.compute_diff(before, {})

    def create(self, path, quota_type, zone,
               quota_dict, persona=None):
        """
        Create a Smart Quota.
        :param path: The path for which quota has to be created.
        :param quota_type: The type of the quota.
        :param zone: The zone in which user/group exists.
        :param quota_dict: Threshold limits dictionary containing all limits.
        :param persona: User/Group object.
        :return: Quota Id.
        """
        threshold_kwargs = self._build_threshold_kwargs(quota_dict)
        threshold_obj = utils.isi_sdk.QuotaQuotaThresholds(**threshold_kwargs)
        enforced, include_snapshots, container = self._get_quota_defaults(quota_dict, quota_type)

        quota_create_params = {
            'include_snapshots': include_snapshots, 'path': path,
            'enforced': enforced,
            'persona': persona,
            'thresholds': threshold_obj,
            'container': container, 'type': quota_type
        }
        if quota_dict is not None and quota_dict.get("thresholds_on") is not None:
            quota_create_params["thresholds_on"] = quota_dict["thresholds_on"]

        for opt_key in ('description', 'labels', 'force'):
            opt_val = self.module.params.get(opt_key)
            if opt_val is not None:
                quota_create_params[opt_key] = opt_val

        quota_params_obj = utils.isi_sdk.QuotaQuotaCreateParams(**quota_create_params)
        # Story-74631-part1 Phase 5: quota create diff (before={},
        # after={desired thresholds}), computed before the (possibly
        # check-mode-skipped) create call.
        self._merge_diff_into_result(self._build_quota_create_diff(quota_dict))
        try:
            if not self.module.check_mode:
                api_response = self.quota_api_instance.create_quota_quota(
                    quota_quota=quota_params_obj, zone=zone)
                message = "Quota created, %s" % api_response
                LOG.info(message)
                return api_response
            return True
        except utils.ApiException as e:
            error_message = "Create quota for %s failed with %s" \
                            % (path, determine_error(e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def update(self, quota_dict, quota_id, enforced, path):
        """
        Update the attributes for a Smart Quota.
        :param quota_dict: Threshold limits dictionary containing all limits.
        :param quota_id: Id of the quota.
        :param enforced: Boolean value whether to enforce limits or not.
        :param path: The path for which quota has to be updated.
        :return: True if the operation is successful.
        """

        threshold_kwargs = {
            'advisory': quota_dict.get('advisory'),
            'hard': quota_dict.get('hard'),
            'soft': quota_dict.get('soft'),
            'soft_grace': quota_dict.get('soft_grace')
        }
        if quota_dict.get('percent_soft') is not None:
            threshold_kwargs['percent_soft'] = quota_dict['percent_soft']
        if quota_dict.get('percent_advisory') is not None:
            threshold_kwargs['percent_advisory'] = quota_dict['percent_advisory']
        threshold_obj = utils.isi_sdk.QuotaQuotaThresholds(**threshold_kwargs)

        get_quota_params = {'enforced': enforced,
                            'thresholds_on': quota_dict.get("thresholds_on"),
                            'thresholds': threshold_obj}

        description = self.module.params.get('description')
        if description is not None:
            get_quota_params['description'] = description
        labels = self.module.params.get('labels')
        if labels is not None:
            get_quota_params['labels'] = labels
        force = self.module.params.get('force')
        if force is not None:
            get_quota_params['force'] = force

        quota_params_obj = utils.isi_sdk.QuotaQuota(**get_quota_params)
        try:
            if not self.module.check_mode:
                self.quota_api_instance.update_quota_quota(
                    quota_quota=quota_params_obj, quota_quota_id=quota_id)
                msg = "Quota Updated successfully for path %s" % path
                LOG.debug(msg)
            return True
        except utils.ApiException as e:
            error_message = "Update quota for path %s failed with %s" \
                            % (path, determine_error(e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_sid(self, name, type, provider, zone):
        """
        Get the User/Group Account's SID in PowerScale.
        :param name: Name of the resource.
        :param type: Whether resource is of User or Group.
        :param provider: Authentication type for the resource.
        :param zone: Access Zone in which resource exists.
        :return: sid of the resource.
        """
        try:
            if type == 'user':
                api_response = self.auth_api_instance.get_auth_user(
                    auth_user_id='USER:' + name,
                    zone=zone, provider=provider)
                msg = "SID of the user: %s" % api_response.users[0].sid.id
                LOG.info(msg)
                return api_response.users[0].sid.id

            elif type == 'group':
                api_response = self.auth_api_instance.get_auth_group(
                    auth_group_id='GROUP:' + name, zone=zone,
                    provider=provider)
                msg = "SID of the group: %s" % api_response.groups[0].sid.id
                LOG.info(msg)
                return api_response.groups[0].sid.id

        except Exception as e:
            error_message = "Failed to get {0} details for " \
                            "AccessZone:{1} and Provider:{2} " \
                            "with error {3}" \
                .format(name, zone, provider, determine_error(e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_quota_details(self, include_snapshots,
                          zone, type, path, persona=None):
        """
         Get the details of the Smart Quota.
        :param include_snapshots: Whether to include snapshots or not.
        :param zone: Access Zone in which User/Group/Quota exists.
        :param type: The type of the quota.
        :param path: The path for which quota exists.
        :param persona: User/Group object.
        :return: if exists returns details of the Quota and Quota's Id,
         else returns None.
        """
        try:
            if type != 'user' and type != 'group':
                api_response = self.quota_api_instance.list_quota_quotas(
                    include_snapshots=include_snapshots, zone=zone,
                    type=type, path=path)
            else:
                api_response = self.quota_api_instance.list_quota_quotas(
                    include_snapshots=include_snapshots, zone=zone,
                    persona=persona, type=type, path=path)
            if api_response.quotas:
                quota_id = api_response.quotas[0].id
                quota = api_response.quotas[0].to_dict()
                msg = "Get Quota Details Successful. Quota Details: %s"\
                      % quota
                LOG.debug(msg)
                return quota, quota_id
            LOG.info("Get Quota Details Failed. Quota does not exist.")
            return None, None
        except Exception as e:
            error_str = determine_error(e)
            if 'AEC_NOT_FOUND' in error_str:
                LOG.info("Path %s not found, quota does not exist", path)
                return None, None
            error_message = "Get Quota Details for %s failed with %s" \
                            % (path, error_str)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    QUOTA_NOTIFICATIONS_PATH = '/platform/7/quota/quotas/{QuotaId}/notifications'
    QUOTA_NOTIFICATION_PATH = '/platform/7/quota/quotas/{QuotaId}/notifications/{NotificationId}'

    def _call_quota_notification_api(self, path, method, body=None, response_type=None):
        """
        Invoke the PowerScale quota notification-rules PAPI endpoints via the
        isi_sdk API client's generic call_api. The isilon-sdk Python bindings
        do not generate typed methods for these endpoints (only the global
        /platform/7/quota/settings/notifications endpoints are generated),
        even though the endpoints exist on the OneFS PAPI itself. This keeps
        all requests routed through the same authenticated SDK ApiClient
        used by every other generated method.
        :param path: The resource path with placeholders already substituted.
        :param method: The HTTP method, e.g. 'GET', 'POST', 'PUT', 'DELETE'.
        :param body: Optional JSON-serializable request body.
        :param response_type: 'object' to get a deserialized dict/list back,
            or None when no response body is expected.
        :return: The deserialized response, or None.
        """
        return self.quota_api_instance.api_client.call_api(
            path, method, {}, [], {}, body=body, post_params=[], files={},
            response_type=response_type, auth_settings=['basicAuth'],
            _return_http_data_only=True, _preload_content=True)

    def list_quota_notification_rules(self, quota_id):
        """
        List the notification rules configured for a quota.
        :param quota_id: The Id of the Quota.
        :return: List of notification rule dicts (empty list if none).
        """
        try:
            response = self._call_quota_notification_api(
                self.QUOTA_NOTIFICATIONS_PATH.format(QuotaId=quota_id),
                'GET', response_type='object')
            return (response or {}).get('notifications', []) or []
        except Exception as e:
            error_message = "List notification rules for quota %s failed with %s" \
                            % (quota_id, determine_error(e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def create_quota_notification_rule(self, quota_id, rule):
        """
        Create a notification rule for a quota.
        :param quota_id: The Id of the Quota.
        :param rule: dict with condition, threshold, and action fields.
        :return: The Id of the created rule, or True under check_mode.
        """
        body = {k: rule[k] for k in
                ('condition', 'threshold', 'action_alert',
                 'action_email_owner', 'action_email_address', 'holdoff',
                 'schedule')
                if rule.get(k) is not None}
        try:
            if not self.module.check_mode:
                response = self._call_quota_notification_api(
                    self.QUOTA_NOTIFICATIONS_PATH.format(QuotaId=quota_id),
                    'POST', body=body, response_type='object')
                msg = "Notification rule created for quota %s: %s" \
                    % (quota_id, response)
                LOG.info(msg)
                return (response or {}).get('id')
            return True
        except Exception as e:
            error_message = "Create notification rule for quota %s failed with %s" \
                            % (quota_id, determine_error(e))
            if self._quota_just_created:
                error_message = "Quota was created successfully, but %s" \
                                % (error_message[0].lower() + error_message[1:])
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def update_quota_notification_rule(self, quota_id, rule_id, rule):
        """
        Update a notification rule's action fields for a quota.
        Note: condition/threshold are immutable once a rule is created;
        the PAPI PUT endpoint only accepts action and schedule/holdoff fields.
        :param quota_id: The Id of the Quota.
        :param rule_id: The Id of the notification rule.
        :param rule: dict with action fields to update.
        :return: True if the operation is successful.
        """
        body = {k: rule[k] for k in
                ('action_alert', 'action_email_owner', 'action_email_address',
                 'holdoff', 'schedule')
                if rule.get(k) is not None}
        try:
            if not self.module.check_mode:
                self._call_quota_notification_api(
                    self.QUOTA_NOTIFICATION_PATH.format(
                        QuotaId=quota_id, NotificationId=rule_id),
                    'PUT', body=body)
                msg = "Notification rule %s updated for quota %s" \
                    % (rule_id, quota_id)
                LOG.info(msg)
            return True
        except Exception as e:
            error_message = "Update notification rule %s for quota %s failed with %s" \
                            % (rule_id, quota_id, determine_error(e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def delete_quota_notification_rule(self, quota_id, rule_id):
        """
        Delete a specific notification rule for a quota.
        :param quota_id: The Id of the Quota.
        :param rule_id: The Id of the notification rule.
        :return: True if the operation is successful.
        """
        try:
            if not self.module.check_mode:
                self._call_quota_notification_api(
                    self.QUOTA_NOTIFICATION_PATH.format(
                        QuotaId=quota_id, NotificationId=rule_id),
                    'DELETE')
                msg = "Notification rule %s deleted for quota %s" \
                    % (rule_id, quota_id)
                LOG.info(msg)
            return True
        except Exception as e:
            error_message = "Delete notification rule %s for quota %s failed with %s" \
                            % (rule_id, quota_id, determine_error(e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def delete_all_quota_notification_rules(self, quota_id):
        """
        Delete all notification rules for a quota, reverting it to the
        global default notification rules.
        :param quota_id: The Id of the Quota.
        :return: True if the operation is successful.
        """
        try:
            if not self.module.check_mode:
                self._call_quota_notification_api(
                    self.QUOTA_NOTIFICATIONS_PATH.format(QuotaId=quota_id),
                    'DELETE')
                msg = "All notification rules deleted for quota %s" % quota_id
                LOG.info(msg)
            return True
        except Exception as e:
            error_message = "Delete notification rules for quota %s failed with %s" \
                            % (quota_id, determine_error(e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    NOTIFICATION_ACTION_FIELDS = ('action_alert', 'action_email_owner', 'action_email_address', 'holdoff', 'schedule')
    NOTIFICATION_IMMUTABLE_FIELDS = ('condition', 'threshold')

    def _notification_rule_content_equal(self, desired, current):
        """
        Check whether a desired notification rule dict matches the current
        rule on all fields the caller actually specified.
        :param desired: The requested rule dict.
        :param current: The current rule dict as returned by the API.
        :return: True if there is no effective difference.
        """
        for field in self.NOTIFICATION_IMMUTABLE_FIELDS + self.NOTIFICATION_ACTION_FIELDS:
            if desired.get(field) is not None and desired.get(field) != current.get(field):
                return False
        return True

    def _reconcile_single_rule(self, quota_id, desired, current_by_id, after_rules):
        """Process a single desired notification rule.

        :return: tuple (changed, after_rules) with the updated state.
        """
        rule_id = desired.get('id')
        rule_state = desired.get('state') or 'present'
        current_rule = current_by_id.get(rule_id) if rule_id else None

        if rule_id and current_rule is None:
            self.module.fail_json(
                msg="Notification rule with id %s does not exist for "
                    "quota %s" % (rule_id, quota_id))

        if rule_state == 'absent':
            self.delete_quota_notification_rule(quota_id, rule_id)
            return True, [r for r in after_rules if r.get('id') != rule_id]

        if current_rule is None:
            new_id = self.create_quota_notification_rule(quota_id, desired)
            new_rule = dict(desired)
            new_rule['id'] = new_id if isinstance(new_id, str) else None
            after_rules.append(new_rule)
            return True, after_rules

        return self._reconcile_existing_rule(
            quota_id, rule_id, desired, current_rule, after_rules)

    def _reconcile_existing_rule(self, quota_id, rule_id, desired,
                                 current_rule, after_rules):
        """Reconcile a desired rule against an existing rule."""
        immutable_changed = any(
            desired.get(field) is not None and desired[field] != current_rule.get(field)
            for field in self.NOTIFICATION_IMMUTABLE_FIELDS)
        if immutable_changed:
            self.delete_quota_notification_rule(quota_id, rule_id)
            new_id = self.create_quota_notification_rule(quota_id, desired)
            after_rules = [r for r in after_rules if r.get('id') != rule_id]
            new_rule = dict(desired)
            new_rule['id'] = new_id if isinstance(new_id, str) else rule_id
            after_rules.append(new_rule)
            return True, after_rules
        if not self._notification_rule_content_equal(desired, current_rule):
            self.update_quota_notification_rule(quota_id, rule_id, desired)
            merged = dict(current_rule)
            merged.update({k: v for k, v in desired.items() if v is not None})
            after_rules = [merged if r.get('id') == rule_id else r for r in after_rules]
            return True, after_rules
        return False, after_rules

    def reconcile_quota_notification_rules(self, quota_id, desired_rules, diff_dict=None):
        """
        Reconcile the requested notification rules against the rules
        currently configured for a quota.
        :param quota_id: The Id of the Quota.
        :param desired_rules: The `quota_notification_rules` list from
            module params (may be an empty list to delete all rules).
        :param diff_dict: Optional dict to populate with 'before'/'after'
            notification-rule state, used to support C(diff) mode.
        :return: True if any create/update/delete action was performed.
        """
        current_rules = self.list_quota_notification_rules(quota_id)
        if diff_dict is not None:
            diff_dict['before'] = copy.deepcopy(current_rules)

        if not desired_rules:
            if current_rules:
                self.delete_all_quota_notification_rules(quota_id)
                if diff_dict is not None:
                    diff_dict['after'] = []
                return True
            if diff_dict is not None:
                diff_dict['after'] = copy.deepcopy(current_rules)
            return False

        current_by_id = {rule['id']: rule for rule in current_rules if rule.get('id')}
        after_rules = [dict(rule) for rule in current_rules]
        changed = False

        for desired in desired_rules:
            rule_changed, after_rules = self._reconcile_single_rule(
                quota_id, desired, current_by_id, after_rules)
            changed = changed or rule_changed

        if diff_dict is not None:
            diff_dict['after'] = after_rules
        return changed

    def delete(self, quota_id, path):
        """
        Delete the Smart Quota.
        :param quota_id: The Id of the Quota.
        :param path: The path for which quota exists.
        :return: True, if the delete operation is successful.
        """
        try:
            if not self.module.check_mode:
                self.quota_api_instance.delete_quota_quota(quota_id)
                msg = "Quota Deleted Successfully for Path %s" % path
                LOG.debug(msg)
            return True
        except Exception as e:
            error_message = "Delete quota for %s failed with %s" \
                            % (path, determine_error(e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def convert_quota_thresholds(self, quota):
        """
        Convert the threshold limits to appropriate units.
        :param quota: Threshold limits dictionary containing all limits.
        :return: Converted Threshold limits dictionary.
        """
        available_quota_args = quota.keys()

        # convert soft_grace_period
        if 'soft_grace_period' in available_quota_args and quota.get('soft_grace_period') is not None:
            if quota['soft_grace_period'] <= 0:
                self.module.fail_json(msg="soft_grace_period should be greater than 0")
            quota['soft_grace_period'] = period_to_seconds(quota['soft_grace_period'], quota['period_unit'])

        # convert size limits
        limit_params = ['advisory_limit_size', 'soft_limit_size',
                        'hard_limit_size']
        for limit in available_quota_args:
            if limit in limit_params and quota.get(limit) is not None:
                limit_size = round(utils.get_size_bytes(
                    quota[limit], quota['cap_unit']))
                if limit_size < 1073741824:
                    self.module.fail_json(msg="%s should be greater than or equal to 1GB" % limit)
                quota[limit] = limit_size

        quota['advisory'] = quota.pop('advisory_limit_size', None)
        quota['soft'] = quota.pop('soft_limit_size', None)
        quota['hard'] = quota.pop('hard_limit_size', None)
        quota['soft_grace'] = quota.pop('soft_grace_period', None)
        return quota

    def get_user_group_sid(self):
        """Getting sid based on quota_type"""
        quota_type = self.module.params['quota_type']
        user_name = self.module.params['user_name']
        group_name = self.module.params['group_name']
        provider_type = self.module.params['provider_type']
        access_zone = self.module.params['access_zone']
        sid = None
        # Get the sid(security identifier) for User
        if quota_type == "user":
            sid = self.get_sid(user_name, quota_type, provider_type,
                               access_zone)
            return sid
        # Get the sid(security identifier) for Group
        if quota_type == "group":
            sid = self.get_sid(group_name, quota_type, provider_type,
                               access_zone)
            return sid
        return sid

    def effective_path(self, access_zone, path):
        """Get the effective path any access zone"""
        if access_zone is not None and access_zone.lower() == "system":
            if path is not None and not path.startswith('/'):
                err_msg = "Invalid path {0}, Path must start " \
                          "with '/'".format(path)
                LOG.error(err_msg)
                self.module.fail_json(msg=err_msg)
        elif access_zone is not None and access_zone.lower() != "system":
            if path is not None and not path.startswith('/'):
                path = "/{0}".format(path)
            path = self.get_zone_base_path(access_zone) + path
        return path

    def _validate_string_length(self, param_name, max_len):
        """Check a string param does not exceed max_len."""
        try:
            value = self.module.params.get(param_name)
            if value is not None and len(value) > max_len:
                self.module.fail_json(
                    msg="%s exceeds maximum length of %d characters"
                    % (param_name, max_len))
        except (TypeError, AttributeError) as e:
            LOG.error("Validation error for %s: %s", param_name, str(e))
            self.module.fail_json(msg="Invalid %s parameter" % param_name)

    def _validate_percent_field(self, quota, field_name):
        """Check a percent threshold is in range and has hard_limit_size."""
        try:
            value = quota.get(field_name)
            if value is not None:
                if value < 0.01 or value > 99.99:
                    self.module.fail_json(
                        msg="%s must be between 0.01 and 99.99" % field_name)
                if not quota.get('hard_limit_size'):
                    self.module.fail_json(
                        msg="%s requires hard_limit_size to be set" % field_name)
        except (TypeError, AttributeError) as e:
            LOG.error("Validation error for %s: %s", field_name, str(e))
            self.module.fail_json(msg="Invalid %s parameter" % field_name)

    def validate_new_params(self):
        """Validate description, labels, and percent thresholds."""
        self._validate_string_length('description', 1024)
        self._validate_string_length('labels', 1024)
        quota = self.module.params.get('quota')
        if quota:
            self._validate_percent_field(quota, 'percent_soft')
            self._validate_percent_field(quota, 'percent_advisory')
            has_soft = quota.get('soft_limit_size') or quota.get('percent_soft')
            if has_soft and not quota.get('soft_grace_period'):
                self.module.fail_json(
                    msg="soft_grace_period is required when "
                        "soft_limit_size or percent_soft is set")

    def validate_zone_path_params(self):
        """Validate path and access zone parameters"""
        param_list = ['access_zone', 'path']
        for param in param_list:
            if self.module.params[param] is not None and \
                    (self.module.params[param].count(" ") > 0 or
                     len(self.module.params[param].strip()) == 0):
                self.module.fail_json(msg="Invalid %s provided. Provide "
                                          "valid %s." % (param, param))

    def validate_quota_cap_unit(self, quota=None):
        """Checking whether quota limits and cap_unit provided properly"""
        if quota:
            if (quota['advisory'] or quota['soft'] or quota['hard']) and \
                    not quota['cap_unit']:
                self.module.fail_json(msg="advisory/soft/hard limit provided, "
                                          "cap_unit not provided")
            elif quota['cap_unit'] and \
                    not (quota['advisory'] or quota['soft'] or quota['hard']):
                self.module.fail_json(msg="cap_unit provided, advisory/soft/"
                                          "hard limit not provided")

    def _handle_quota_update(self, quota, quota_details, quota_id, path):
        """Check if quota needs updating and apply. Returns True if changed."""
        modify_flag = False
        if quota:
            modify_flag = to_modify_quota(
                quota, quota_details["thresholds"], quota_details["thresholds_on"])

        for field in ('description', 'labels'):
            val = self.module.params.get(field)
            if val is not None and val != quota_details.get(field):
                modify_flag = True

        if not modify_flag:
            return False

        enforce_limit = bool(
            quota_details["enforced"] or
            (quota and (quota.get('advisory') or quota.get('hard') or quota.get('soft'))))

        LOG.info("Updating the Quota")
        # Story-74631-part1 Phase 5: quota update diff (differing
        # threshold/enforcement keys only), computed before the
        # (possibly check-mode-skipped) update call.
        self._merge_diff_into_result(
            self._build_quota_update_diff(quota, quota_details, enforce_limit))
        if quota is None:
            quota = {'advisory': None, 'hard': None, 'soft': None,
                     'soft_grace': None, 'thresholds_on': None}
        return self.update(quota, quota_id, enforce_limit, path)

    def _prepare_quota_parameters(self):
        """Prepare and validate quota parameters."""
        quota_type = self.module.params['quota_type']
        user_name = self.module.params['user_name']
        group_name = self.module.params['group_name']
        state = self.module.params['state']
        access_zone = self.module.params['access_zone']
        path = self.module.params['path']

        self.validate_zone_path_params()
        self.validate_new_params()

        quota = copy.deepcopy(self.module.params['quota'])
        if quota:
            self.convert_quota_thresholds(quota)
            include_snapshots = quota.get('include_snapshots')
        else:
            include_snapshots = False
        message = "Quota Dictionary after conversion:  %s" % str(quota)
        LOG.debug(message)

        VALIDATE_THRESHOLD = utils.validate_threshold_overhead_parameter(quota)
        if VALIDATE_THRESHOLD and not VALIDATE_THRESHOLD["param_is_valid"]:
            self.module.fail_json(msg=VALIDATE_THRESHOLD["error_message"])

        complete_path = self.effective_path(access_zone=access_zone, path=path)
        sid = self.get_user_group_sid()

        return quota_type, user_name, group_name, state, access_zone, complete_path, sid, quota, include_snapshots

    def _validate_quota_type_params(self, quota_type, user_name, group_name):
        """Validate that quota_type matches provided user/group parameters."""
        if quota_type != 'user' and quota_type != 'group':
            provider_type = None
            if user_name or group_name or provider_type:
                self.module.fail_json(
                    msg="quota_type is not user/group given,"
                        " user_name/group_name/provider_type not required.")

    def _handle_quota_creation(self, quota_type, access_zone, complete_path, sid, quota):
        """Handle quota creation when state is present and quota doesn't exist."""
        LOG.info("Create a Quota")
        persona_obj = None
        if quota_type == "user" or quota_type == "group":
            persona_obj = utils.isi_sdk.AuthAccessAccessItemFileGroup(id=sid)
        self.create(complete_path, quota_type, access_zone, quota, persona_obj)
        if not self.module.check_mode:
            self._quota_just_created = True
        return True

    def _handle_quota_deletion(self, quota_id, complete_path, quota_details=None):
        """Handle quota deletion when state is absent and quota exists."""
        LOG.info("Delete Quota")
        # Story-74631-part1 Phase 5: quota delete diff (before={current
        # thresholds/enforced}, after={}), computed before the (possibly
        # check-mode-skipped) delete call.
        self._merge_diff_into_result(self._build_quota_delete_diff(quota_details))
        return self.delete(quota_id, complete_path)

    def _process_final_quota_details(self, quota_type, user_name, group_name,
                                     include_snapshots, access_zone,
                                     complete_path, sid):
        """Get and process final quota details for response."""
        quota_details, quota_id = self.get_quota_details(
            include_snapshots, access_zone, quota_type, complete_path, sid)
        if (quota_type == "user" or quota_type == "group") and quota_details:
            quota_details['persona']['type'] = quota_type
            quota_details['persona']['name'] = user_name if user_name else group_name
        if quota_details and quota_id:
            quota_details['notification_rules'] = self.list_quota_notification_rules(quota_id)
        quota_details = add_limits_with_unit(quota_details)
        return quota_details

    def _validate_notification_rules(self, notification_rules):
        """
        Validate quota_notification_rules parameters before any create,
        update, or delete API call is attempted.
        :param notification_rules: The `quota_notification_rules` list
            from module params, or None if the parameter was not supplied.
        """
        if not notification_rules:
            return
        for index, rule in enumerate(notification_rules):
            rule_state = rule.get('state') or 'present'
            if rule_state == 'absent':
                continue
            if not any(rule.get(field) is not None
                       for field in self.NOTIFICATION_ACTION_FIELDS):
                self.module.fail_json(
                    msg="quota_notification_rules[%d] requires at least one "
                        "of action_alert, action_email_owner, or "
                        "action_email_address to be set" % index)

    def _handle_notification_rules(self, state, quota_id, include_snapshots,
                                   access_zone, quota_type, complete_path, sid, diff_dict=None):
        """
        Reconcile quota_notification_rules, if supplied, once the target
        quota's Id is known. For a quota created in this same invocation,
        the Id is only known after a real (non-check_mode) creation, so
        reconciliation for a brand-new quota is skipped under check_mode.
        :return: True if any notification rule change was made.
        """
        notification_rules = self.module.params.get('quota_notification_rules')
        if state != "present" or notification_rules is None:
            return False

        target_quota_id = quota_id
        if not target_quota_id and not self.module.check_mode:
            target_quota_id = self.get_quota_details(
                include_snapshots=include_snapshots, zone=access_zone,
                type=quota_type, path=complete_path, persona=sid)[1]

        if not target_quota_id:
            return False
        if diff_dict is not None:
            return self.reconcile_quota_notification_rules(
                target_quota_id, notification_rules, diff_dict=diff_dict)
        return self.reconcile_quota_notification_rules(target_quota_id, notification_rules)

    def perform_module_operation(self):
        """
        Perform different actions on Smart Quota module based on parameters
        chosen in playbook
        """
        self._validate_notification_rules(
            self.module.params.get('quota_notification_rules'))

        quota_type, user_name, group_name, state, access_zone, complete_path, sid, quota, include_snapshots = \
            self._prepare_quota_parameters()

        self._validate_quota_type_params(quota_type, user_name, group_name)
        self.validate_quota_cap_unit(quota=quota)

        quota_details, quota_id = self.get_quota_details(
            include_snapshots=include_snapshots, zone=access_zone,
            type=quota_type, path=complete_path, persona=sid)

        changed = False

        # Create a Quota
        if state == "present" and not quota_details:
            changed = self._handle_quota_creation(quota_type, access_zone, complete_path, sid, quota)

        # Update a Quota
        if state == "present" and quota_details:
            changed = self._handle_quota_update(quota, quota_details, quota_id, complete_path) or changed

        # Delete Quota
        if state == "absent" and quota_details:
            changed = self._handle_quota_deletion(quota_id, complete_path, quota_details)

        # Reconcile notification rules, if requested
        notification_diff = {} if self.module._diff else None
        changed = self._handle_notification_rules(
            state, quota_id, include_snapshots, access_zone,
            quota_type, complete_path, sid, diff_dict=notification_diff
        ) or changed

        quota_details = self._process_final_quota_details(
            quota_type, user_name, group_name, include_snapshots,
            access_zone, complete_path, sid
        )

        self.result["changed"] = changed
        self.result["quota_details"] = quota_details
        # Story-74631-part1 Phase 5: the notification-rules diff keeps its
        # pre-existing list-shaped before/after (regression, verbatim) and
        # takes precedence at the top level. The quota create/threshold/
        # enforcement/delete diff recorded above via _merge_diff_into_result
        # is additive among itself, but -- same as before this phase --
        # a notification-rules change in the same invocation still wins at
        # the top level, since the two diffs have incompatible shapes
        # (dict-of-keys vs. list-of-rules).
        if self.module._diff and notification_diff:
            self.result["diff"] = notification_diff
        self.module.exit_json(**self.result)


def add_limits_with_unit(quota_details):
    """
    Adds limits to the quota details with units.
    :param quota_details: details of the Quota
    :return: updated quota details if quota details exists else None
    """
    if quota_details is None:
        return None
    limit_list = ['hard', 'soft', 'advisory']
    for limit in limit_list:
        if quota_details['thresholds'][limit]:
            size_with_unit = utils.convert_size_with_unit(
                quota_details['thresholds'][limit]).split(" ")
            new_limit = limit + "(" + size_with_unit[1] + ")"
            quota_details['thresholds'][new_limit] = size_with_unit[0]
    return quota_details


def to_modify_quota(input_quota, array_quota, array_include_overhead):
    """

    :param input_quota: Threshold limits dictionary passed by the user.
    :param array_quota: Threshold limits dictionary got from the PowerScale Array
    :param array_include_overhead: Whether Quota Include Overheads or not.
    :return: True if the quota is to be modified else returns False.
    """
    if input_quota["thresholds_on"] is not None \
            and input_quota["thresholds_on"] != array_include_overhead:
        return True
    for limit in input_quota:
        if limit in array_quota and input_quota[limit] is not None and\
                input_quota[limit] != array_quota[limit]:
            return True
    return False


def determine_error(error_obj):
    """Determine the error message to return"""
    if isinstance(error_obj, utils.ApiException):
        error = re.sub("[\n \"]+", ' ', str(error_obj.body))
    else:
        error = str(error_obj)
    return error


def period_to_seconds(period, period_unit):
    """ Convert the given period to seconds"""
    if period_unit == 'days':
        return period * 86400
    if period_unit == 'weeks':
        return period * 7 * 86400
    if period_unit == 'months':
        return period * 30 * 86400


def make_threshold_obj(advisory, soft, soft_grace, hard):
    """Make threshold object for quota"""
    thresholds = utils.isi_sdk.QuotaQuotaThresholds(
        advisory=advisory, hard=hard, soft=soft, soft_grace=soft_grace)
    return thresholds


def get_smartquota_parameters():
    """This method provides parameters required for the ansible Smart Quota
    module on PowerScale"""
    return {
        'path': {'required': True, 'type': 'str', 'no_log': True},
        'user_name': {'type': 'str'},
        'group_name': {'type': 'str'},
        'access_zone': {'type': 'str', 'default': 'system'},
        'provider_type': {'type': 'str', 'default': 'local',
                          'choices': ['local', 'file', 'ldap', 'ads', 'nis']},
        'quota_type': {'required': True, 'type': 'str',
                       'choices': ['user', 'group', 'directory',
                                   'default-user', 'default-group',
                                   'default-directory']},
        'description': {'type': 'str'},
        'labels': {'type': 'str'},
        'force': {'type': 'bool'},
        'quota': {'type': 'dict',
                  'options': {
                      'include_snapshots': {'type': 'bool', 'default': False},
                      'container': {'type': 'bool', 'default': False},
                      'include_overheads': {'type': 'bool'},
                      'thresholds_on': {'type': 'str',
                                        'choices': ['app_logical_size',
                                                    'fs_logical_size',
                                                    'physical_size']},
                      'advisory_limit_size': {'type': 'float'},
                      'soft_limit_size': {'type': 'float'},
                      'hard_limit_size': {'type': 'float'},
                      'soft_grace_period': {'type': 'int'},
                      'period_unit': {'type': 'str',
                                      'choices': ['days', 'weeks', 'months']},
                      'cap_unit': {'type': 'str', 'choices': ['GB', 'TB']},
                      'percent_soft': {'type': 'float'},
                      'percent_advisory': {'type': 'float'}},
                  'required_together': [['soft_grace_period', 'period_unit']],
                  'mutually_exclusive': [['soft_limit_size', 'percent_soft'],
                                         ['advisory_limit_size', 'percent_advisory']]},
        'quota_notification_rules': {
            'type': 'list', 'elements': 'dict',
            'options': {
                'id': {'type': 'str'},
                'condition': {'type': 'str',
                              'choices': ['exceeded', 'denied', 'violated', 'expired']},
                'threshold': {'type': 'str',
                              'choices': ['hard', 'soft', 'advisory']},
                'action_alert': {'type': 'bool'},
                'action_email_owner': {'type': 'bool'},
                'action_email_address': {'type': 'list', 'elements': 'str'},
                'holdoff': {'type': 'int'},
                'schedule': {'type': 'str'},
                'state': {'type': 'str', 'choices': ['present', 'absent'], 'default': 'present'},
            },
            'mutually_exclusive': [['holdoff', 'schedule']],
        },
        'state': {'required': True, 'type': 'str', 'choices': ['present', 'absent']},
    }


def main():
    """ Create PowerScale Smart Quota object and perform actions on it
        based on user input from playbook"""
    obj = SmartQuota()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
