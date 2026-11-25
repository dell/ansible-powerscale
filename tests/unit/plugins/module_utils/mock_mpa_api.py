# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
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

REQUEST_INFO_ARGS = dict(BASE_ARGS, request_id=None, status=None, action=None,
                         service=None, created_by=None, request_for=None,
                         zone=None, limit=None)

REQUEST_PENDING = {
    "id": "req-1001", "action": "apply_hardening", "service": "hardening",
    "status": "pending", "created_by": "root", "request_for": "root",
    "creation_time": 1700001000, "last_update_time": 1700001000,
    "zone_id": 1, "resource_type": "profile",
    "resource_ids": ["root-lockdown"], "system_created": False,
    "action_payload": [{"key": "profile", "value": "root-lockdown"}],
}

REQUEST_APPROVED = dict(REQUEST_PENDING, id="req-1002", status="approved",
                        created_by="alice", last_update_time=1700002000)

REQUESTS = {"requests": [REQUEST_PENDING, REQUEST_APPROVED],
            "resume": None, "total": 2}

REQUEST_DETAIL = {"requests": [dict(
    REQUEST_APPROVED, cluster_guid="0050569842f35139",
    approvals=[{"approver_id": "bob", "approved": True,
                "approval_valid_before": 1700600000,
                "comments": "ok"}])]}

REQUEST_NOT_FOUND_ERROR = (
    '{"errors": [{"code": "AEC_NOT_FOUND", "message": "MPA request '
    'req-9999 not found"}]}')

REQUEST_ARGS = dict(BASE_ARGS, api_user="root", action=None, service=None,
                    resource_type=None, resource_ids=None, request_for=None,
                    action_payload=None, zone=None, request_id=None,
                    state="present", mpa_wait_for_approval=False,
                    mpa_wait_timeout=600)

HARDENING_METADATA = {"privileged-actions-metadata": [
    PRIVILEGE_ACTION_METADATA["privileged-actions-metadata"][1]]}
SNAPSHOT_METADATA = {"privileged-actions-metadata": [
    PRIVILEGE_ACTION_METADATA["privileged-actions-metadata"][0]]}

# A pending privileged action, in the OneFS wording published by Dell
# (see test_mpa_handler). The request ID format is 'paareq' + 16 hex.
MPA_REQUEST_ID = 'paareq43d57a6172a16de8'
MPA_PENDING_FMT = (
    '{"errors": [{"code": "AEC_FORBIDDEN", "message": "%s is a privileged '
    'action. A request %s to perform this action is pending approval. Check '
    'Multi-Party Authorization to view the status of the request."}]}')
MPA_PENDING_MSG = 'MPA request %s is pending: approval is required before ' \
                  'this operation can run' % MPA_REQUEST_ID


# Real reply captured on OneFS 9.16.0.0 (POST /platform/23/mpa/trust-anchors
# with MPA enabled and no approved request), kept byte for byte: PAPI pretty
# prints the JSON with a space before each colon. The request ID is real.
LIVE_PENDING_REQUEST_ID = 'paareqaebaf76b4c5c5c50'
LIVE_PENDING_BODY = (
    '{\n"errors" : \n[\n{\n"code" : "AEC_FORBIDDEN",\n'
    '"message" : "Upload Trust Anchor is a privileged action. A request '
    'paareqaebaf76b4c5c5c50 to perform this action is pending approval. '
    'Check Multi-Party Authorization to view status of the request."\n'
    '}\n]\n}\n')


def mpa_pending_body(action='Delete Snapshot', request_id=MPA_REQUEST_ID):
    return MPA_PENDING_FMT % (action, request_id)


def mpa_request_status(status, request_id=MPA_REQUEST_ID):
    return {'requests': [{'id': request_id, 'status': status}]}
