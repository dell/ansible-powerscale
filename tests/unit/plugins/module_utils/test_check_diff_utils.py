# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the shared check/diff utility on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import check_diff_utils


class TestComputeDiff:
    """Story-74631-part1 AC-005: compute_diff() returns only differing keys."""

    def test_compute_diff_returns_only_differing_keys(self):
        before = {"min_protocol": "NFSv3", "max_protocol": "NFSv4", "enabled": True}
        after = {"min_protocol": "NFSv4", "max_protocol": "NFSv4_1", "enabled": True}

        diff = check_diff_utils.compute_diff(before, after)

        assert diff["before"] == {"min_protocol": "NFSv3", "max_protocol": "NFSv4"}
        assert diff["after"] == {"min_protocol": "NFSv4", "max_protocol": "NFSv4_1"}
        assert "enabled" not in diff["before"]
        assert "enabled" not in diff["after"]

    def test_compute_diff_identical_states_returns_empty(self):
        before = {"min_protocol": "NFSv4", "enabled": True}
        after = {"min_protocol": "NFSv4", "enabled": True}

        diff = check_diff_utils.compute_diff(before, after)

        assert diff == {"before": {}, "after": {}}

    def test_compute_diff_excludes_keys(self):
        before = {"user_name": "admin", "password": "secret123"}
        after = {"user_name": "admin", "password": "newsecret"}

        diff = check_diff_utils.compute_diff(before, after, exclude_keys=["password"])

        assert "password" not in diff["before"]
        assert "password" not in diff["after"]
        assert diff["before"] == {}
        assert diff["after"] == {}

    def test_compute_diff_create_and_delete_shapes(self):
        desired = {"name": "testzone", "path": "/ifs/testzone"}

        create_diff = check_diff_utils.compute_diff({}, desired)
        assert create_diff["before"] == {}
        assert create_diff["after"] == desired

        delete_diff = check_diff_utils.compute_diff(desired, {})
        assert delete_diff["before"] == desired
        assert delete_diff["after"] == {}

    def test_compute_diff_does_not_mutate_inputs(self):
        before = {"a": 1, "b": 2}
        after = {"a": 1, "b": 3}
        before_copy = dict(before)
        after_copy = dict(after)

        check_diff_utils.compute_diff(before, after, exclude_keys=["a"])

        assert before == before_copy
        assert after == after_copy

    def test_compute_diff_handles_none_exclude_keys(self):
        diff = check_diff_utils.compute_diff({"a": 1}, {"a": 2}, exclude_keys=None)

        assert diff == {"before": {"a": 1}, "after": {"a": 2}}

    def test_compute_diff_handles_none_states(self):
        diff = check_diff_utils.compute_diff(None, {"a": 1})

        assert diff == {"before": {}, "after": {"a": 1}}


class TestNoLogKeys:
    """Story-74631-part1 NFR-4: baseline no_log secret guardrail."""

    def test_no_log_keys_returns_only_flagged_parameters(self):
        argument_spec = {
            "user_name": {"type": "str"},
            "password": {"type": "str", "no_log": True},
            "privacy_password": {"type": "str", "no_log": True},
            "enabled": {"type": "bool"},
        }

        keys = check_diff_utils.no_log_keys(argument_spec)

        assert set(keys) == {"password", "privacy_password"}

    def test_no_log_keys_returns_empty_list_when_none_flagged(self):
        argument_spec = {
            "user_name": {"type": "str"},
            "enabled": {"type": "bool"},
        }

        keys = check_diff_utils.no_log_keys(argument_spec)

        assert keys == []

    def test_no_log_keys_handles_empty_spec(self):
        assert check_diff_utils.no_log_keys({}) == []

    def test_no_log_keys_ignores_suboptions_without_crashing(self):
        argument_spec = {
            "sdc": {
                "type": "list",
                "elements": "dict",
                "options": {
                    "access_mode": {"type": "str"},
                },
            },
            "password": {"type": "str", "no_log": True},
        }

        keys = check_diff_utils.no_log_keys(argument_spec)

        assert keys == ["password"]


