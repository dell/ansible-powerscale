#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing job type settings on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: job_type

version_added: '3.12.0'

short_description: Manage persistent job type settings on PowerScale

description:
- Managing job types on PowerScale storage system includes modifying the
  persistent default settings of a platform-defined job type.
- This module acts on persistent job type settings. It does not start,
  stop or control running jobs; use M(dellemc.powerscale.job) for those.
- To only read job type settings, use M(dellemc.powerscale.job_type_info).
- Job types are platform-defined; they cannot be created or deleted.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Mangirish Kenkare (@MangirishK)

options:
  job_type_id:
    description:
    - The identifier of the job type, exactly as the platform uses it,
      for example C(FSAnalyze).
    type: str
    required: true

  schedule:
    description:
    - The schedule of the job type, in the schedule expression format
      accepted by the platform, for example C(every day at 11pm).
    - The platform may store the schedule in a normalized form, for example
      C(every day at 11:00pm). The value returned is the one read back from
      the cluster.
    - Omit this option to leave the schedule unchanged.
    - Specify C(null) or an empty string C("") to clear the schedule.
    type: str

  enabled:
    description:
    - Whether the job type is enabled.
    - Omit this option to leave the enabled state unchanged.
    type: bool

  priority:
    description:
    - The default priority of the job type, an integer from C(1) to C(10).
    - Lower numbers preempt higher numbers.
    - Omit this option to leave the priority unchanged.
    type: int

  policy:
    description:
    - The impact policy of the job type, for example C(LOW) or C(OFF_HOURS).
    - The policy must already exist on the cluster. The name is matched
      without regard to case and is stored in the form the platform uses.
    - Omit this option to leave the impact policy unchanged.
    type: str

  consec_job_non_success_alert_severity:
    description:
    - The severity of the alert raised when the job type fails
      consecutively the number of times set by
      I(consec_job_non_success_alert_threshold).
    - Requires OneFS 9.15 or later.
    - Omit this option to leave the alert severity unchanged.
    type: str
    choices: ['info', 'warning', 'critical', 'emergency']

  consec_job_non_success_alert_threshold:
    description:
    - The number of consecutive failed runs of the job type that raises an
      alert, an integer from C(0) to C(20). C(0) disables the alert.
    - Requires OneFS 9.15 or later.
    - Omit this option to leave the alert threshold unchanged.
    type: int

  max_job_instances_history:
    description:
    - The maximum number of job run records kept in the report database for
      the job type, an integer of at least C(1).
    - Requires OneFS 9.15 or later.
    - Omit this option to leave the report history retention unchanged.
    type: int

  state:
    description:
    - The state of the job type settings.
    - Job types are platform-defined and cannot be created or deleted, so
      C(present) is the only valid value.
    choices: ['present']
    type: str
    default: present

notes:
- Only the settings specified in the task are changed. At least one setting
  must be specified.
- Modifying a job type requires the C(ISI_PRIV_JOB_ENGINE) privilege with
  write access. Without it the run fails with a message naming the
  privilege.
- The I(consec_job_non_success_alert_severity),
  I(consec_job_non_success_alert_threshold) and I(max_job_instances_history)
  options require OneFS 9.15 or later. On older clusters the run fails
  naming the setting and the OneFS version. The other options work on every
  supported OneFS version.
- The platform may store a schedule in a normalized form, for example
  C(every day at 11pm) as C(every day at 11:00pm). The module compares the
  settings read before and after the run, so an equivalent schedule is not
  reported as a change.
- For I(schedule), omitting the option leaves it unchanged, C(null) or an
  empty string clears it, and any other value sets it.
- Hidden job types are internal job types used by the system. They can be
  modified as well as visible ones; change them with care.
- All invalid values are reported in a single message before any change is
  made.
- This module supports C(check_mode) and C(diff) mode. In check mode the
  change is predicted from the values given; a schedule the platform would
  store in a normalized form can be reported as a change.

