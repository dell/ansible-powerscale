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
