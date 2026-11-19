# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Mock API responses for the PowerScale hardening modules"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy

BASE_ARGS = {
    "onefs_host": "test.example.com",
    "api_user": "admin",
    "api_password": "test_password",
    "verify_ssl": False,
}

INFO_ARGS = dict(BASE_ARGS, report_profile=None)

HARDENING_ARGS = dict(BASE_ARGS, profile="root-lockdown", action="apply",
                      check_prerequisites=False, mpa_wait_for_approval=False,
                      mpa_wait_timeout=600)

RELEASE_9_15 = {'onefs_version': {'release': '9.15.0.0'}}
RELEASE_9_13 = {'onefs_version': {'release': '9.13.0.0'}}

LIST_PATH = '/platform/16/hardening/list'
STATE_PATH = '/platform/16/hardening/state'
REPORTS_PATH = '/platform/16/hardening/reports'
APPLY_PATH = '/platform/23/hardening/apply'
DISABLE_PATH = '/platform/16/hardening/disable'
HARDENING_LICENSE_PATH = '/platform/5/license/licenses/HARDENING'
SMARTLOCK_LICENSE_PATH = '/platform/5/license/licenses/SMARTLOCK'
COMPADMIN_PATH = '/platform/1/auth/users/compadmin'
SYSTEMADMIN_PATH = '/platform/1/auth/roles/SystemAdmin/members'
SECURITYADMIN_PATH = '/platform/1/auth/roles/SecurityAdmin/members'


def profiles(root_lockdown=False, stig=False):
    return {"profiles": [
        {"applied": root_lockdown, "name": "root-lockdown",
         "description": "Enable security settings that disable the root "
                        "account."},
        {"applied": stig, "name": "STIG",
         "description": "Enable all STIG security settings"},
    ]}


STATE = {"state": {"state": "Available"}}


def rule(name, status):
    return {"name": name, "description": name, "status": status,
            "error_message": "", "settings_comparisons_list": []}


REPORT = {"report": {"status": "Applied", "profiles": [
    {"name": "root-lockdown", "applied": True, "status": "Applied",
     "cluster_wide": {"status": "Applied", "time": 1700000000,
                      "rules": [rule("disable_root", "Applied")]},
     "nodes": [
         {"lnn": 1, "name": "node-1", "status": "Applied",
          "time": 1700000000, "rules": []},
         {"lnn": 2, "name": "node-2", "status": "Reboot Required",
          "time": 1700000000, "rules": []},
     ]},
    {"name": "STIG", "applied": False, "status": "Not Applied",
     "cluster_wide": {"status": "Not Applied", "time": 1700000000,
                      "rules": []},
     "nodes": [
         {"lnn": 1, "name": "node-1", "status": "Not Applied",
          "time": 1700000000, "rules": []},
     ]},
]}}

LICENSE_NOT_INSTALLED_ERROR = (
    '{"errors": [{"code": "AEC_FORBIDDEN", "message": "The HARDENING '
    'application is not currently installed. Please contact your Isilon '
    'account team for more information on evaluating and purchasing '
    'HARDENING."}]}')

PRIVILEGE_ERROR = (
    '{"errors": [{"code": "AEC_FORBIDDEN", "message": "Privilege check '
    'failed. The following write privilege is required: Hardening '
    '(ISI_PRIV_HARDENING)"}]}')

# OneFS wording of a pending privileged action (see test_mpa_handler).
MPA_PENDING_ERROR = (
    '{"errors": [{"code": "AEC_FORBIDDEN", "message": "Apply Hardening is a '
    'privileged action. A request req-2001 to perform this action is pending '
    'approval. Check Multi-Party Authorization to view the status of the '
    'request."}]}')

APPLY_RESPONSE = {"message": "Hardening profile applied", "report": []}
DISABLE_RESPONSE = {"message": "Hardening profile disabled"}


def license_status(name, status):
    return {"licenses": [{"id": name, "name": name, "status": status}]}


def user(enabled):
    return {"users": [{"id": "compadmin", "name": "compadmin",
                       "enabled": enabled}]}


def members(*names):
    return {"members": [{"id": "UID:%d" % (10 + i), "name": n,
                         "type": "user"} for i, n in enumerate(names)]}


ALL_PREREQS_MET = {
    HARDENING_LICENSE_PATH: license_status('HARDENING', 'Licensed'),
    SMARTLOCK_LICENSE_PATH: license_status('SMARTLOCK', 'Licensed'),
    COMPADMIN_PATH: user(True),
    SYSTEMADMIN_PATH: members('admin', 'secadmin'),
    SECURITYADMIN_PATH: members('secadmin'),
}


class FakeCluster(object):
    """call_api side effect routing requests by method and path."""

    def __init__(self, routes=None):
        self.routes = copy.deepcopy(routes or {})

    def __call__(self, path, method, *args, **kwargs):
        value = self.routes.get((method, path), self.routes.get(path))
        if isinstance(value, list):
            value = value.pop(0) if len(value) > 1 else value[0]
        if isinstance(value, Exception):
            raise value
        return copy.deepcopy(value)