seealso:
- module: dellemc.powerscale.job
  description: Start, pause, resume, cancel and modify running jobs.
- module: dellemc.powerscale.job_type_info
  description: Get the settings of job types.

attributes:
  check_mode:
    support: full
    description: Runs task to validate without performing action on the target machine.
  diff_mode:
    support: full
    description: Runs the task to report the changes made or to be made.
'''

EXAMPLES = r'''
- name: Set the schedule of the FSAnalyze job type
  dellemc.powerscale.job_type:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    job_type_id: "FSAnalyze"
    schedule: "every day at 11pm"

- name: Clear the schedule of the FSAnalyze job type
  dellemc.powerscale.job_type:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    job_type_id: "FSAnalyze"
    schedule: ""

- name: Disable the Dedupe job type
  dellemc.powerscale.job_type:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    job_type_id: "Dedupe"
    enabled: false

- name: Set the priority of the MediaScan job type
  dellemc.powerscale.job_type:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    job_type_id: "MediaScan"
    priority: 6

- name: Assign the OFF_HOURS impact policy to the Dedupe job type
  dellemc.powerscale.job_type:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    job_type_id: "Dedupe"
    policy: "OFF_HOURS"

- name: Preview a priority change without applying it
  dellemc.powerscale.job_type:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    job_type_id: "Dedupe"
    priority: 4
  check_mode: true
  diff: true

- name: Raise a critical alert after three consecutive failed FlexProtect runs
  dellemc.powerscale.job_type:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    job_type_id: "FlexProtect"
    consec_job_non_success_alert_severity: "critical"
    consec_job_non_success_alert_threshold: 3

- name: Keep the last 1000 TreeDelete run records
  dellemc.powerscale.job_type:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    job_type_id: "TreeDelete"
    max_job_instances_history: 1000
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool

job_type_details:
    description:
    - The job type settings as read from the cluster after the run.
    - In check mode, the current settings; the predicted values are in
      C(diff.after) when diff mode is enabled.
    returned: always
    type: dict
    contains:
        id:
            description: The identifier of the job type.
            type: str
        description:
            description: A description of the job type.
            type: str
        enabled:
            description: Whether the job type is enabled.
            type: bool
        schedule:
            description: The schedule of the job type, or null if none.
            type: str
        priority:
            description: The priority of the job type.
            type: int
        policy:
            description: The impact policy of the job type.
            type: str
        hidden:
            description: Whether the job type is hidden.
            type: bool
        allow_multiple_instances:
            description: Whether multiple instances of the job type can run
                         concurrently.
            type: bool
        exclusion_set:
            description: The exclusion set of the job type. Returned on
                         OneFS versions earlier than 9.15.
            type: str
        consec_job_non_success_alert_severity:
            description: The severity of the alert raised after consecutive
                         failed runs. Returned on OneFS 9.15 or later.
            type: str
        consec_job_non_success_alert_threshold:
            description: The number of consecutive failed runs that raises
                         an alert; C(0) means the alert is disabled. Returned
                         on OneFS 9.15 or later.
            type: int
        current_consec_job_non_success_streak:
            description: The current number of consecutive failed runs.
                         Read-only. Returned on OneFS 9.15 or later.
            type: int
        max_job_instances_history:
            description: The maximum number of job run records kept in the
                         report database. Returned on OneFS 9.15 or later.
            type: int
    sample: {
        "allow_multiple_instances": false,
        "consec_job_non_success_alert_severity": "info",
        "consec_job_non_success_alert_threshold": 3,
        "current_consec_job_non_success_streak": 0,
        "description": "Gather information about the file system.",
        "enabled": true,
        "hidden": false,
        "id": "FSAnalyze",
        "max_job_instances_history": 5000,
        "policy": "LOW",
        "priority": 6,
        "schedule": "every day at 11:00pm"
    }

