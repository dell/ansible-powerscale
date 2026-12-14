#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2019-2024, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing snapshot schedules on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: snapshotschedule
version_added: '1.2.0'
short_description: Manage snapshot schedules on PowerScale
description:
- You can perform the following operations.
- Managing snapshot schedules on PowerScale.
- Create snapshot schedule.
- Modify snapshot schedule.
- Get details of snapshot schedule.
- Delete snapshot schedule.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Akash Shendge (@shenda1) <ansible.team@dell.com>

options:
  name:
    description:
    - The name of the snapshot schedule.
    type: str
    required: true
  path:
    description:
    - The path on which the snapshot will be taken. This path is relative
      to the base path of the Access Zone.
    - For 'System' access zone, the path is absolute.
    - This parameter is required at the time of creation.
    - Modification of the path is not allowed through the Ansible module.
    type: str
  access_zone:
    description:
    - The effective path where the snapshot is created will
      be determined by the base path of the Access Zone and the
      path provided by the user in the playbook.
    type: str
    default: System
  new_name:
    description:
    - The new name of the snapshot schedule.
    type: str
  desired_retention:
    description:
    - The number of hours/days for which snapshots created by this snapshot
      schedule should be retained.
    - If retention is not specified at the time of creation, then the
      snapshots created by the snapshot schedule will be retained forever.
    - Minimum retention duration is 2 hours.
    - For large durations (beyond days/weeks), PowerScale may round off the
      retention to a somewhat larger value to match a whole number of
      days/weeks.
    type: int
  retention_unit:
    description:
    - The retention unit for the snapshot created by this schedule.
    type: str
    choices: [hours, days]
    default: hours
  alias:
    description:
    - The alias will point to the latest snapshot created by the snapshot
      schedule.
    type: str
  pattern:
    description:
    - Pattern expanded with strftime to create snapshot names.
    - This parameter is required at the time of creation.
    type: str
  schedule:
    description:
    - The isidate compatible natural language description of the schedule.
    - It specifies the frequency of the schedule.
    - This parameter is required at the time of creation.
    type: str
  state:
    description:
    - Defines whether the snapshot schedule should exist or not.
    type: str
    required: true
    choices: [absent, present]
  mpa_wait_for_approval:
    description:
    - When Multi-Party Authorization (MPA) holds a delete, rename or
      modification of the schedule for approval, wait until the MPA request
      is approved and then retry the operation once.
    - When C(false), the module fails with the MPA request ID.
    - Rejection or cancellation of the request fails without a retry.
    type: bool
    default: false
    version_added: '3.12.0'
  mpa_wait_timeout:
    description:
    - Seconds to wait for MPA approval.
    type: int
    default: 600
    version_added: '3.12.0'
notes:
- With MPA enabled on OneFS 9.12 or later, deleting and modifying a snapshot
  schedule are privileged actions. OneFS holds them until a registered
  approver approves the MPA request; the module returns the request ID as
  I(mpa_request_id).
- With MPA off, the MPA options have no effect and no extra API call is
  made.
- Check mode makes no MPA call.
attributes:
  check_mode:
    description: Runs task to validate without performing action on the target machine.
    support: full
  diff_mode:
    description: Runs the task to report the changes made or to be made.
    support: full
'''

EXAMPLES = r'''
- name: Create snapshot schedule
  dellemc.powerscale.snapshotschedule:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    name: "{{name}}"
    access_zone: '{{access_zone}}'
    path: '<path>'
    alias: "{{alias1}}"
    desired_retention: "{{desired_retention1}}"
    pattern: "{{pattern1}}"
    schedule: "{{schedule1}}"
    state: "{{state_present}}"

- name: Get details of snapshot schedule
  dellemc.powerscale.snapshotschedule:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    name: "{{name}}"
    state: "{{state_present}}"

- name: Rename snapshot schedule
  dellemc.powerscale.snapshotschedule:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    name: "{{name}}"
    new_name: "{{new_name}}"
    state: "{{state_present}}"