class TestNormalizeState:
    """Story-74631-part2 AC-009 / ER FR-1.2: state normalization."""

    def test_normalize_list_ordering(self):
        before = {"servers": ["b.ntp.org", "a.ntp.org"]}
        after = {"servers": ["a.ntp.org", "b.ntp.org"]}

        diff = check_diff_utils.compute_diff(before, after)

        assert diff == {"before": {}, "after": {}}

    def test_normalize_type_coercion_string_int(self):
        diff = check_diff_utils.compute_diff({"port": "8080"}, {"port": 8080})

        assert diff == {"before": {}, "after": {}}

    def test_normalize_type_coercion_string_bool(self):
        diff = check_diff_utils.compute_diff({"enabled": "true"}, {"enabled": True})

        assert diff == {"before": {}, "after": {}}

        diff2 = check_diff_utils.compute_diff({"enabled": "false"}, {"enabled": False})

        assert diff2 == {"before": {}, "after": {}}

    def test_normalize_none_vs_missing_key(self):
        before = {"home_directory": None, "shell": "/bin/zsh"}
        after = {"shell": "/bin/zsh"}

        diff = check_diff_utils.compute_diff(before, after)

        assert diff == {"before": {}, "after": {}}

    def test_normalize_does_not_mask_real_differences(self):
        before = {"port": "8080", "servers": ["a", "b"]}
        after = {"port": 9090, "servers": ["b", "c"]}

        diff = check_diff_utils.compute_diff(before, after)

        assert diff["before"] == {"port": "8080", "servers": ["a", "b"]}
        assert diff["after"] == {"port": 9090, "servers": ["b", "c"]}

    def test_normalize_state_sorts_lists(self):
        assert check_diff_utils.normalize_state(["b", "a"]) == ["a", "b"]

    def test_normalize_state_coerces_string_int(self):
        assert check_diff_utils.normalize_state("8080") == 8080

    def test_normalize_state_coerces_string_bool_case_insensitive(self):
        assert check_diff_utils.normalize_state("True") is True
        assert check_diff_utils.normalize_state("FALSE") is False

    def test_normalize_state_leaves_plain_strings_alone(self):
        assert check_diff_utils.normalize_state("NFSv4") == "NFSv4"

    def test_normalize_state_recurses_into_dicts(self):
        value = {"a": "8080", "b": ["y", "x"]}

        assert check_diff_utils.normalize_state(value) == {"a": 8080, "b": ["x", "y"]}

    def test_normalize_state_handles_unsortable_list_gracefully(self):
        value = [{"name": "a"}, {"name": "b"}]

        result = check_diff_utils.normalize_state(value)

        assert len(result) == 2


class TestFilterSecrets:
    """Story-74631-part2 AC-008 / ER FR-1.1 S3, NFR-3: secret redaction for
    logs and error messages (independent of compute_diff()'s exclude_keys)."""

    def test_filter_secrets_removes_keys(self):
        params = {"user_name": "admin", "password": "secret123"}

        filtered = check_diff_utils.filter_secrets(params, ["password"])

        assert filtered == {"user_name": "admin"}

    def test_filter_secrets_nested_dicts(self):
        params = {
            "name": "snmp_v3",
            "auth": {"user_name": "admin", "privacy_password": "secret"},
        }

        filtered = check_diff_utils.filter_secrets(params, ["privacy_password"])

        assert filtered == {"name": "snmp_v3", "auth": {"user_name": "admin"}}

    def test_filter_secrets_nested_list_of_dicts(self):
        params = {
            "keys": [
                {"user": "a", "secret_key": "s1"},
                {"user": "b", "secret_key": "s2"},
            ]
        }

        filtered = check_diff_utils.filter_secrets(params, ["secret_key"])

        assert filtered == {"keys": [{"user": "a"}, {"user": "b"}]}

    def test_filter_secrets_does_not_mutate_input(self):
        params = {"user_name": "admin", "password": "secret123"}
        params_copy = dict(params)

        check_diff_utils.filter_secrets(params, ["password"])

        assert params == params_copy

    def test_filter_secrets_handles_none_params(self):
        assert check_diff_utils.filter_secrets(None, ["password"]) == {}

    def test_filter_secrets_handles_none_keys(self):
        params = {"user_name": "admin"}

        assert check_diff_utils.filter_secrets(params, None) == params
