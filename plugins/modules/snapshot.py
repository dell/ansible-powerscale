#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2019-2025, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

""" Ansible module for managing snapshots on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: snapshot
version_added: '1.2.0'
short_description: Manage snapshots on PowerScale
description:
- You can perform the following operations.
- Managing snapshots on PowerScale.
- Create a filesystem snapshot.
- Modify a filesystem snapshot.
- Get details of a filesystem snapshot.
- Delete a filesystem snapshot.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Prashant Rakheja (@prashant-dell) <ansible.team@dell.com>

options:
  snapshot_name:
    description:
    - The name of the snapshot.
    required: true
    type: str
  path:
    description:
    - Specifies the filesystem path. It is the absolute path for System access zone
      and it is relative if using non-System access zone. For example, if your access
      zone is 'Ansible' and it has a base path '/ifs/ansible' and the path
      specified is '/user1', then the effective path would be
      '/ifs/ansible/user1'.
      If your access zone is System, and you have 'directory1' in the access
      zone, the path provided should be '/ifs/directory1'.
    type: str
  access_zone:
    description:
    - The effective path where the Snapshot is created will
      be determined by the base path of the Access Zone and the
      path provided by the user in the playbook.
    type: str
    default: 'System'
  new_snapshot_name:
    description:
    - The new name of the snapshot.
    type: str
  expiration_timestamp:
    description:
    - The timestamp on which the snapshot will expire (UTC format).
    - Either this or desired retention can be specified, but not both.
    type: str
  desired_retention:
    description:
    - The number of days for which the snapshot can be retained.
    - Either this or expiration timestamp can be specified, but not both.
    type: str
  retention_unit:
    description:
    - The retention unit for the snapshot.
    - The default value is hours.
    choices: [hours, days]
    type: str
  alias:
    description:
    - The alias for the snapshot.
    type: str
  state:
    description:
    - Defines whether the snapshot should exist or not.
    required: true
    choices: [absent, present]
    type: str
  mpa_wait_for_approval:
    description:
    - When Multi-Party Authorization (MPA) holds a delete, rename or
      expiry change for approval, wait until the MPA request is approved
      and then retry the operation once.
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
- With MPA enabled on OneFS 9.12 or later, deleting a snapshot before its
  expiry date, reducing its expiry and renaming it to a reserved name are
  privileged actions. OneFS holds them until a registered approver approves
  the MPA request; the module returns the request ID as I(mpa_request_id).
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
- name: Create a filesystem snapshot on PowerScale
  dellemc.powerscale.snapshot:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    access_zone: "{{access_zone}}"
    snapshot_name: "{{snapshot_name}}"
    desired_retention: "{{desired_retention}}"
    retention_unit: "{{retention_unit_days}}"
    alias: "{{ansible_snap_alias}}"
    state: "{{present}}"

- name: Get details of a filesystem snapshot
  dellemc.powerscale.snapshot:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    snapshot_name: "{{snapshot_name}}"
    state: "{{present}}"

- name: Modify filesystem snapshot desired retention
  dellemc.powerscale.snapshot:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    snapshot_name: "{{snapshot_name}}"
    desired_retention: "{{desired_retention_new}}"
    retention_unit: "{{retention_unit_days}}"
    state: "{{present}}"

- name: Modify filesystem snapshot expiration timestamp
  dellemc.powerscale.snapshot:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    snapshot_name: "{{snapshot_name}}"
    expiration_timestamp: "{{expiration_timestamp_new}}"
    state: "{{present}}"

- name: Modify filesystem snapshot alias
  dellemc.powerscale.snapshot:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    snapshot_name: "{{snapshot_name}}"
    alias: "{{ansible_snap_alias_new}}"
    state: "{{present}}"

- name: Delete snapshot alias
  dellemc.powerscale.snapshot:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    snapshot_name: "{{snapshot_name}}"
    alias: ""
    state: "{{present}}"

- name: Rename filesystem snapshot
  dellemc.powerscale.snapshot:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    snapshot_name: "{{snapshot_name}}"
    new_snapshot_name: "{{new_snapshot_name}}"
    state: "{{present}}"

- name: Delete filesystem snapshot
  dellemc.powerscale.snapshot:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    snapshot_name: "{{new_snapshot_name}}"
    state: "{{absent}}"
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool
    sample: "true"

snapshot_details:
    description: The snapshot details.
    type: complex
    returned: When snapshot exists.
    contains:
        alias:
            description: Snapshot alias.
            type: str
            sample: "snapshot_alias"
        created:
            description: The creation timestamp.
            type: int
            sample: 1578514373
        expires:
            description: The expiration timestamp.
            type: int
            sample: 1578687172
        has_locks:
            description: Whether the snapshot has locks.
            type: bool
            sample: false
        id:
            description: The snapshot ID.
            type: int
            sample: 230
        name:
            description: The name of the snapshot.
            type: str
            sample: ansible_snapshot
        path:
            description: The directory path whose snapshot has been taken.
            type: str
            sample: /ifs/ansible/
        pct_filesystem:
            description: The percentage of filesystem used.
            type: float
            sample: 2.5
        pct_reserve:
            description: The percentage of filesystem reserved.
            type: float
            sample: 0.0
        size:
            description: The snapshot size.
            type: int
            sample: 4096
        state:
            description: The state of the snapshot.
            type: str
            sample: active
        target_id:
            description: target ID of snapshot whose alias it is.
            type: int
            sample: 10
        target_name:
            description: target name of snapshot whose alias it is.
            type: str
            sample: "ansible_target_snap"
    sample: {
        "snapshots": [
            {
                "alias": null,
                "created": 1628155527,
                "expires": null,
                "has_locks": false,
                "id": 936,
                "name": "Atest",
                "path": "/ifs/test_src_01",
                "pct_filesystem": 2.435778242215747e-06,
                "pct_reserve": 0.0,
                "schedule": null,
                "shadow_bytes": 0,
                "size": 4096,
                "state": "active",
                "target_id": null,
                "target_name": null
            }
        ]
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

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import check_diff_utils
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import mpa_handler
from datetime import datetime, timedelta
import calendar
import time
import re

LOG = utils.get_logger('snapshot')


class Snapshot(object):
    """Class with Snapshot operations"""

    def __init__(self):
        """Define all the parameters required by this module"""

        self.module_params = utils \
            .get_powerscale_management_host_parameters()
        self.module_params.update(get_snapshot_parameters())

        mutually_exclusive = [
            ['desired_retention', 'expiration_timestamp'],
            ['expiration_timestamp', 'retention_unit']
        ]

        # initialize the Ansible module
        # Story-74631-part1 Phase 3 (ER FR-3.3): check mode enabled so
        # --check validates compliance without mutating the cluster.
        self.module = AnsibleModule(argument_spec=self.module_params,
                                    supports_check_mode=True,
                                    mutually_exclusive=mutually_exclusive
                                    )

        PREREQS_VALIDATE = utils.validate_module_pre_reqs(self.module.params)
        if PREREQS_VALIDATE \
                and not PREREQS_VALIDATE["all_packages_found"]:
            self.module.fail_json(
                msg=PREREQS_VALIDATE["error_message"])

        self.api_client = utils.get_powerscale_connection(self.module.params)
        self.isi_sdk = utils.get_powerscale_sdk()
        LOG.info('Got python SDK instance for provisioning on PowerScale ')
        check_mode_msg = f'Check mode flag is {self.module.check_mode}'
        LOG.info(check_mode_msg)
        self.snapshot_api = self.isi_sdk.SnapshotApi(self.api_client)
        self.zone_summary_api = self.isi_sdk.ZonesSummaryApi(self.api_client)

    def determine_path(self):
        path = None
        if self.module.params['path']:
            path = self.module.params['path'].rstrip("/")
        access_zone = self.module.params['access_zone']

        if access_zone.lower() != 'system':
            if path:
                path = self.get_zone_base_path(access_zone) + path

        return path

    def validate_desired_retention(self, desired_retention):
        """Validates the specified desired retention"""
        try:
            int(desired_retention)
        except ValueError:
            if desired_retention and desired_retention.lower() == 'none':
                LOG.info("Desired retention is set to 'None'")
            else:
                self.module.fail_json(msg="Please provide a valid integer"
                                      " as the desired retention.")

    def validate_expiration_timestamp(self, expiration_timestamp):
        """Validates whether the expiration timestamp is valid"""
        try:
            datetime.strptime(expiration_timestamp,
                              '%Y-%m-%dT%H:%M:%SZ')
        except ValueError:
            self.module.fail_json(msg='Incorrect date format, '
                                      'should be YYYY-MM-DDTHH:MM:SSZ')

    def get_filesystem_snapshot_details(self, snapshot_name):
        """Returns details of a filesystem Snapshot"""
        try:
            snapshot_details = self.snapshot_api.get_snapshot_snapshot(snapshot_name)
            if snapshot_details:
                return snapshot_details.to_dict()
        except utils.ApiException as e:
            if str(e.status) == "404":
                log_msg = "Snapshot {0} status is " \
                          "{1}".format(snapshot_name, e.status)
                LOG.info(log_msg)
                return None
            else:
                error_msg = self.determine_error(error_obj=e)
                error_message = "Failed to get details of Snapshot " \
                                "{0} with error {1} ".format(
                                    snapshot_name,
                                    str(error_msg))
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

    def create_filesystem_snapshot(self, snapshot_name,
                                   alias,
                                   path,
                                   desired_retention,
                                   retention_unit,
                                   epoch_expiry_time,
                                   new_name):
        """Create a snapshot for a filesystem on PowerScale"""

        if desired_retention is None and epoch_expiry_time is None:
            self.module.fail_json(msg="The given snapshot {0} does not exist."
                                      "Please provide either "
                                      "desired_retention or expiration_"
                                      "timestamp for creating a "
                                      "snapshot".format(snapshot_name))

        if new_name:
            self.module.fail_json(msg="The given snapshot {0} does not exist."
                                      "Invalid param: new_name while "
                                      "creating a new snapshot.".format(
                                          snapshot_name))

        if not self.module.params['path']:
            self.module.fail_json(msg="Please provide a valid path for "
                                      "snapshot creation")

        if desired_retention and desired_retention.lower() != 'none':
            if retention_unit is None or retention_unit == 'hours':
                expiration_timestamp = (datetime.utcnow() +
                                        timedelta(
                                            hours=int(desired_retention))
                                        )
                epoch_expiry_time = calendar.timegm(
                    time.strptime(str(expiration_timestamp),
                                  '%Y-%m-%d %H:%M:%S.%f'))

            elif retention_unit == 'days':
                expiration_timestamp = (datetime.utcnow() + timedelta(
                    days=int(desired_retention)))
                epoch_expiry_time = calendar.timegm(
                    time.strptime(str(expiration_timestamp),
                                  '%Y-%m-%d %H:%M:%S.%f'))

        elif desired_retention and \
                desired_retention.lower() == 'none':
            epoch_expiry_time = None

        try:
            snapshot_create_param = self.isi_sdk.SnapshotSnapshotCreateParams(
                alias=alias,
                expires=epoch_expiry_time,
                name=snapshot_name,
                path=path)
            # Story-74631-part1 Phase 3 (ER FR-3.3): the write call is
            # skipped in check mode so that --check never mutates the
            # cluster.
            if not self.module.check_mode:
                self.snapshot_api.create_snapshot_snapshot(snapshot_create_param)
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to create snapshot: {0} for ' \
                            'filesystem {1} with error: ' \
                            '{2}'.format(snapshot_name, path, str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def delete_filesystem_snapshot(self, snapshot_name):
        """Deletes a filesystem snapshot

        Story-74631-part1 Phase 3 (ER FR-3.3): the write call is skipped in
        check mode so that --check never mutates the cluster.
        """
        try:
            if not self.module.check_mode:
                mpa_handler.run_gated(
                    self.module, self.api_client,
                    lambda: self.snapshot_api.delete_snapshot_snapshot(
                        snapshot_name))
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to delete ' \
                            'snapshot: {0} with ' \
                            'error: {1}'.format(snapshot_name, str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def rename_filesystem_snapshot(self, snapshot, new_name):
        """Renames a filesystem snapshot"""

        if snapshot['snapshots'][0]['name'] == new_name:
            return False
        try:
            snapshot_update_param = self.isi_sdk.SnapshotSnapshot(
                name=new_name)
            # Story-74631-part1 Phase 3 (ER FR-3.3): the write call is
            # skipped in check mode so that --check never mutates the
            # cluster.
            if not self.module.check_mode:
                mpa_handler.run_gated(
                    self.module, self.api_client,
                    lambda: self.snapshot_api.update_snapshot_snapshot(
                        snapshot_update_param,
                        snapshot['snapshots'][0]['name']))
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to rename snapshot: {0} ' \
                            'with error: ' \
                            '{1}'.format(snapshot['snapshots'][0]['name'],
                                         str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_datetime_diff_in_minutes(self, dt1, dt2):
        """
        Calculates the difference in minutes between two datetime objects.

        Args:
            dt1 (datetime): The first datetime object.
            dt2 (datetime): The second datetime object.

        Returns:
            int: The difference in minutes between dt1 and dt2.

        Raises:
            TypeError: If dt1 or dt2 are None.
        """

        if dt1 is None or dt2 is None:
            raise TypeError("Datetime objects cannot be None")

        if dt1 > dt2:
            td = dt1 - dt2
        else:
            td = dt2 - dt1
        return int(round(td.total_seconds() / 60))

    @staticmethod
    def _compute_expiration(desired_retention, retention_unit, snap_creation_timestamp):
        """Compute expiration timestamp from desired retention and creation time."""
        if desired_retention and desired_retention.lower() != 'none':
            if retention_unit is None or retention_unit == 'hours':
                exp = datetime.fromtimestamp(snap_creation_timestamp) + \
                    timedelta(hours=int(desired_retention))
            elif retention_unit == 'days':
                exp = datetime.fromtimestamp(snap_creation_timestamp) + \
                    timedelta(days=int(desired_retention))
            else:
                return None
            return time.mktime(exp.timetuple())
        if desired_retention and desired_retention.lower() == 'none':
            return None
        return None

    def _check_timestamp_modified(self, snap_data, expiration_timestamp, desired_retention, mod_details):
        """Check if timestamp is modified. Returns True if modified."""
        existing_expires = snap_data.get('expires')

        if existing_expires is not None and expiration_timestamp is not None:
            if existing_expires != expiration_timestamp:
                LOG.info('The existing timestamp is: %s and the new timestamp is: %s',
                         existing_expires, expiration_timestamp)
                td_min = self.get_datetime_diff_in_minutes(
                    datetime.fromtimestamp(existing_expires),
                    datetime.fromtimestamp(expiration_timestamp))
                LOG.info('The time difference is %s minutes', td_min)
                if td_min > 2:
                    mod_details['is_timestamp_modified'] = True
                    mod_details['new_expiration_timestamp_value'] = expiration_timestamp
                    return True
        elif existing_expires is None and expiration_timestamp is not None:
            mod_details['is_timestamp_modified'] = True
            mod_details['new_expiration_timestamp_value'] = expiration_timestamp
            return True
        elif existing_expires is not None and desired_retention \
                and desired_retention.lower() == 'none' and expiration_timestamp is None:
            mod_details['is_timestamp_modified'] = True
            mod_details['new_expiration_timestamp_value'] = expiration_timestamp
            return True
        return False

    def check_snapshot_modified(self, snapshot, alias,
                                desired_retention,
                                retention_unit,
                                expiration_timestamp,
                                snapshot_name,
                                effective_path):
        """Determines whether the snapshot has been modified"""
        LOG.info("Determining if the snap has been modified...")
        snapshot_modification_details = dict(
            is_alias_modified=False, new_alias_value=None,
            is_timestamp_modified=False, new_expiration_timestamp_value=None)

        snap_data = snapshot['snapshots'][0]

        if effective_path is not None:
            if self.module.params['path'] and snap_data['path'] != effective_path:
                error_message = 'The path {0} specified in the playbook does '\
                                'not match the path of the snapshot {1} '\
                                'on the array'.format(effective_path, snapshot_name)
                LOG.error(error_message)
                self.module.fail_json(msg=error_message)

        if desired_retention is None and expiration_timestamp is None and alias is None:
            LOG.info("desired_retention and expiration_time and alias are "
                     "not provided, we do not check for snapshot modification "
                     "in this case. The snapshot details would be returned, "
                     "if available.")
            return False, snapshot_modification_details

        LOG.info("The snap details are: %s", snapshot)
        snap_creation_timestamp = snap_data.get('created')

        if desired_retention:
            expiration_timestamp = self._compute_expiration(
                desired_retention, retention_unit, snap_creation_timestamp)
        LOG.info("The new expiration timestamp is %s", expiration_timestamp)

        modified = self._check_timestamp_modified(
            snap_data, expiration_timestamp, desired_retention, snapshot_modification_details)

        snapshot_alias = self.get_snapshot_alias(snapshot_name)
        if snapshot_alias != alias:
            snapshot_modification_details['is_alias_modified'] = True
            snapshot_modification_details['new_alias_value'] = alias
            modified = True

        LOG.info("Snapshot modified %s, modification details: %s",
                 modified, snapshot_modification_details)
        return modified, snapshot_modification_details

    def modify_filesystem_snapshot(self, snapshot_name,
                                   snapshot_modification_details):
        """Modify a filesystem snapshot

        Story-74631-part1 Phase 3 (ER FR-3.3): both write calls are skipped
        in check mode so that --check never mutates the cluster.
        """
        try:
            changed = False
            if snapshot_modification_details['is_timestamp_modified']:
                new_timestamp = \
                    snapshot_modification_details[
                        'new_expiration_timestamp_value']
                if new_timestamp is not None and not self.module.check_mode:
                    expiry_param = self.isi_sdk.SnapshotSnapshot(
                        expires=int(new_timestamp))
                    mpa_handler.run_gated(
                        self.module, self.api_client,
                        lambda: self.snapshot_api.update_snapshot_snapshot(
                            expiry_param, snapshot_name))
                changed = True
            if snapshot_modification_details['is_alias_modified']:
                if not self.module.check_mode:
                    new_alias = \
                        snapshot_modification_details['new_alias_value']
                    alias_param = self.isi_sdk.SnapshotSnapshot(
                        alias=new_alias)
                    mpa_handler.run_gated(
                        self.module, self.api_client,
                        lambda: self.snapshot_api.update_snapshot_snapshot(
                            alias_param, snapshot_name))
                changed = True
            return changed
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to modify snapshot ' \
                            '{0} with error {1}'.format(snapshot_name,
                                                        str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_snapshot_alias(self, snapshot_name):
        """Returns the alias for a given snapshot"""
        try:
            alias_name = None
            # We get a list of all aliases
            # If any alias has a target which matches the snapshot name
            # It indicates it is the alias of that snapshot
            snap_list = \
                self.snapshot_api.list_snapshot_snapshots(
                    type='alias').to_dict()
            for snap in snap_list['snapshots']:
                if snap['target_name'] == snapshot_name:
                    alias_name = snap['name']
                    break
            return alias_name
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to get alias for ' \
                            'snapshot {0} with error {1}'.format(
                                snapshot_name,
                                str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def determine_error(self, error_obj):
        """Determine the error message to return"""
        if isinstance(error_obj, utils.ApiException):
            error = re.sub("[\n \"]+", ' ', str(error_obj.body))
        else:
            error = str(error_obj)
        return error

    def convert_utc_to_epoch(self, expiration_timestamp):
        """Convert UTC to Epoch time"""
        timestamp = datetime.strptime(expiration_timestamp,
                                      '%Y-%m-%dT%H:%M:%SZ')
        epoch = calendar.timegm(timestamp.utctimetuple())
        return epoch

    def perform_module_operation(self):
        """
        Perform different actions on Snapshot based on user
        parameter chosen in playbook
        """

        snapshot_name = self.module.params['snapshot_name']
        new_snapshot_name = self.module.params['new_snapshot_name']
        expiration_timestamp = self.module.params['expiration_timestamp']
        desired_retention = self.module.params['desired_retention']
        retention_unit = self.module.params['retention_unit']
        alias = self.module.params['alias']
        state = self.module.params['state']

        result = dict(
            changed=False
        )

        if not snapshot_name:
            error_message = 'Please provide a valid snapshot name'
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

        effective_path = self.determine_path()

        if desired_retention is not None:
            self.validate_desired_retention(desired_retention)

        if desired_retention is None and retention_unit is not None:
            error_message = 'Specify desired retention along with ' \
                            'retention unit.'
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

        if expiration_timestamp is not None:
            self.validate_expiration_timestamp(expiration_timestamp)
            expiration_timestamp = self.convert_utc_to_epoch(
                expiration_timestamp)

        snapshot = self.get_filesystem_snapshot_details(snapshot_name)

        # Story-74631-part1 Phase 6 (ER FR-6, FR-7): diff is only populated
        # when diff mode is requested, and contains only the keys that
        # actually differ. Multiple operations (rename + modify) in a
        # single run are merged into one before/after pair.
        no_log_params = check_diff_utils.no_log_keys(self.module_params)
        if self.module._diff:
            result['diff'] = {'before': {}, 'after': {}}

        def _merge_diff(diff):
            result['diff']['before'].update(diff['before'])
            result['diff']['after'].update(diff['after'])

        is_snap_modified = False
        snapshot_modification_details = dict()
        if snapshot is not None:
            is_snap_modified, snapshot_modification_details = \
                self.check_snapshot_modified(snapshot,
                                             alias,
                                             desired_retention,
                                             retention_unit,
                                             expiration_timestamp,
                                             snapshot_name,
                                             effective_path)

        if state == 'present' and not snapshot:
            info_message = "Creating new snapshot: " \
                           "{0} for filesystem: {1}".format(snapshot_name,
                                                            effective_path)
            LOG.debug(info_message)
            if self.module._diff:
                create_params = {k: v for k, v in {
                    'snapshot_name': snapshot_name, 'alias': alias,
                    'desired_retention': desired_retention,
                    'retention_unit': retention_unit,
                }.items() if v is not None}
                _merge_diff(check_diff_utils.compute_diff(
                    {}, create_params, exclude_keys=no_log_params))
            result['changed'] = \
                self.create_filesystem_snapshot(snapshot_name,
                                                alias,
                                                effective_path,
                                                desired_retention,
                                                retention_unit,
                                                expiration_timestamp,
                                                new_snapshot_name
                                                ) or result['changed']

        if state == 'present' and new_snapshot_name and snapshot and \
                snapshot['snapshots'][0]['name'] != new_snapshot_name:
            info_message = "Renaming snapshot {0} to new name {1}".format(
                snapshot_name, new_snapshot_name)
            LOG.info(info_message)
            if self.module._diff:
                _merge_diff(check_diff_utils.compute_diff(
                    {'name': snapshot['snapshots'][0]['name']},
                    {'name': new_snapshot_name}))
            result['changed'] = self.rename_filesystem_snapshot(
                snapshot, new_snapshot_name) or result['changed']
            snapshot_name = new_snapshot_name

        if state == 'absent':
            if snapshot:
                info_message = "Deleting snapshot {0}".format(
                    snapshot_name)
                LOG.info(info_message)
                if self.module._diff:
                    before_state = snapshot['snapshots'][0] \
                        if isinstance(snapshot, dict) and snapshot.get('snapshots') \
                        else snapshot
                    _merge_diff(check_diff_utils.compute_diff(
                        before_state, {}, exclude_keys=no_log_params))
                result['changed'] = \
                    self.delete_filesystem_snapshot(snapshot_name) \
                    or result['changed']
            result['snapshot_details'] = {}

        if state == 'present' and is_snap_modified:
            info_message = "Modifying snapshot {0}".format(snapshot_name)
            LOG.info(info_message)
            if self.module._diff:
                before = {}
                after = {}
                if snapshot_modification_details.get('is_timestamp_modified'):
                    before['expiration_timestamp'] = snapshot['snapshots'][0].get('expires') \
                        if isinstance(snapshot, dict) and snapshot.get('snapshots') else None
                    after['expiration_timestamp'] = snapshot_modification_details.get(
                        'new_expiration_timestamp_value')
                if snapshot_modification_details.get('is_alias_modified'):
                    before['alias'] = snapshot['snapshots'][0].get('alias') \
                        if isinstance(snapshot, dict) and snapshot.get('snapshots') else None
                    after['alias'] = snapshot_modification_details.get('new_alias_value')
                _merge_diff(check_diff_utils.compute_diff(
                    before, after, exclude_keys=no_log_params))
            result['changed'] = \
                self.modify_filesystem_snapshot(
                    snapshot_name,
                    snapshot_modification_details) \
                or result['changed']

        if state == 'present':
            info_message = 'Getting snapshot: ' \
                           '{0} details'.format(snapshot_name)
            LOG.info(info_message)
            result['snapshot_details'] = \
                self.get_filesystem_snapshot_details(snapshot_name)

        # Finally update the module result!
        self.module.exit_json(**result)


def get_snapshot_parameters():
    return dict(
        snapshot_name=dict(required=True, type='str'),
        path=dict(type='str', no_log=True),
        access_zone=dict(type='str', default='System'),
        new_snapshot_name=dict(type='str'),
        expiration_timestamp=dict(type='str'),
        desired_retention=dict(type='str'),
        retention_unit=dict(type='str',
                            choices=['hours', 'days']),
        alias=dict(type='str'),
        state=dict(required=True, type='str',
                   choices=['present', 'absent']),
        **mpa_handler.mpa_parameters()
    )


def main():
    """Create PowerScale Snapshot object and perform action on it
        based on user input from playbook"""
    obj = Snapshot()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
