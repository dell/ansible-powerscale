# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit tests for the shared syslog helper (plugins/module_utils/storage/dell/shared_library/syslog.py)"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import copy
import io
import json

import pytest
from mock.mock import MagicMock, patch

from ansible.module_utils.six.moves.urllib.error import HTTPError, URLError

from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell.shared_library \
    import syslog
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_syslog_server_api \
    import MockSyslogServerApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_syslog_rule_api \
    import MockSyslogRuleApi

SYSLOG_PATH = (
    "ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell."
    "shared_library.syslog"
)


def make_http_error(code, body_dict):
    """Build an HTTPError carrying a JSON-encoded PAPI error body."""
    body_bytes = json.dumps(body_dict).encode('utf-8')
    fp = io.BytesIO(body_bytes)
    message = body_dict.get("errors", [{}])[0].get("message", "Error") \
        if body_dict.get("errors") else "Error"
    return HTTPError(
        url='https://cluster.example.com/platform/25/syslog/servers',
        code=code, msg=message, hdrs=None, fp=fp)


def make_module(password="super-secret-password"):
    module = MagicMock()
    module.params = copy.deepcopy(MockSyslogServerApi.COMMON_ARGS)
    module.params['api_password'] = password
    return module


# ---------------------------------------------------------------------------
# Phase 1: PAPI access and error handling
# ---------------------------------------------------------------------------

