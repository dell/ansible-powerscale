# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Mock PAPI responses for unit tests of the syslog server helper on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


def _papi_error_body(code, message, field=None):
    """Build a PAPI-shaped error body: ``{"errors": [...]}`` """
    error = {"code": code, "message": message}
    if field is not None:
        error["field"] = field
    return {"errors": [error]}


class MockSyslogServerApi:
    """Fixture data for `/platform/25/syslog/servers` responses."""

    COMMON_ARGS = {
        "onefs_host": "**.***.**.***",
        "port_no": "8080",
        "api_user": "admin",
        "api_password": "***",
        "verify_ssl": False,
    }

    CLUSTER_CONFIG_9_15 = {
        "onefs_version": {"release": "9.15.0.0", "build": "B_26_11_SOMETHING"},
    }

    CLUSTER_CONFIG_9_14 = {
        "onefs_version": {"release": "9.14.1.0", "build": "B_26_08_SOMETHING"},
    }

    CLUSTER_CONFIG_9_15_1 = {
        "onefs_version": {"release": "9.15.1.0", "build": "B_26_12_SOMETHING"},
    }

    SERVER_SPLUNK = {
        "name": "splunk",
        "host": "192.0.2.1",
        "port": 514,
        "rules": [],
    }

    SERVER_SPLUNK_WITH_RULES = {
        "name": "splunk",
        "host": "192.0.2.1",
        "port": 514,
        "rules": ["rule_a", "rule_b"],
    }

    SERVER_NO_PORT = {
        "name": "fqdn_server",
        "host": "syslog.example.com",
        "rules": [],
    }

    # The collection endpoint (`GET /platform/25/syslog/servers`) returns a
    # list of plain server-name strings, not full objects -- confirmed
    # against a live OneFS 9.15.0.0 cluster. Only the single-item endpoint
    # (`GET .../servers/{name}`, see SERVER_GET_RESPONSE) returns full
    # objects.
    SERVERS_LIST_RESPONSE = {
        "servers": [SERVER_SPLUNK["name"], SERVER_NO_PORT["name"]],
    }

    SERVERS_EMPTY_RESPONSE = {"servers": []}

    SERVER_GET_RESPONSE = {"servers": [SERVER_SPLUNK]}

    SCHEMA_ERROR_BODY = _papi_error_body(
        "AEC_BAD_REQUEST", "Field is invalid", field="host")

    BUSINESS_ERROR_BODY = _papi_error_body(
        "AEC_CONFLICT", "The object already exists")

    PATH_NOT_FOUND_BODY = {"errors": [
        {"code": "AEC_NOT_FOUND", "message": "Path not found."}]}

    SERVER_NOT_FOUND_BODY = {"errors": [
        {"code": "AEC_NOT_FOUND",
         "message": "Unable to find object: splunk"}]}
