# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Mock API responses for the PowerScale MPA modules"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

BASE_ARGS = {
    "onefs_host": "test.example.com",
    "api_user": "admin",
    "api_password": "test_password",
    "verify_ssl": False,
}

APPROVER_INFO_ARGS = dict(BASE_ARGS, registration_status=None,
                          approver_id=None)

PRIVILEGE_ACTION_INFO_ARGS = dict(BASE_ARGS, service=None, action=None,
                                  manual=None)

MPA_ARGS = dict(BASE_ARGS, mpa_enabled=None, confirm_irreversible=False)

RELEASE_9_15 = {'onefs_version': {'release': '9.15.0.0'}}
RELEASE_9_13 = {'onefs_version': {'release': '9.13.0.0'}}

APPROVERS = {
    "approvers": [
        {"approver_id": "alice", "creation_time": 1700000000,
         "registration_status": "Registered",
         "registration_update_time": 1700000100},
        {"approver_id": "bob", "creation_time": 1700000200,
         "registration_status": "Registered",
         "registration_update_time": 1700000300},
        {"approver_id": "carol", "creation_time": 1700000400,
         "registration_status": "Pending_Approval",
         "registration_update_time": 1700000500},
    ]
}

PRIVILEGE_ACTION_METADATA = {
    "privileged-actions-metadata": [
        {
            "service": "snapshot",
            "display_name": "Snapshot",
            "description": "Snapshot service",
            "actions": [
                {
                    "action_metadata": {
                        "id": "delete_snapshot",
                        "display_name": "Delete snapshot",
                        "description": "Delete a snapshot",
                        "number_of_approvals_required": 1},
                    "request_metadata": {
                        "creation_mode": {"auto": True, "manual": False}},
                },
                {
                    "action_metadata": {
                        "id": "modify_snapshot_name",
                        "display_name": "Modify snapshot name",
                        "description": "Rename a snapshot"},
                    "request_metadata": {
                        "creation_mode": {"auto": True, "manual": False}},
                },
            ],
        },
        {
            "service": "hardening",
            "display_name": "Hardening",
            "description": "Hardening service",
            "actions": [
                {
                    "action_metadata": {
                        "id": "apply_hardening",
                        "display_name": "Apply hardening",
                        "description": "Apply a hardening profile",
                        "number_of_approvals_required": 2},
                    "request_metadata": {
                        "creation_mode": {"auto": True, "manual": True}},
                },
            ],
        },
    ]
}

MPA_DISABLED_ERROR = (
    '{"errors": [{"code": "AEC_BAD_REQUEST", "message": "Multi-Party '
    'Authorization is not enabled on this cluster. Contact administrator '
    'for more information."}]}')