- name: Modify alias of snapshot schedule
  dellemc.powerscale.snapshotschedule:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    name: "{{new_name}}"
    alias: "{{alias2}}"
    state: "{{state_present}}"

- name: Modify pattern of snapshot schedule
  dellemc.powerscale.snapshotschedule:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    name: "{{new_name}}"
    pattern: "{{pattern2}}"
    state: "{{state_present}}"

- name: Modify schedule of snapshot schedule
  dellemc.powerscale.snapshotschedule:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    name: "{{new_name}}"
    schedule: "{{schedule2}}"
    state: "{{state_present}}"

- name: Modify retention of snapshot schedule
  dellemc.powerscale.snapshotschedule:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    name: "{{new_name}}"
    desired_retention: 2
    retention_unit: "{{retention_unit_days}}"
    state: "{{state_present}}"

- name: Delete snapshot schedule
  dellemc.powerscale.snapshotschedule:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    name: "{{new_name}}"
    state: "{{state_absent}}"

- name: Delete snapshot schedule - Idempotency
  dellemc.powerscale.snapshotschedule:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    name: "{{new_name}}"
    state: "{{state_absent}}"
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool

snapshot_schedule_details:
    description: Details of the snapshot schedule including snapshot details.
    returned: When snapshot schedule exists
    type: complex
    contains:
        schedules:
            description: Details of snapshot schedule
            type: complex
            contains:
                duration:
                    description: Time in seconds added to creation time to construction
                                 expiration time
                    type: int
                id:
                    description: The system ID given to the schedule
                    type: int
                next_run:
                     description: Unix Epoch time of next snapshot to be created
                     type: int
                next_snapshot:
                     description: Formatted name of next snapshot to be created
                     type: str
        snapshot_list:
            description: List of snapshots taken by this schedule
            type: complex
            contains:
                snapshots:
                    description: Details of snapshot
                    type: complex
                    contains:
                        created:
                            description: The Unix Epoch time the snapshot was created
                            type: int
                        expires:
                            description: The Unix Epoch time the snapshot will expire and be
                                         eligible for automatic deletion.
                            type: int
                        id:
                            description: The system ID given to the snapshot.This is useful
                                         for tracking the status of delete pending snapshots
                            type: int
                        name:
                            description: The user or system supplied snapshot name.
                                         This will be null for snapshots pending delete
                            type: str
                        size:
                            description: The amount of storage in bytes used to store this snapshot
                            type: int
                total:
                    description: Total number of items available
                    type: int
    sample: {
        "schedules": [
            {
                "alias": null,
                "duration": 604800,
                "id": 1759,
                "name": "Atest",
                "next_run": 1687564800,
                "next_snapshot": "ScheduleName_duration_2023-06-24_00:00",
                "path": "/ifs",
                "pattern": "ScheduleName_duration_%Y-%m-%d_%H:%M",
                "schedule": "every 1 days at 12:00 AM"
            }
        ],
        "snapshot_list": {
            "resume": null,
            "snapshots": [],
            "total": 0
        }
    }
diff:
    description: The before/after state of the parameters that changed,
        returned when diff mode is enabled (C(--diff)). Secret (C(no_log))
        parameters, and any other sensitive values documented as excluded
        for this module, are never included.
    returned: When diff mode is active and a change is detected.
    type: dict
    contains:
        before:
            description: The state of the changed parameters before the
                operation (empty for a create).
            type: dict
        after:
            description: The state of the changed parameters after the
                operation, or the desired values under check mode (empty
                for a delete).
            type: dict
    sample: {
        "before": {},
        "after": {}
    }