diff:
    description:
    - The settings that changed, or would change in check mode.
    - C(before) holds the values read from the cluster before the run and
      C(after) the values read back after it (the desired values in check
      mode).
    returned: When diff mode is enabled and a setting changed
    type: dict
    contains:
        before:
            description: The changed settings before the run.
            type: dict
        after:
            description: The changed settings after the run.
            type: dict
    sample: {
        "before": {"priority": 4},
        "after": {"priority": 6}
    }
'''

from ansible.module_utils import basic
from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils

LOG = utils.get_logger('job_type')

# Errors raised by the SDK's HTTP layer when the cluster cannot be reached.
try:
    from urllib3.exceptions import HTTPError as Urllib3HTTPError
    CONNECTION_ERRORS = (OSError, Urllib3HTTPError)
except ImportError:
    CONNECTION_ERRORS = (OSError,)

CORE_FIELDS = ('enabled', 'schedule', 'priority', 'policy')

# Settings the platform accepts only from OneFS 9.15 (API version 26).
V26_FIELDS = ('consec_job_non_success_alert_severity',
              'consec_job_non_success_alert_threshold',
              'max_job_instances_history')
V26_MIN_ONEFS = (9, 15)
ALERT_SEVERITIES = ('info', 'warning', 'critical', 'emergency')
V26_JOB_TYPE_PATH = '/platform/26/job/types/{JobTypeId}'

SETTABLE_FIELDS = CORE_FIELDS + V26_FIELDS

REQUIRED_PRIVILEGE = 'ISI_PRIV_JOB_ENGINE'

# Integer settings: (minimum, maximum or None, accepted values to report).
INTEGER_RANGES = {
    'priority': (1, 10, 'an integer from 1 to 10'),
    'consec_job_non_success_alert_threshold': (0, 20,
                                               'an integer from 0 to 20'),
    'max_job_instances_history': (1, None, 'an integer of at least 1')
}

# Settings that cannot be set to null, with the accepted values to report.
NON_NULLABLE_FIELDS = {
    'enabled': 'true or false',
    'priority': INTEGER_RANGES['priority'][2],
    'policy': 'the name of an existing impact policy',
    'consec_job_non_success_alert_severity':
        'one of %s' % ', '.join(ALERT_SEVERITIES),
    'consec_job_non_success_alert_threshold':
        INTEGER_RANGES['consec_job_non_success_alert_threshold'][2],
    'max_job_instances_history':
        INTEGER_RANGES['max_job_instances_history'][2]
}


def get_raw_module_args():
    """
    Return the module arguments exactly as supplied in the task, so that an
    explicit null can be told apart from an omitted option.
    :return: Dict of supplied arguments, or None if they cannot be read.
    """
    try:
        return basic._load_params()
    except Exception:  # pylint: disable=broad-except
        return None


class JobType(object):
    """Class with Job Type operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_job_type_parameters())

        # initialize the Ansible module
        self.module = AnsibleModule(
            argument_spec=self.module_params,
            supports_check_mode=True
        )

        # result is a dictionary that contains changed status
        self.result = {"changed": False}

        PREREQS_VALIDATE = utils.validate_module_pre_reqs(self.module.params)
        if PREREQS_VALIDATE \
                and not PREREQS_VALIDATE["all_packages_found"]:
            self.module.fail_json(
                msg=PREREQS_VALIDATE["error_message"])

        self.api_client = utils.get_powerscale_connection(self.module.params)
        self.isi_sdk = utils.get_powerscale_sdk()
        self.job_api = self.isi_sdk.JobApi(self.api_client)
        # Set from the cluster's OneFS version at the start of each run.
        self.uses_v26 = False
        self.onefs_release = None
        LOG.info('Got the isi_sdk instance for authorization on to PowerScale')

    def fail(self, msg):
        """
        Fail the run, naming the cluster so fleet-wide runs are traceable.
        :param msg: The failure message.
        """
        msg = msg.strip()
        LOG.error(msg)
        self.module.fail_json(
            msg="%s Cluster: %s." % (msg, self.module.params['onefs_host']))

    def fail_on_api_error(self, action, job_type_id, error, message):
        """
        Fail the run for an error raised while calling the cluster.
        Authorization failures name the required privilege, connection
        failures say the cluster could not be reached, any other API error
        fails with the given message, and any other exception is reported
        with its type. Credentials are never included.
        :param action: What the module was doing, for example 'modify'.
        :param job_type_id: The job type identifier.
        :param error: The exception raised.
        :param message: The message for any other API error.
        """
        if isinstance(error, utils.ApiException):
            if str(error.status) in ('401', '403'):
                event = "event=authorization_failure " \
                        "actor=dellemc.powerscale.job_type action=%s " \
                        "resource=%s outcome=failure privilege=%s " \
                        "status=%s" % (action.split()[0], job_type_id,
                                       REQUIRED_PRIVILEGE, error.status)
                LOG.error(event)
                self.fail("Not authorized to %s job type '%s'. The user "
                          "needs the %s privilege. Error: %s"
                          % (action, job_type_id, REQUIRED_PRIVILEGE,
                             utils.determine_error(error_obj=error)))
            self.fail(message)
        if isinstance(error, CONNECTION_ERRORS):
            self.fail("Unable to reach the cluster to %s job type '%s': %s"
                      % (action, job_type_id, error))
        self.fail("Failed to %s job type '%s': %s: %s"
                  % (action, job_type_id, type(error).__name__, error))

    def get_job_type(self, job_type_id):
        """
        Get the settings of a job type.
        :param job_type_id: The job type identifier.
        :return: Dict of the job type settings.
        """
        try:
            if self.uses_v26:
                response = self.call_job_type_v26('GET', job_type_id) or {}
            else:
                response = self.job_api.get_job_type(job_type_id).to_dict()
            types = response.get('types') or []
            if not types:
                self.fail("Job type '%s' does not exist on the cluster."
                          % job_type_id)
            return types[0]
        except Exception as e:  # pylint: disable=broad-except
            if isinstance(e, utils.ApiException) and str(e.status) == '404':
                self.fail("Job type '%s' does not exist on the cluster."
                          % job_type_id)
            self.fail_on_api_error(
                'read', job_type_id, e,
                "Failed to get details of job type '%s' with error: %s"
                % (job_type_id, utils.determine_error(error_obj=e)))

    def call_job_type_v26(self, method, job_type_id, body=None):
        """
        Call the platform/26 job type endpoint, which carries the settings
        the bundled SDK (platform/1) does not know about. The request goes
        through the same authenticated SDK API client.
        :param method: 'GET' or 'PUT'.
        :param job_type_id: The job type identifier.
        :param body: The request body for a PUT.
        :return: The deserialized response for a GET, otherwise None.
        """
        # Passing the identifier as a path parameter lets the SDK client
        # URL-encode it, as the typed SDK methods do.
        return self.job_api.api_client.call_api(
            V26_JOB_TYPE_PATH, method, {'JobTypeId': job_type_id}, [],
            {}, body=body, post_params=[], files={},
            response_type='object' if method == 'GET' else None,
            auth_settings=['basicAuth'], _return_http_data_only=True,
            _preload_content=True)

    def get_onefs_version(self):
        """
        Get the OneFS version of the cluster.
        :return: Tuple of (major, minor), for example (9, 15).
        """
        job_type_id = self.module.params['job_type_id']
        try:
            release = self.isi_sdk.ClusterApi(self.api_client) \
                .get_cluster_config().to_dict()['onefs_version']['release']
            major, minor = release.split('.')[:2]
            return int(major), int(minor)
        except Exception as e:  # pylint: disable=broad-except
            self.fail_on_api_error(
                'read the OneFS version for', job_type_id, e,
                "Failed to get the OneFS version of the cluster with "
                "error: %s" % utils.determine_error(error_obj=e))

    def update_job_type(self, job_type_id, changes):
        """
        Modify the settings of a job type.
        :param job_type_id: The job type identifier.
        :param changes: Dict of the settings to change.
        """
        try:
            # A plain dict keeps explicit None values in the request body,
            # which the SDK model would drop.
            if self.uses_v26:
                self.call_job_type_v26('PUT', job_type_id, body=changes)
            else:
                self.job_api.update_job_type(changes, job_type_id)
        except Exception as e:  # pylint: disable=broad-except
            schedule_text = " with schedule '%s'" % changes['schedule'] \
                if changes.get('schedule') is not None else ""
            self.fail_on_api_error(
                'modify', job_type_id, e,
                "Failed to modify job type '%s'%s with error: %s"
                % (job_type_id, schedule_text,
                   utils.determine_error(error_obj=e)))

    def get_impact_policies(self, job_type_id):
        """
        Get all impact policies defined on the cluster.
        :param job_type_id: The job type identifier, used in error messages.
        :return: List of impact policy dicts.
        """
        policies = []
        try:
            response = self.job_api.list_job_policies().to_dict()
            policies.extend(response.get('policies') or [])
            seen_tokens = set()
            while response.get('resume') and \
                    response['resume'] not in seen_tokens:
                seen_tokens.add(response['resume'])
                response = self.job_api.list_job_policies(
                    resume=response['resume']).to_dict()
                policies.extend(response.get('policies') or [])
            return policies
        except Exception as e:  # pylint: disable=broad-except
            self.fail_on_api_error(
                'read impact policies for', job_type_id, e,
                "Failed to get impact policies for job type '%s' with "
                "error: %s" % (job_type_id,
                               utils.determine_error(error_obj=e)))

    def resolve_policy(self, job_type_id, policy):
        """
        Match an impact policy name case-insensitively against the cluster.
        :param job_type_id: The job type identifier, used in error messages.
        :param policy: The impact policy name given by the user.
        :return: Tuple of (policy identifier as stored by the platform, None),
            or (None, error message) if no such policy exists.
        """
        policies = self.get_impact_policies(job_type_id)
        for candidate in policies:
            if policy.lower() in (str(candidate.get('id')).lower(),
                                  str(candidate.get('name')).lower()):
                return candidate['id'], None
        available = ', '.join(sorted(str(p.get('name', p.get('id')))
                                     for p in policies))
        return None, "Impact policy '%s' for job type '%s' does not exist. " \
                     "Available policies: %s." % (policy, job_type_id,
                                                  available)

    def get_specified_settings(self):
        """
        Get the settings the user specified in the task.
        :return: Dict of setting name to desired value.
        """
        params = self.module.params
        raw_args = get_raw_module_args()
        if raw_args is None:
            desired = {field: params[field] for field in SETTABLE_FIELDS
                       if params.get(field) is not None}
        else:
            desired = {field: params.get(field) for field in SETTABLE_FIELDS
                       if field in raw_args}
        # An empty schedule means "clear the schedule", sent to the API as null.
        if desired.get('schedule') == "":
            desired['schedule'] = None
        return desired

    @staticmethod
    def validate_settings(job_type_id, desired):
        """
        Check the desired settings against the values the platform accepts.
        :param job_type_id: The job type identifier.
        :param desired: Dict of the desired settings.
        :return: List of error messages, one per invalid setting.
        """
        errors = []
        for field in SETTABLE_FIELDS:
            if field in NON_NULLABLE_FIELDS and field in desired \
                    and desired[field] is None:
                errors.append(
                    "Invalid value for setting '%s' of job type '%s': "
                    "must be %s." % (field, job_type_id,
                                     NON_NULLABLE_FIELDS[field]))
        for field, (minimum, maximum, accepted) in INTEGER_RANGES.items():
            value = desired.get(field)
            if value is None:
                continue
            # bool is a subclass of int, so Ansible's int type lets true
            # through.
            if isinstance(value, bool) or value < minimum or \
                    (maximum is not None and value > maximum):
                errors.append(
                    "Invalid value for setting '%s' of job type '%s': %s. "
                    "Must be %s." % (field, job_type_id, value, accepted))
        return errors

    def fail_on_errors(self, job_type_id, errors):
        """
        Fail once, naming every invalid setting, if there are any errors.
        :param job_type_id: The job type identifier.
        :param errors: List of error messages.
        """
        if len(errors) == 1:
            self.fail(errors[0])
        elif errors:
            self.fail("%d invalid settings for job type '%s': %s"
                      % (len(errors), job_type_id, ' | '.join(errors)))

    @staticmethod
    def get_changes(current, desired):
        """
        Get the settings whose desired value differs from the current one.
        :param current: Dict of the current job type settings.
        :param desired: Dict of the desired settings.
        :return: Dict of the settings to change.
        """
        return {field: value for field, value in desired.items()
                if current.get(field) != value}

    @staticmethod
    def settable_state(details):
        """
        Get the settable fields of a job type, for before/after comparison.
        :param details: Dict of job type settings as read from the cluster.
        :return: Dict of the settable fields.
        """
        return {field: details.get(field) for field in SETTABLE_FIELDS}

    def perform_module_operation(self):
        """
        Perform different actions on job type module based on parameters
        chosen in playbook.
        """
        job_type_id = self.module.params['job_type_id']
        desired = self.get_specified_settings()
        if not desired:
            self.fail("At least one setting must be specified.")
        errors = self.validate_settings(job_type_id, desired)
        onefs_version = self.get_onefs_version()
        self.onefs_release = '%d.%d' % onefs_version
        self.uses_v26 = onefs_version >= V26_MIN_ONEFS
        if not self.uses_v26:
            errors.extend(
                "Setting '%s' requires OneFS %d.%d or later. This cluster "
                "runs OneFS %s." % ((field,) + V26_MIN_ONEFS +
                                    (self.onefs_release,))
                for field in V26_FIELDS if field in desired)
        policy = desired.get('policy')
        # Without a policy to look up, invalid values fail before any call.
        if policy is None:
            self.fail_on_errors(job_type_id, errors)

        current = self.get_job_type(job_type_id)
        if policy is not None:
            desired['policy'], policy_error = self.resolve_policy(job_type_id,
                                                                  policy)
            if policy_error:
                errors.append(policy_error)
            self.fail_on_errors(job_type_id, errors)
        changes = self.get_changes(current, desired)
        before = self.settable_state(current)
        if changes and self.module.check_mode:
            after = dict(before, **changes)
        elif changes:
            self.update_job_type(job_type_id, changes)
            current = self.get_job_type(job_type_id)
            # The platform may normalize input (for example "11pm" is stored
            # as "11:00pm"); only a difference in stored state is a change.
            after = self.settable_state(current)
        else:
            after = before

        self.result['changed'] = before != after
        if self.result['changed'] and self.module._diff:
            changed_fields = [f for f in SETTABLE_FIELDS
                              if before[f] != after[f]]
            self.result['diff'] = {
                'before': {f: before[f] for f in changed_fields},
                'after': {f: after[f] for f in changed_fields}}

        self.result['job_type_details'] = current
        self.module.exit_json(**self.result)


def get_job_type_parameters():
    """
    This method provides parameters required for the ansible Job Type
    module on PowerScale
    """
    return {
        'job_type_id': {'type': 'str', 'required': True},
        'schedule': {'type': 'str'},
        'enabled': {'type': 'bool'},
        'priority': {'type': 'int'},
        'policy': {'type': 'str'},
        'consec_job_non_success_alert_severity': {
            'type': 'str', 'choices': list(ALERT_SEVERITIES)},
        'consec_job_non_success_alert_threshold': {'type': 'int'},
        'max_job_instances_history': {'type': 'int'},
        'state': {'type': 'str', 'choices': ['present'], 'default': 'present'}
    }


def main():
    """Create PowerScale Job Type object and perform action on it
       based on user input from playbook"""
    obj = JobType()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
