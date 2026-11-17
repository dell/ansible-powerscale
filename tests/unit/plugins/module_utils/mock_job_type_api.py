# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Mock API responses for PowerScale Job Type module"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy

MODULE_PATH = 'ansible_collections.dellemc.powerscale.plugins.modules.job_type'

COMMON_ARGS = {
    "onefs_host": "test.example.com",
    "api_user": "admin",
    "api_password": "test_password",
    "verify_ssl": False,
    "port_no": "8080",
    "job_type_id": "FSAnalyze",
    "schedule": None,
    "enabled": None,
    "priority": None,
    "policy": None,
    "consec_job_non_success_alert_severity": None,
    "consec_job_non_success_alert_threshold": None,
    "max_job_instances_history": None,
    "state": "present"
}

V26_PATH = "/platform/26/job/types/{JobTypeId}"

FSANALYZE_V26_EXTRA = {
    "consec_job_non_success_alert_severity": "info",
    "consec_job_non_success_alert_threshold": 3,
    "current_consec_job_non_success_streak": 0,
    "max_job_instances_history": 5000
}

POLICIES = {"policies": [
    {"id": "HIGH", "name": "HIGH", "system": True},
    {"id": "LOW", "name": "LOW", "system": True},
    {"id": "MEDIUM", "name": "MEDIUM", "system": True},
    {"id": "OFF_HOURS", "name": "OFF_HOURS", "system": True}
]}

FSANALYZE = {
    "allow_multiple_instances": False,
    "description": "Gather information about the file system.",
    "enabled": True,
    "exclusion_set": "",
    "hidden": False,
    "id": "FSAnalyze",
    "policy": "LOW",
    "priority": 6,
    "schedule": None
}


def job_type(**overrides):
    """Return a copy of the FSAnalyze job type with the given overrides."""
    details = copy.deepcopy(FSANALYZE)
    details.update(overrides)
    return details


def job_type_v26(**overrides):
    """Return a copy of FSAnalyze as OneFS 9.15 (platform/26) returns it."""
    details = job_type(**FSANALYZE_V26_EXTRA)
    details.pop('exclusion_set', None)
    details.update(overrides)
    return details


def cluster_config(release):
    """Wrap a OneFS release the way GET /cluster/config returns it."""
    return {"onefs_version": {"release": release}}


def version_gate_msg(field, version):
    return ("Setting '%s' requires OneFS 9.15 or later. This cluster runs "
            "OneFS %s." % (field, version))


def types_response(details):
    """Wrap job type details the way GET /job/types/{id} returns them."""
    return {"types": [details]}


def get_failed_msg():
    return "Failed to get details of job type 'FSAnalyze'"


def not_found_msg():
    return "Job type 'FSAnalyze' does not exist on the cluster."


def modify_failed_msg():
    return "Failed to modify job type 'FSAnalyze'"


def priority_range_msg(value):
    return ("Invalid value for setting 'priority' of job type 'FSAnalyze': "
            "%s. Must be an integer from 1 to 10." % value)


def threshold_range_msg(value):
    return ("Invalid value for setting 'consec_job_non_success_alert_threshold'"
            " of job type 'FSAnalyze': %s. Must be an integer from 0 to 20."
            % value)


def history_min_msg(value):
    return ("Invalid value for setting 'max_job_instances_history' of job "
            "type 'FSAnalyze': %s. Must be an integer of at least 1." % value)


def unknown_policy_msg(policy):
    return ("Impact policy '%s' for job type 'FSAnalyze' does not exist. "
            "Available policies: HIGH, LOW, MEDIUM, OFF_HOURS." % policy)


def list_policies_failed_msg():
    return "Failed to get impact policies for job type 'FSAnalyze'"


def unauthorized_msg():
    return "The user needs the ISI_PRIV_JOB_ENGINE privilege"


def unreachable_msg():
    return "Unable to reach the cluster"


def cluster_suffix():
    return "Cluster: test.example.com."


def no_setting_msg():
    return "At least one setting must be specified."


def null_enabled_msg():
    return "Invalid value for setting 'enabled' of job type 'FSAnalyze'"


def invalid_schedule_msg(schedule):
    return "Failed to modify job type 'FSAnalyze' with schedule '%s'" % schedule
