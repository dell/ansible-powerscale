# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Mock PAPI responses for unit tests of the syslog rule helper on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type


def _papi_error_body(code, message, field=None):
    """Build a PAPI-shaped error body: ``{"errors": [...]}`` """
    error = {"code": code, "message": message}
    if field is not None:
        error["field"] = field
    return {"errors": [error]}


class MockSyslogRuleApi:
    """Fixture data for `/platform/25/syslog/rules` responses."""

    RULE_TO_SERVER = {
        "name": "rule1",
        "selectors": [{"facility": "*", "severity": "error"}],
        "tag": None,
        "destination": "splunk",
    }

    RULE_TO_FILE = {
        "name": "rule2",
        "selectors": [{"facility": "auth", "severity": "warning",
                      "qualifier": "equal_to"}],
        "tag": "auth-events",
        "destination": "/var/log/auth_events.log",
    }

    RULES_LIST_RESPONSE = {"rules": [RULE_TO_SERVER, RULE_TO_FILE]}

    RULES_EMPTY_RESPONSE = {"rules": []}

    RULE_GET_RESPONSE = {"rules": [RULE_TO_SERVER]}

    SCHEMA_ERROR_BODY = _papi_error_body(
        "AEC_BAD_REQUEST", "Field is invalid", field="selectors")

    BUSINESS_ERROR_BODY = _papi_error_body(
        "AEC_CONFLICT", "The object already exists")

    PATH_NOT_FOUND_BODY = {"errors": [
        {"code": "AEC_NOT_FOUND", "message": "Path not found."}]}

    RULE_NOT_FOUND_BODY = {"errors": [
        {"code": "AEC_NOT_FOUND", "message": "Unable to find object: rule1"}]}

    METHOD_NOT_ALLOWED_BODY = {"errors": [
        {"code": "AEC_METHOD_NOT_ALLOWED",
         "message": "The requested method is not supported."}]}