class TestSyslogApiAccess:

    def test_list_servers_success(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.return_value.read.return_value = json.dumps(
                MockSyslogServerApi.SERVERS_LIST_RESPONSE).encode('utf-8')
            servers = api.list_servers()
        assert servers == MockSyslogServerApi.SERVERS_LIST_RESPONSE['servers']
        assert mock_open_url.call_args.kwargs['method'] == 'GET'

    def test_create_server_success_201(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.return_value.read.return_value = b''
            result = api.create_server({"name": "splunk", "host": "10.1.2.3"})
        assert result == {}
        assert mock_open_url.call_args.kwargs['method'] == 'POST'

    def test_delete_server_success_204(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.return_value.read.return_value = b''
            result = api.delete_server("splunk")
        assert result == {}
        assert mock_open_url.call_args.kwargs['method'] == 'DELETE'

    def test_delete_server_rules_cascade_404_is_noop(self):
        """The cascade endpoint 404s when there are no rules -- treat as a
        no-op success (D-09)."""
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = make_http_error(
                404, MockSyslogServerApi.SERVER_NOT_FOUND_BODY)
            result = api.delete_server_rules("splunk")
        assert result == {}

    def test_schema_error_raises_with_code_field_message(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = make_http_error(
                400, MockSyslogServerApi.SCHEMA_ERROR_BODY)
            with pytest.raises(syslog.SyslogApiError) as exc_info:
                api.create_server({"name": "bad"})
        err = exc_info.value
        assert err.code == "AEC_BAD_REQUEST"
        assert err.field == "host"
        assert err.message == "Field is invalid"

    def test_business_error_without_field(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = make_http_error(
                409, MockSyslogServerApi.BUSINESS_ERROR_BODY)
            with pytest.raises(syslog.SyslogApiError) as exc_info:
                api.create_server({"name": "splunk"})
        err = exc_info.value
        assert err.code == "AEC_CONFLICT"
        assert err.field is None
        assert err.message == "The object already exists"

    def test_connectivity_failure_names_host_no_change(self):
        module = make_module()
        api = syslog.SyslogApi(module)
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = URLError("timed out")
            with pytest.raises(syslog.SyslogConnectivityError) as exc_info:
                api.list_servers()
        assert module.params['onefs_host'] in str(exc_info.value)

    def test_list_rules_success(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.return_value.read.return_value = json.dumps(
                MockSyslogRuleApi.RULES_LIST_RESPONSE).encode('utf-8')
            rules = api.list_rules()
        assert rules == MockSyslogRuleApi.RULES_LIST_RESPONSE['rules']

    def test_get_rule_not_found_returns_none(self):
        """Live-verified against OneFS 9.15.0.0: GET /rules/{name} for an
        unknown rule returns HTTP 404 (AEC_NOT_FOUND), not a 200 with an
        empty `rules` list."""
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = make_http_error(
                404, MockSyslogRuleApi.RULE_NOT_FOUND_BODY)
            rule = api.get_rule("missing")
        assert rule is None

    def test_get_rule_other_platform_error_propagates(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = make_http_error(
                500, {"errors": [{"code": "AEC_INTERNAL_ERROR",
                                  "message": "Internal server error"}]})
            with pytest.raises(syslog.SyslogApiError):
                api.get_rule("rule1")

    def test_create_rule_success(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.return_value.read.return_value = b''
            api.create_rule(MockSyslogRuleApi.RULE_TO_SERVER)
        assert mock_open_url.call_args.kwargs['method'] == 'POST'

    def test_delete_rule_success(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.return_value.read.return_value = b''
            api.delete_rule("rule1")
        assert mock_open_url.call_args.kwargs['method'] == 'DELETE'

    def test_get_server_not_found_returns_none(self):
        """Live-verified against OneFS 9.15.0.0: GET /servers/{name} for an
        unknown server returns HTTP 404 (AEC_NOT_FOUND), not a 200 with an
        empty `servers` list."""
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = make_http_error(
                404, MockSyslogServerApi.SERVER_NOT_FOUND_BODY)
            server = api.get_server("missing")
        assert server is None

    def test_get_server_other_platform_error_propagates(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = make_http_error(
                500, {"errors": [{"code": "AEC_INTERNAL_ERROR",
                                  "message": "Internal server error"}]})
            with pytest.raises(syslog.SyslogApiError):
                api.get_server("splunk")

    def test_delete_server_rules_reraises_non_404_error(self):
        """A genuine cascade failure (not a 'no rules' 404) must surface,
        not be swallowed."""
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = make_http_error(
                500, {"errors": [{"code": "AEC_INTERNAL_ERROR",
                                  "message": "Internal server error"}]})
            with pytest.raises(syslog.SyslogApiError):
                api.delete_server_rules("splunk")

    def test_unparseable_body_falls_back_to_raw_text(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            fp = io.BytesIO(b"not json")
            mock_open_url.side_effect = HTTPError(
                url='https://cluster.example.com/platform/25/syslog/servers',
                code=500, msg='Error', hdrs=None, fp=fp)
            with pytest.raises(syslog.SyslogApiError) as exc_info:
                api.list_servers()
        assert "not json" in exc_info.value.message

    def test_empty_body_defaults_to_unknown_error(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            fp = io.BytesIO(b"")
            mock_open_url.side_effect = HTTPError(
                url='https://cluster.example.com/platform/25/syslog/servers',
                code=500, msg='Error', hdrs=None, fp=fp)
            with pytest.raises(syslog.SyslogApiError) as exc_info:
                api.list_servers()
        assert exc_info.value.message == "Unknown error"


# ---------------------------------------------------------------------------
# Phase 2: OneFS 9.15 version gate
# ---------------------------------------------------------------------------

class TestVersionGate:

    def test_9_15_or_later_proceeds(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.return_value.read.return_value = json.dumps(
                MockSyslogServerApi.CLUSTER_CONFIG_9_15).encode('utf-8')
            api.assert_onefs_915_or_later()
        assert api._version_checked is True

    def test_9_15_1_proceeds(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.return_value.read.return_value = json.dumps(
                MockSyslogServerApi.CLUSTER_CONFIG_9_15_1).encode('utf-8')
            api.assert_onefs_915_or_later()
        assert api._version_checked is True

    def test_below_9_15_fails_with_minimum_version_message(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.return_value.read.return_value = json.dumps(
                MockSyslogServerApi.CLUSTER_CONFIG_9_14).encode('utf-8')
            with pytest.raises(syslog.SyslogVersionError) as exc_info:
                api.assert_onefs_915_or_later()
        assert "9.15" in str(exc_info.value)

    def test_syslog_endpoint_404_path_not_found_maps_to_version_error(self):
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = make_http_error(
                404, MockSyslogServerApi.PATH_NOT_FOUND_BODY)
            with pytest.raises(syslog.SyslogVersionError) as exc_info:
                api.list_servers()
        assert exc_info.value.args[0] == syslog.MIN_VERSION_MESSAGE

    def test_gate_result_is_cached_per_instance(self):
        """The gate reads the cluster config once per module invocation."""
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.return_value.read.return_value = json.dumps(
                MockSyslogServerApi.CLUSTER_CONFIG_9_15).encode('utf-8')
            api.assert_onefs_915_or_later()
            api.assert_onefs_915_or_later()
        assert mock_open_url.call_count == 1

    def test_gate_tolerates_platform_error_on_cluster_config(self):
        """A platform error reading cluster config is not a version-gate
        failure -- the caller's own request will surface it."""
        api = syslog.SyslogApi(make_module())
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = make_http_error(
                500, {"errors": [{"code": "AEC_INTERNAL_ERROR",
                                  "message": "Internal server error"}]})
            api.assert_onefs_915_or_later()
        assert api._version_checked is True

    def test_gate_runs_identically_in_check_mode(self):
        """The gate itself has no check-mode branch -- it always reads the
        cluster config, in check mode or real mode."""
        module = make_module()
        module.check_mode = True
        api = syslog.SyslogApi(module)
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.return_value.read.return_value = json.dumps(
                MockSyslogServerApi.CLUSTER_CONFIG_9_14).encode('utf-8')
            with pytest.raises(syslog.SyslogVersionError):
                api.assert_onefs_915_or_later()
        assert mock_open_url.called


# ---------------------------------------------------------------------------
# Phase 3: Input validation and Safe Path Validation
# ---------------------------------------------------------------------------

class TestNameValidation:

    @pytest.mark.parametrize("name", ["splunk", "a", "a" * 255, "server_1"])
    def test_valid_names_accepted(self, name):
        assert syslog.validate_name(name) == []

    def test_empty_name_rejected(self):
        assert syslog.validate_name("") != []

    def test_over_long_name_rejected(self):
        assert syslog.validate_name("a" * 256) != []

    def test_hyphenated_name_rejected(self):
        errors = syslog.validate_name("my-server")
        assert errors
        assert "name" in errors[0]

    def test_non_string_name_rejected(self):
        assert syslog.validate_name(None) != []
        assert syslog.validate_name(123) != []

    def test_control_characters_in_name_rejected(self):
        errors = syslog.validate_name("bad\x00name")
        assert errors
        assert "control characters" in errors[0]


class TestHostValidation:

    @pytest.mark.parametrize("host", [
        "10.1.2.3", "syslog.example.com", "::1234",
        "2001:db8::1", "a.io",
    ])
    def test_valid_hosts_accepted(self, host):
        assert syslog.validate_host(host) == []

    @pytest.mark.parametrize("host", [
        "", "a", "not a host", "nodottld", "10.1.2.3.4.5.6.7.8.9.10"])
    def test_malformed_hosts_rejected(self, host):
        assert syslog.validate_host(host) != []

    def test_non_string_host_rejected(self):
        assert syslog.validate_host(None) != []

    def test_control_characters_in_host_rejected(self):
        errors = syslog.validate_host("bad\x00host.com")
        assert errors
        assert "control characters" in errors[0]


class TestPortValidation:

    @pytest.mark.parametrize("port", [0, 514, 65535])
    def test_valid_ports_accepted(self, port):
        assert syslog.validate_port(port) == []

    @pytest.mark.parametrize("port", [-1, 65536, "514", 514.5, True])
    def test_invalid_ports_rejected(self, port):
        assert syslog.validate_port(port) != []


class TestTagDestinationValidation:

    def test_valid_tag_accepted(self):
        assert syslog.validate_tag_or_non_path_destination("auth-events", "tag") == []

    def test_over_length_rejected(self):
        assert syslog.validate_tag_or_non_path_destination("a" * 256, "tag") != []

    def test_whitespace_rejected(self):
        errors = syslog.validate_tag_or_non_path_destination("my tag", "tag")
        assert errors
        assert "whitespace" in errors[0]

    def test_empty_tag_rejected(self):
        assert syslog.validate_tag_or_non_path_destination("", "tag") != []

    def test_control_characters_in_tag_rejected(self):
        errors = syslog.validate_tag_or_non_path_destination("bad\x00tag", "tag")
        assert errors
        assert "control characters" in errors[0]


class TestSelectorsValidation:

    def test_valid_selectors_accepted(self):
        selectors = [{"facility": "*", "severity": "error"}]
        assert syslog.validate_selectors(selectors) == []

    def test_empty_selectors_rejected(self):
        assert syslog.validate_selectors([]) != []

    def test_over_count_selectors_rejected(self):
        selectors = [{"facility": "*", "severity": "error"}] * 1025
        assert syslog.validate_selectors(selectors) != []

    def test_max_count_selectors_accepted(self):
        selectors = [{"facility": "*", "severity": "error"}] * 1024
        assert syslog.validate_selectors(selectors) == []

    def test_unknown_facility_rejected(self):
        selectors = [{"facility": "bogus", "severity": "error"}]
        errors = syslog.validate_selectors(selectors)
        assert errors
        assert "facility" in errors[0]

    def test_unknown_severity_rejected(self):
        selectors = [{"facility": "*", "severity": "fatal"}]
        errors = syslog.validate_selectors(selectors)
        assert errors
        assert "severity" in errors[0]

    def test_qualifier_validated_when_supplied(self):
        selectors = [{"facility": "*", "severity": "error",
                      "qualifier": "not_a_qualifier"}]
        errors = syslog.validate_selectors(selectors)
        assert errors
        assert "qualifier" in errors[0]

    def test_qualifier_optional(self):
        selectors = [{"facility": "*", "severity": "error"}]
        assert syslog.validate_selectors(selectors) == []


class TestSafePathValidation:

    def test_valid_file_destination_accepted(self):
        assert syslog.validate_safe_path("/var/log/my_app.log") == []

    def test_path_traversal_rejected(self):
        errors = syslog.validate_safe_path("/var/log/../tmp/x.log")
        assert errors
        assert "traversal" in errors[0]

    def test_prefix_look_alike_rejected(self):
        errors = syslog.validate_safe_path("/var/logx.log")
        assert errors
        assert "prefix" in errors[0]

    def test_directory_destination_trailing_slash_rejected(self):
        assert syslog.validate_safe_path("/var/log/") != []

    def test_directory_destination_bare_rejected(self):
        assert syslog.validate_safe_path("/var/log") != []

    def test_whitespace_in_destination_rejected(self):
        errors = syslog.validate_safe_path("/var/log/my file.log")
        assert errors
        assert "whitespace" in errors[0]

    def test_control_characters_rejected(self):
        errors = syslog.validate_safe_path("/var/log/my\x00file.log")
        assert errors
        assert "control characters" in errors[0]

    def test_destination_dispatches_to_safe_path_for_slash(self):
        assert syslog.validate_destination("/var/log/app.log") == []
        assert syslog.validate_destination("/var/logx.log") != []

    def test_destination_dispatches_to_tag_rules_for_server_name(self):
        assert syslog.validate_destination("splunk") == []
        assert syslog.validate_destination("my server") != []


class TestValidationAggregator:

    def test_aggregates_all_failures(self):
        with pytest.raises(syslog.SyslogValidationError) as exc_info:
            syslog.validate_fields([
                lambda: syslog.validate_name("bad name"),
                lambda: syslog.validate_host(""),
            ])
        assert len(exc_info.value.errors) == 2

    def test_no_errors_does_not_raise(self):
        syslog.validate_fields([
            lambda: syslog.validate_name("splunk"),
            lambda: syslog.validate_host("10.1.2.3"),
        ])


# ---------------------------------------------------------------------------
# Phase 4: Comparison helpers for idempotency
# ---------------------------------------------------------------------------

class TestComparisonHelpers:

    def test_severity_alias_equal(self):
        assert syslog.severity_alias_equal("err", "error") is True
        assert syslog.severity_alias_equal("warn", "warning") is True
        assert syslog.severity_alias_equal("error", "warning") is False

    def test_omitted_qualifier_treated_as_equal_to(self):
        desired = [{"facility": "*", "severity": "error"}]
        current = [{"facility": "*", "severity": "error",
                   "qualifier": "equal_to"}]
        assert syslog.selectors_equal(desired, current) is True

    def test_selector_list_order_insensitive(self):
        desired = [
            {"facility": "auth", "severity": "warning"},
            {"facility": "*", "severity": "error"},
        ]
        current = [
            {"facility": "*", "severity": "error"},
            {"facility": "auth", "severity": "warning"},
        ]
        assert syslog.selectors_equal(desired, current) is True

    def test_selector_list_different_counts_not_equal(self):
        desired = [{"facility": "*", "severity": "error"}]
        current = [
            {"facility": "*", "severity": "error"},
            {"facility": "auth", "severity": "warning"},
        ]
        assert syslog.selectors_equal(desired, current) is False

    def test_host_comparison_exact_case_sensitive(self):
        assert syslog.hosts_equal("syslog.example.com", "syslog.example.com") is True
        assert syslog.hosts_equal("SYSLOG.example.com", "syslog.example.com") is False

    def test_omitted_port_different_from_stored(self):
        assert syslog.ports_equal(None, 514) is False
        assert syslog.ports_equal(514, None) is False

    def test_both_omitted_ports_equal(self):
        assert syslog.ports_equal(None, None) is True

    def test_matching_ports_equal(self):
        assert syslog.ports_equal(514, 514) is True


# ---------------------------------------------------------------------------
# Phase 5: Credential protection and coverage
# ---------------------------------------------------------------------------

class TestCredentialProtection:

    def test_no_log_declared_on_api_password(self):
        params = utils_get_powerscale_management_host_parameters()
        assert params['api_password'].get('no_log') is True

    def test_authentication_failure_does_not_leak_password(self):
        secret = "super-secret-password"  # pragma: allowlist secret
        module = make_module(password=secret)
        api = syslog.SyslogApi(module)
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = make_http_error(
                401, {"errors": [{"code": "AEC_UNAUTHORIZED",
                                  "message": "Invalid credentials"}]})
            with pytest.raises(syslog.SyslogApiError) as exc_info:
                api.list_servers()
        assert secret not in str(exc_info.value)
        assert secret not in (exc_info.value.message or "")

    def test_connectivity_error_does_not_leak_password(self):
        secret = "super-secret-password"  # pragma: allowlist secret
        module = make_module(password=secret)
        api = syslog.SyslogApi(module)
        with patch(f"{SYSLOG_PATH}.open_url") as mock_open_url:
            mock_open_url.side_effect = URLError("timed out")
            with pytest.raises(syslog.SyslogConnectivityError) as exc_info:
                api.list_servers()
        assert secret not in str(exc_info.value)

    def test_validation_error_does_not_echo_secret_values(self):
        with pytest.raises(syslog.SyslogValidationError) as exc_info:
            syslog.validate_fields([
                lambda: syslog.validate_host(""),
            ])
        assert "super-secret-password" not in str(exc_info.value)


def utils_get_powerscale_management_host_parameters():
    from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
        import utils
    return utils.get_powerscale_management_host_parameters()