'''

import re
from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import check_diff_utils
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import mpa_handler

LOG = utils.get_logger('snapshotschedule')


class SnapshotSchedule(object):

    """Class with snapshot schedule operations"""

    def __init__(self):
        """ Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_snapshotschedule_parameters())

        # initialize the Ansible module
        # Story-74631-part1 Phase 3 (ER FR-3.3): check mode enabled so
        # --check validates compliance without mutating the cluster.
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
        self.api_instance = utils.isi_sdk.SnapshotApi(self.api_client)
        self.zone_summary_api = utils.isi_sdk.ZonesSummaryApi(self.api_client)
        LOG.info('Got python SDK instance for provisioning on PowerScale')
        check_mode_msg = f'Check mode flag is {self.module.check_mode}'
        LOG.info(check_mode_msg)

    def get_details(self, name):
        """Get snapshot schedule details"""
        try:
            api_response = self.api_instance.get_snapshot_schedule(name).\
                to_dict()
            snapshot_list = self.api_instance.list_snapshot_snapshots(
                schedule=name).to_dict()
            api_response['snapshot_list'] = snapshot_list
            return api_response
        except utils.ApiException as e:
            if str(e.status) == "404":
                error_message = "Snapshot schedule {0} details are not found"\
                    .format(name)
                LOG.info(error_message)
                return None
            else:
                error_msg = self.determine_error(error_obj=e)
                error_message = 'Get details of snapshot schedule {0} ' \
                                'failed with error: {1}'.format(name,
                                                                error_msg)
                LOG.error(error_message)
                self.module.fail_json(msg=error_message)
        except Exception as e:
            error_message = 'Get details of snapshot schedule {0} failed ' \
                            'with error: {1}'.format(name, str(e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_zone_base_path(self, access_zone):
        """Returns the base path of the Access Zone."""
        try:
            zone_path = (self.zone_summary_api.
                         get_zones_summary_zone(access_zone)).to_dict()
            return zone_path['summary']['path']
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Unable to fetch base path of Access Zone {0} ' \
                            ',failed with error: {1}'.format(access_zone,
                                                             str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def validate_desired_retention(self, desired_retention):
        """Validates the specified desired retention"""
        if desired_retention <= 0:
            self.module.fail_json(msg="Please provide a valid integer "
                                      "as the desired retention.")

    def check_snapshot_schedule_modified(self, snapshot_schedule_details,
                                         alias, desired_retention,
                                         retention_unit, effective_path,
                                         pattern, schedule):
        """Determines whether the snapshot schedule needs to be modified"""
        modified = False
        snapshot_schedule_modify = {}

        if effective_path is not None and effective_path != \
                snapshot_schedule_details['schedules'][0]['path']:
            error_message = 'Modification of path of snapshot schedule is ' \
                            'not allowed through Ansible Module.'
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

        if alias is not None and alias != \
                snapshot_schedule_details['schedules'][0]['alias']:
            LOG.info("Alias Modification")
            snapshot_schedule_modify['alias'] = alias
            modified = True

        if pattern is not None and pattern != snapshot_schedule_details[
                'schedules'][0]['pattern']:
            LOG.info("Pattern Modification")
            snapshot_schedule_modify['pattern'] = pattern
            modified = True

        if schedule is not None and schedule != snapshot_schedule_details[
                'schedules'][0]['schedule']:
            LOG.info("Schedule Modification")
            snapshot_schedule_modify['schedule'] = schedule
            modified = True

        if desired_retention is not None:
            retention_in_sec = desired_retention * 24 * 60 * 60 if retention_unit == 'days' \
                else desired_retention * 60 * 60
            modified = self._check_retention_modified(
                retention_in_sec, snapshot_schedule_details, snapshot_schedule_modify) or modified
        return modified, snapshot_schedule_modify

    def _check_retention_modified(self, retention_in_sec, snapshot_schedule_details, snapshot_schedule_modify):
        """Check if retention needs modification. Returns True if modified."""
        current_duration = snapshot_schedule_details['schedules'][0]['duration']
        if retention_in_sec == current_duration:
            return False
        if retention_in_sec < 7200:
            self.module.fail_json(msg="The snapshot desired retention"
                                      " must be at least 2 hours")
        LOG.info("Retention Modification: new value=%s, old value=%s",
                 retention_in_sec, current_duration)
        snapshot_schedule_modify['duration'] = retention_in_sec
        return True

    def create_snapshot_schedule(self, name, alias, effective_path,
                                 desired_retention, retention_unit,
                                 pattern, schedule):
        """Create snapshot schedule"""

        if effective_path is None:
            self.module.fail_json(msg="Path is mandatory while creating "
                                      "snapshot schedule")

        if pattern is None:
            self.module.fail_json(msg="Pattern is mandatory while creating "
                                      "snapshot schedule")

        if schedule is None:
            self.module.fail_json(msg="Schedule is mandatory while creating "
                                      "snapshot schedule")

        duration = 0
        if desired_retention is not None:
            if retention_unit == 'hours':
                duration = desired_retention * 60 * 60
            else:
                duration = desired_retention * 24 * 60 * 60

            if duration < 7200:
                self.module.fail_json(msg="The snapshot desired retention "
                                          "must be at least 2 hours")

        try:
            snapshot_schedule_create_param = utils.isi_sdk.\
                SnapshotScheduleCreateParams(name=name, alias=alias,
                                             path=effective_path,
                                             duration=duration,
                                             pattern=pattern,
                                             schedule=schedule)
            # Story-74631-part1 Phase 3 (ER FR-3.3): the write call is
            # skipped in check mode so that --check never mutates the
            # cluster.
            if not self.module.check_mode:
                self.api_instance.create_snapshot_schedule(
                    snapshot_schedule_create_param)
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to create snapshot schedule: {0} for ' \
                            'path {1} with error: {2}'.format(
                                name, effective_path, error_msg)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def validate_new_name(self, new_name):
        """validate if the snapshot schedule with new_name already exists"""

        snapshot_schedules = self.get_details(new_name)

        if snapshot_schedules is not None:
            error_message = 'Snapshot schedule with name {0} already exists'.\
                format(new_name)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def rename_snapshot_schedule(self, snapshot_schedule_details, new_name):
        """Rename snapshot schedule"""

        try:
            snapshot_schedule_update_param = utils.isi_sdk.SnapshotSchedule(
                name=new_name)
            # Story-74631-part1 Phase 3 (ER FR-3.3): the write call is
            # skipped in check mode so that --check never mutates the
            # cluster.
            if not self.module.check_mode:
                mpa_handler.run_gated(
                    self.module, self.api_client,
                    lambda: self.api_instance.update_snapshot_schedule(
                        snapshot_schedule_update_param,
                        snapshot_schedule_details['schedules'][0]['name']))
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to rename snapshot schedule {0} with ' \
                            'error : {1}'.\
                format(snapshot_schedule_details['schedules'][0]['name'],
                       error_msg)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def modify_snapshot_schedule(self, name,
                                 snapshot_schedule_modification_details):
        """Modify snapshot schedule"""
        snapshot_schedule_update_param = self.isi_sdk.SnapshotSchedule()

        try:
            if 'alias' in snapshot_schedule_modification_details:
                snapshot_schedule_update_param.alias = \
                    snapshot_schedule_modification_details['alias']
            if 'pattern' in snapshot_schedule_modification_details:
                snapshot_schedule_update_param.pattern = \
                    snapshot_schedule_modification_details['pattern']
            if 'schedule' in snapshot_schedule_modification_details:
                snapshot_schedule_update_param.schedule = \
                    snapshot_schedule_modification_details['schedule']
            if 'duration' in snapshot_schedule_modification_details:
                snapshot_schedule_update_param.duration = \
                    snapshot_schedule_modification_details['duration']

            # Story-74631-part1 Phase 3 (ER FR-3.3): the write call is
            # skipped in check mode so that --check never mutates the
            # cluster.
            if not self.module.check_mode:
                mpa_handler.run_gated(
                    self.module, self.api_client,
                    lambda: self.api_instance.update_snapshot_schedule(
                        snapshot_schedule_update_param, name))
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to modify snapshot schedule {0} with ' \
                            'error : {1}'.format(name, error_msg)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def delete_snapshot_schedule(self, name):
        """Delete snapshot schedule

        Story-74631-part1 Phase 3 (ER FR-3.3): the write call is skipped in
        check mode so that --check never mutates the cluster.
        """
        try:
            if not self.module.check_mode:
                mpa_handler.run_gated(
                    self.module, self.api_client,
                    lambda: self.api_instance.delete_snapshot_schedule(name))
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to delete snapshot schedule: {0} with ' \
                            'error: {1}'.format(name, error_msg)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def determine_error(self, error_obj):
        """Determine the error message to return"""
        if isinstance(error_obj, utils.ApiException):
            error = re.sub("[\n \"]+", ' ', str(error_obj.body))
        else:
            error = error_obj
        return error

    def _get_effective_path(self, path, access_zone):
        """Calculate effective path based on access zone."""
        if not path:
            return None
        if access_zone.lower() == 'system':
            return path.rstrip("/")
        return self.get_zone_base_path(access_zone) + path.rstrip("/")

    def _handle_creation(self, name, alias, effective_path, desired_retention, retention_unit, pattern, schedule, result):
        """Handle snapshot schedule creation when state is present and schedule doesn't exist.

        Story-74631-part1 Phase 6 (ER FR-6, FR-7): diff is only populated
        when diff mode is requested, and excludes the no_log path field.
        """
        LOG.debug("Creating new snapshot schedule: %s for path: %s", name, effective_path)
        if self.module._diff:
            create_params = {k: v for k, v in {
                'name': name, 'alias': alias, 'pattern': pattern,
                'schedule': schedule, 'desired_retention': desired_retention,
                'retention_unit': retention_unit}.items() if v is not None}
            diff = check_diff_utils.compute_diff(
                {}, create_params,
                exclude_keys=check_diff_utils.no_log_keys(self.module_params))
            result['diff'] = diff
        result['changed'] = self.create_snapshot_schedule(
            name, alias, effective_path, desired_retention,
            retention_unit, pattern, schedule) or result['changed']

    def _handle_rename(self, name, new_name, snapshot_schedule_details, result):
        """Handle snapshot schedule renaming when new_name is provided.

        Story-74631-part1 Phase 6 (ER FR-6, FR-7): diff is only populated
        when diff mode is requested.
        """
        if len(new_name) == 0:
            self.module.fail_json(msg="Please provide valid string for new_name")

        if snapshot_schedule_details is None:
            self.module.fail_json(msg="Snapshot schedule not found.")

        if snapshot_schedule_details is not None and len(snapshot_schedule_details['schedules']) != 0:
            if new_name != snapshot_schedule_details['schedules'][0]['name']:
                self.validate_new_name(new_name)
                LOG.info("Renaming snapshot schedule %s to new name %s", name, new_name)
                if self.module._diff:
                    diff = check_diff_utils.compute_diff(
                        {'name': snapshot_schedule_details['schedules'][0]['name']},
                        {'name': new_name})
                    result['diff'] = diff
                result['changed'] = self.rename_snapshot_schedule(
                    snapshot_schedule_details, new_name) or result['changed']
                return new_name
        return name

    def _handle_modification(self, name, snapshot_schedule_modification_details, result,
                             snapshot_schedule_details=None):
        """Handle snapshot schedule modification when schedule is modified.

        Story-74631-part1 Phase 6 (ER FR-6, FR-7): diff is only populated
        when diff mode is requested, and contains only the keys that
        actually differ.
        """
        LOG.info("Modifying snapshot schedule %s", name)
        if self.module._diff:
            current = snapshot_schedule_details['schedules'][0] \
                if snapshot_schedule_details and snapshot_schedule_details.get('schedules') else {}
            before = {k: current.get(k) for k in snapshot_schedule_modification_details}
            diff = check_diff_utils.compute_diff(
                before, snapshot_schedule_modification_details,
                exclude_keys=check_diff_utils.no_log_keys(self.module_params))
            result['diff'] = diff
        result['changed'] = self.modify_snapshot_schedule(
            name, snapshot_schedule_modification_details) or result['changed']

    def _handle_deletion(self, name, result, snapshot_schedule_details=None):
        """Handle snapshot schedule deletion when state is absent and schedule exists.

        Story-74631-part1 Phase 6 (ER FR-6, FR-7): diff is only populated
        when diff mode is requested.
        """
        LOG.info("Deleting snapshot schedule %s", name)
        if self.module._diff:
            before_state = snapshot_schedule_details['schedules'][0] \
                if snapshot_schedule_details and isinstance(snapshot_schedule_details, dict) \
                and snapshot_schedule_details.get('schedules') else (snapshot_schedule_details or {})
            diff = check_diff_utils.compute_diff(
                before_state, {},
                exclude_keys=check_diff_utils.no_log_keys(self.module_params))
            result['diff'] = diff
        result['changed'] = self.delete_snapshot_schedule(name) or result['changed']

    def perform_module_operation(self):
        """
        Perform different actions on snapshot schedule module based on
        parameters chosen in playbook
        """
        name = self.module.params['name']
        state = self.module.params['state']
        access_zone = self.module.params['access_zone']
        path = self.module.params['path']
        new_name = self.module.params['new_name']
        pattern = self.module.params['pattern']
        schedule = self.module.params['schedule']
        desired_retention = self.module.params['desired_retention']
        retention_unit = self.module.params['retention_unit']
        alias = self.module.params['alias']

        result = dict(
            changed=False,
            snapshot_schedule_details=''
        )

        effective_path = self._get_effective_path(path, access_zone)

        if desired_retention:
            self.validate_desired_retention(desired_retention)

        snapshot_schedule_details = self.get_details(name)

        is_schedule_modified = False
        snapshot_schedule_modification_details = dict()

        if snapshot_schedule_details is not None:
            is_schedule_modified, snapshot_schedule_modification_details = \
                self.check_snapshot_schedule_modified(
                    snapshot_schedule_details, alias, desired_retention,
                    retention_unit, effective_path, pattern, schedule)

        if state == 'present' and not snapshot_schedule_details:
            self._handle_creation(name, alias, effective_path, desired_retention,
                                  retention_unit, pattern, schedule, result)

        if state == 'present' and new_name is not None:
            name = self._handle_rename(name, new_name, snapshot_schedule_details, result)

        if state == 'present' and is_schedule_modified:
            self._handle_modification(name, snapshot_schedule_modification_details, result,
                                      snapshot_schedule_details)

        if state == 'absent' and snapshot_schedule_details:
            self._handle_deletion(name, result, snapshot_schedule_details)

        snapshot_schedule_details = self.get_details(name)
        result['snapshot_schedule_details'] = snapshot_schedule_details
        self.module.exit_json(**result)


def get_snapshotschedule_parameters():
    """This method provide parameters required for the ansible snapshot
    schedule module on PowerScale"""
    return dict(
        name=dict(required=True, type='str'),
        access_zone=dict(type='str', default='System'),
        path=dict(type='str', no_log=True),
        new_name=dict(type='str'),
        pattern=dict(type='str'),
        schedule=dict(type='str'),
        desired_retention=dict(type='int'),
        retention_unit=dict(type='str', choices=['hours', 'days'],
                            default='hours'),
        alias=dict(required=False, type='str'),
        state={'required': True, 'type': 'str', 'choices': ['present', 'absent']},
        **mpa_handler.mpa_parameters()
    )


def main():
    """ Create PowerScale snapshot schedule object and perform action on it
        based on user input from playbook"""
    obj = SnapshotSchedule()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
