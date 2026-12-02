# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for Job Type module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
from mock.mock import MagicMock
from ansible.module_utils.common.arg_spec import ArgumentSpecValidator
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.job_type \
    import JobType, get_job_type_parameters
from ansible_collections.dellemc.powerscale.plugins.modules.job_type \
    import get_raw_module_args as real_get_raw_module_args
from ansible_collections.dellemc.powerscale.tests.unit.plugins.\
    module_utils import mock_job_type_api as MockJobTypeApi
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .mock_sdk_response \
    import MockSDKResponse
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .mock_api_exception \
    import MockApiException
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .shared_library.powerscale_unit_base \
    import PowerScaleUnitBase


def validate_args(args):
    """Run the module argument spec validation used by AnsibleModule."""
    return ArgumentSpecValidator(get_job_type_parameters()).validate(args)


class TestJobType(PowerScaleUnitBase):
    get_module_args = MockJobTypeApi.COMMON_ARGS

    @pytest.fixture
    def module_object(self):
        return JobType

    @pytest.fixture(autouse=True)
    def raw_args(self, mocker):
        """Raw module args as sent by Ansible; None means 'not available'."""
        return mocker.patch(MockJobTypeApi.MODULE_PATH + '.get_raw_module_args',
                            return_value=None)

    @pytest.fixture(autouse=True)
    def onefs_version(self, mocker):
        """OneFS 9.14 (pre-v26, SDK transport) unless a test says otherwise."""
        return mocker.patch(MockJobTypeApi.MODULE_PATH +
                            '.JobType.get_onefs_version',
                            return_value=(9, 14))

    def use_v26(self, module_mock, onefs_version, *details):
        """Switch to OneFS 9.15 and queue platform/26 GET responses."""
        onefs_version.return_value = (9, 15)
        responses = [MockJobTypeApi.types_response(d) for d in details]
        module_mock.job_api.api_client.call_api = MagicMock(
            side_effect=lambda path, method, *a, **k:
                responses.pop(0) if method == 'GET' else None)
        return module_mock.job_api.api_client.call_api

    @pytest.fixture(autouse=True)
    def diff_off(self, powerscale_module_mock):
        """Diff mode is off unless a test turns it on."""
        powerscale_module_mock.module._diff = False

    def set_get_responses(self, module_mock, *details):
        module_mock.job_api.get_job_type = MagicMock(
            side_effect=[MockSDKResponse(MockJobTypeApi.types_response(d))
                         for d in details])

    def put_body(self, module_mock):
        return module_mock.job_api.update_job_type.call_args[0][0]

    # -------------------------------------------------------------------------
    # Argument specification
    # -------------------------------------------------------------------------
    def test_argspec_job_type_id_required(self):
        result = validate_args({"state": "present"})
        assert 'job_type_id' in result.errors.msg

    def test_argspec_state_only_present(self):
        result = validate_args({"job_type_id": "FSAnalyze", "state": "absent"})
        assert 'state' in result.errors.msg
        assert 'present' in result.errors.msg

    def test_argspec_state_defaults_to_present(self):
        result = validate_args({"job_type_id": "FSAnalyze"})
        assert not result.errors.errors
        assert result.validated_parameters['state'] == 'present'

    # -------------------------------------------------------------------------
    # Core flow: GET -> PUT (only specified fields) -> GET read-back
    # -------------------------------------------------------------------------
    def test_put_body_contains_only_specified_fields(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"enabled": False})
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(),
                               MockJobTypeApi.job_type(enabled=False))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.job_api.update_job_type.assert_called_once()
        assert self.put_body(powerscale_module_mock) == {"enabled": False}
        assert powerscale_module_mock.job_api.update_job_type.call_args[0][1] == "FSAnalyze"

    def test_read_back_after_put(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"enabled": False})
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(),
                               MockJobTypeApi.job_type(enabled=False, priority=7))
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.job_api.get_job_type.call_count == 2
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['job_type_details'] == \
            MockJobTypeApi.job_type(enabled=False, priority=7)

    def test_no_put_when_already_matching(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"enabled": True})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is False
        assert exit_args['job_type_details'] == MockJobTypeApi.job_type()

    def test_get_job_type_failure(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"enabled": False})
        powerscale_module_mock.job_api.get_job_type = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(MockJobTypeApi.get_failed_msg(),
                                    invoke_perform_module=True)

    def test_get_job_type_empty_types(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"enabled": False})
        powerscale_module_mock.job_api.get_job_type = MagicMock(
            return_value=MockSDKResponse({"types": []}))
        self.capture_fail_json_call(MockJobTypeApi.not_found_msg(),
                                    invoke_perform_module=True)
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    def test_update_job_type_failure(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"enabled": False})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.job_api.update_job_type = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(MockJobTypeApi.modify_failed_msg(),
                                    invoke_perform_module=True)

    # -------------------------------------------------------------------------
    # Schedule (AC-001, AC-002, AC-003)
    # -------------------------------------------------------------------------
    def test_set_schedule_on_job_type_without_schedule(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args,
                               {"schedule": "every day at 11pm"})
        self.set_get_responses(
            powerscale_module_mock,
            MockJobTypeApi.job_type(),
            MockJobTypeApi.job_type(schedule="every day at 11:00pm"))
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == \
            {"schedule": "every day at 11pm"}
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        # The value returned is the platform-normalized one read back.
        assert exit_args['job_type_details']['schedule'] == \
            "every day at 11:00pm"

    def test_change_existing_schedule(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args,
                               {"schedule": "every day at 10pm"})
        self.set_get_responses(
            powerscale_module_mock,
            MockJobTypeApi.job_type(schedule="every day at 11:00pm"),
            MockJobTypeApi.job_type(schedule="every day at 10:00pm"))
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == \
            {"schedule": "every day at 10pm"}
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['job_type_details']['schedule'] == \
            "every day at 10:00pm"

    def test_clear_schedule_with_empty_string(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"schedule": ""})
        self.set_get_responses(
            powerscale_module_mock,
            MockJobTypeApi.job_type(schedule="every day at 11:00pm"),
            MockJobTypeApi.job_type(schedule=None))
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == {"schedule": None}
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['job_type_details']['schedule'] is None

    def test_clear_schedule_with_explicit_null(self, powerscale_module_mock,
                                               raw_args):
        raw_args.return_value = {"job_type_id": "FSAnalyze", "schedule": None}
        self.set_module_params(self.get_module_args, {"schedule": None})
        self.set_get_responses(
            powerscale_module_mock,
            MockJobTypeApi.job_type(schedule="every day at 11:00pm"),
            MockJobTypeApi.job_type(schedule=None))
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == {"schedule": None}
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['job_type_details']['schedule'] is None

    def test_clear_schedule_already_clear(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"schedule": ""})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is False

    def test_omitted_schedule_left_unchanged(self, powerscale_module_mock,
                                             raw_args):
        raw_args.return_value = {"job_type_id": "FSAnalyze", "enabled": False}
        self.set_module_params(self.get_module_args, {"enabled": False})
        self.set_get_responses(
            powerscale_module_mock,
            MockJobTypeApi.job_type(schedule="every day at 11:00pm"),
            MockJobTypeApi.job_type(schedule="every day at 11:00pm",
                                    enabled=False))
        powerscale_module_mock.perform_module_operation()
        assert 'schedule' not in self.put_body(powerscale_module_mock)

    def test_invalid_schedule_names_job_type_and_schedule(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args,
                               {"schedule": "not a schedule"})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.job_api.update_job_type = MagicMock(
            side_effect=MockApiException(400, "Invalid schedule"))
        self.capture_fail_json_call(
            MockJobTypeApi.invalid_schedule_msg("not a schedule"),
            invoke_perform_module=True)
        # Only the initial GET ran; nothing was read back as changed.
        assert powerscale_module_mock.job_api.get_job_type.call_count == 1

    # -------------------------------------------------------------------------
    # Enabled (AC-004, AC-005)
    # -------------------------------------------------------------------------
    @pytest.mark.parametrize("current, desired", [(True, False), (False, True)])
    def test_toggle_enabled(self, powerscale_module_mock, current, desired):
        self.set_module_params(self.get_module_args, {"enabled": desired})
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(enabled=current),
                               MockJobTypeApi.job_type(enabled=desired))
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == {"enabled": desired}
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['job_type_details']['enabled'] is desired

    @pytest.mark.parametrize("value", ["maybe", 2, "enable", [True]])
    def test_argspec_rejects_non_boolean_enabled(self, value):
        result = validate_args({"job_type_id": "FSAnalyze", "enabled": value})
        assert 'enabled' in result.errors.msg

    def test_explicit_null_enabled_fails_before_any_call(self, powerscale_module_mock,
                                                         raw_args):
        raw_args.return_value = {"job_type_id": "FSAnalyze", "enabled": None}
        self.set_module_params(self.get_module_args, {"enabled": None})
        powerscale_module_mock.job_api.get_job_type = MagicMock()
        self.capture_fail_json_call(MockJobTypeApi.null_enabled_msg(),
                                    invoke_perform_module=True)
        powerscale_module_mock.job_api.get_job_type.assert_not_called()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    # -------------------------------------------------------------------------
    # Priority (AC-006)
    # -------------------------------------------------------------------------
    def test_set_valid_priority(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"priority": 8})
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(),
                               MockJobTypeApi.job_type(priority=8))
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == {"priority": 8}
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['job_type_details']['priority'] == 8

    @pytest.mark.parametrize("value", [1, 10])
    def test_priority_range_bounds_accepted(self, powerscale_module_mock, value):
        self.set_module_params(self.get_module_args, {"priority": value})
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(),
                               MockJobTypeApi.job_type(priority=value))
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == {"priority": value}

    @pytest.mark.parametrize("value", [0, 11, -1])
    def test_priority_out_of_range(self, powerscale_module_mock, value):
        self.set_module_params(self.get_module_args, {"priority": value})
        powerscale_module_mock.job_api.get_job_type = MagicMock()
        self.capture_fail_json_call(MockJobTypeApi.priority_range_msg(value),
                                    invoke_perform_module=True)
        powerscale_module_mock.job_api.get_job_type.assert_not_called()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    @pytest.mark.parametrize("value", ["high", 5.5, "5.5"])
    def test_argspec_rejects_non_integer_priority(self, value):
        result = validate_args({"job_type_id": "FSAnalyze", "priority": value})
        assert 'priority' in result.errors.msg
        assert 'int' in result.errors.msg

    @pytest.mark.parametrize("value", [True, False])
    def test_boolean_priority_rejected(self, powerscale_module_mock, value):
        self.set_module_params(self.get_module_args, {"priority": value})
        powerscale_module_mock.job_api.get_job_type = MagicMock()
        self.capture_fail_json_call(
            "Invalid value for setting 'priority' of job type 'FSAnalyze'",
            invoke_perform_module=True)
        powerscale_module_mock.job_api.get_job_type.assert_not_called()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    def test_explicit_null_priority_fails(self, powerscale_module_mock, raw_args):
        raw_args.return_value = {"job_type_id": "FSAnalyze", "priority": None}
        self.set_module_params(self.get_module_args, {"priority": None})
        self.capture_fail_json_call(
            "Invalid value for setting 'priority' of job type 'FSAnalyze'",
            invoke_perform_module=True)
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    # -------------------------------------------------------------------------
    # Impact policy (AC-007)
    # -------------------------------------------------------------------------
    def set_policies(self, module_mock, *pages):
        module_mock.job_api.list_job_policies = MagicMock(
            side_effect=[MockSDKResponse(p) for p in
                         (pages or (MockJobTypeApi.POLICIES,))])

    def test_assign_existing_policy(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"policy": "MEDIUM"})
        self.set_policies(powerscale_module_mock)
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(),
                               MockJobTypeApi.job_type(policy="MEDIUM"))
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == {"policy": "MEDIUM"}
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['job_type_details']['policy'] == "MEDIUM"

    def test_lowercase_policy_normalized_in_put(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"policy": "off_hours"})
        self.set_policies(powerscale_module_mock)
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(),
                               MockJobTypeApi.job_type(policy="OFF_HOURS"))
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == {"policy": "OFF_HOURS"}

    def test_lowercase_policy_matching_current_is_no_change(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"policy": "low"})
        self.set_policies(powerscale_module_mock)
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is False

    def test_nonexistent_policy(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"policy": "NONEXISTENT"})
        self.set_policies(powerscale_module_mock)
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        self.capture_fail_json_call(
            MockJobTypeApi.unknown_policy_msg("NONEXISTENT"),
            invoke_perform_module=True)
        powerscale_module_mock.job_api.get_job_type.assert_called_once_with(
            "FSAnalyze")
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    def test_unknown_job_type_reported_before_unknown_policy(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args,
                               {"job_type_id": "FSAnalyse",
                                "policy": "NONEXISTENT"})
        powerscale_module_mock.job_api.list_job_policies = MagicMock()
        powerscale_module_mock.job_api.get_job_type = MagicMock(
            side_effect=MockApiException(404, "Job type FSAnalyse does not exist"))
        self.capture_fail_json_call(
            "Job type 'FSAnalyse' does not exist on the cluster.",
            invoke_perform_module=True)
        powerscale_module_mock.job_api.list_job_policies.assert_not_called()

    def test_policy_list_stops_on_repeated_resume_token(self, powerscale_module_mock):
        page = {"policies": [{"id": "LOW", "name": "LOW"}], "resume": "tok"}
        self.set_module_params(self.get_module_args, {"policy": "LOW"})
        self.set_policies(powerscale_module_mock, page, page, page)
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.job_api.list_job_policies.call_count == 2

    def test_policy_list_fetched_only_when_policy_specified(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"priority": 8})
        powerscale_module_mock.job_api.list_job_policies = MagicMock()
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(),
                               MockJobTypeApi.job_type(priority=8))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.job_api.list_job_policies.assert_not_called()

    def test_policy_list_follows_resume_token(self, powerscale_module_mock):
        page1 = {"policies": [{"id": "HIGH", "name": "HIGH"}], "resume": "tok"}
        page2 = {"policies": [{"id": "custom_1", "name": "Custom1"}],
                 "resume": None}
        self.set_module_params(self.get_module_args, {"policy": "custom1"})
        self.set_policies(powerscale_module_mock, page1, page2)
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(),
                               MockJobTypeApi.job_type(policy="custom_1"))
        powerscale_module_mock.perform_module_operation()
        calls = powerscale_module_mock.job_api.list_job_policies.call_args_list
        assert calls[1][1] == {"resume": "tok"}
        assert self.put_body(powerscale_module_mock) == {"policy": "custom_1"}

    def test_list_policies_failure(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"policy": "LOW"})
        powerscale_module_mock.job_api.list_job_policies = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(MockJobTypeApi.list_policies_failed_msg(),
                                    invoke_perform_module=True)

    def test_explicit_null_policy_fails(self, powerscale_module_mock, raw_args):
        raw_args.return_value = {"job_type_id": "FSAnalyze", "policy": None}
        self.set_module_params(self.get_module_args, {"policy": None})
        self.capture_fail_json_call(
            "Invalid value for setting 'policy' of job type 'FSAnalyze'",
            invoke_perform_module=True)

    # -------------------------------------------------------------------------
    # Identification (AC-008)
    # -------------------------------------------------------------------------
    def test_valid_identifier_retrieved(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"priority": 6})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.job_api.get_job_type.assert_called_once_with(
            "FSAnalyze")

    @pytest.mark.parametrize("job_type_id", ["FSAnalyse", "FakeJobType"])
    def test_unknown_identifier(self, powerscale_module_mock, job_type_id):
        self.set_module_params(self.get_module_args,
                               {"job_type_id": job_type_id, "priority": 5})
        powerscale_module_mock.job_api.get_job_type = MagicMock(
            side_effect=MockApiException(
                404, "Job type %s does not exist" % job_type_id))
        self.capture_fail_json_call(
            "Job type '%s' does not exist on the cluster." % job_type_id,
            invoke_perform_module=True)
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    def test_api_rejects_modification(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"priority": 5})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.job_api.update_job_type = MagicMock(
            side_effect=MockApiException(400, "Job type cannot be modified"))
        self.capture_fail_json_call(
            "Failed to modify job type 'FSAnalyze' with error: "
            "Job type cannot be modified", invoke_perform_module=True)
        assert powerscale_module_mock.job_api.get_job_type.call_count == 1

    # -------------------------------------------------------------------------
    # Partial updates and no-setting check (AC-009, AC-010)
    # -------------------------------------------------------------------------
    def test_only_priority_changes(self, powerscale_module_mock):
        before = MockJobTypeApi.job_type(
            priority=8, schedule="the 1st saturday of every month at 12am")
        after = MockJobTypeApi.job_type(
            priority=6, schedule="the 1st saturday of every month at 12am")
        self.set_module_params(self.get_module_args, {"priority": 6})
        self.set_get_responses(powerscale_module_mock, before, after)
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == {"priority": 6}
        details = powerscale_module_mock.module.exit_json.call_args[1][
            'job_type_details']
        for field in ('policy', 'schedule', 'enabled'):
            assert details[field] == before[field]

    def test_no_setting_specified(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.job_api.get_job_type = MagicMock()
        self.capture_fail_json_call(MockJobTypeApi.no_setting_msg(),
                                    invoke_perform_module=True)
        powerscale_module_mock.job_api.get_job_type.assert_not_called()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    @pytest.mark.parametrize("params, api_setup", [
        ({}, None),
        ({"priority": 0}, None),
        ({"priority": 5}, "get_404"),
        ({"priority": 5}, "put_error"),
        ({"policy": "NONEXISTENT"}, "policies"),
    ])
    def test_failure_names_cluster(self, powerscale_module_mock, params, api_setup):
        self.set_module_params(self.get_module_args, params)
        api = powerscale_module_mock.job_api
        if api_setup == "get_404":
            api.get_job_type = MagicMock(side_effect=MockApiException(404))
        else:
            self.set_get_responses(powerscale_module_mock,
                                   MockJobTypeApi.job_type())
        if api_setup == "put_error":
            api.update_job_type = MagicMock(side_effect=MockApiException)
        if api_setup == "policies":
            self.set_policies(powerscale_module_mock)
        self.capture_fail_json_call(MockJobTypeApi.cluster_suffix(),
                                    invoke_perform_module=True)

    def test_no_setting_specified_raw_args(self, powerscale_module_mock, raw_args):
        raw_args.return_value = {"job_type_id": "FSAnalyze", "state": "present"}
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call(MockJobTypeApi.no_setting_msg(),
                                    invoke_perform_module=True)

    # -------------------------------------------------------------------------
    # Idempotency and normalization (AC-011, AC-012)
    # -------------------------------------------------------------------------
    def test_identical_settings_no_put(self, powerscale_module_mock):
        current = MockJobTypeApi.job_type(priority=6,
                                          schedule="every day at 10:00pm")
        self.set_module_params(self.get_module_args,
                               {"priority": 6,
                                "schedule": "every day at 10:00pm"})
        self.set_get_responses(powerscale_module_mock, current)
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()
        assert powerscale_module_mock.job_api.get_job_type.call_count == 1
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is False

    def test_normalized_schedule_reports_no_change(self, powerscale_module_mock):
        stored = MockJobTypeApi.job_type(schedule="every day at 11:00pm")
        self.set_module_params(self.get_module_args,
                               {"schedule": "every day at 11pm"})
        self.set_get_responses(powerscale_module_mock, stored, stored)
        powerscale_module_mock.perform_module_operation()
        # The strings differ, so a PUT is sent; the read-back is identical.
        powerscale_module_mock.job_api.update_job_type.assert_called_once()
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is False
        assert exit_args['job_type_details'] == stored

    def test_lowercase_policy_already_stored_no_change(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"policy": "low"})
        self.set_policies(powerscale_module_mock)
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1][
            'changed'] is False

    def test_manual_change_is_restored(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"priority": 6})
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(priority=8),
                               MockJobTypeApi.job_type(priority=6))
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == {"priority": 6}
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['job_type_details']['priority'] == 6

    # -------------------------------------------------------------------------
    # Check mode and diff (AC-013)
    # -------------------------------------------------------------------------
    def test_check_mode_pending_change(self, powerscale_module_mock):
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.module._diff = True
        current = MockJobTypeApi.job_type(priority=4)
        self.set_module_params(self.get_module_args, {"priority": 6})
        self.set_get_responses(powerscale_module_mock, current)
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()
        assert powerscale_module_mock.job_api.get_job_type.call_count == 1
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['diff'] == {'before': {'priority': 4},
                                     'after': {'priority': 6}}
        # The cluster was not changed, so the details are the current state.
        assert exit_args['job_type_details'] == current

    def test_check_mode_no_pending_change(self, powerscale_module_mock):
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.module._diff = True
        self.set_module_params(self.get_module_args, {"priority": 6})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is False
        assert 'diff' not in exit_args

    def test_check_mode_validation_still_runs(self, powerscale_module_mock):
        powerscale_module_mock.module.check_mode = True
        self.set_module_params(self.get_module_args, {"priority": 11})
        self.capture_fail_json_call(MockJobTypeApi.priority_range_msg(11),
                                    invoke_perform_module=True)

    def test_check_mode_policy_normalized_in_prediction(self, powerscale_module_mock):
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.module._diff = True
        self.set_module_params(self.get_module_args, {"policy": "off_hours"})
        self.set_policies(powerscale_module_mock)
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['diff'] == {'before': {'policy': 'LOW'},
                                     'after': {'policy': 'OFF_HOURS'}}

    def test_check_mode_unknown_policy_fails(self, powerscale_module_mock):
        powerscale_module_mock.module.check_mode = True
        self.set_module_params(self.get_module_args, {"policy": "NONEXISTENT"})
        self.set_policies(powerscale_module_mock)
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        self.capture_fail_json_call(
            MockJobTypeApi.unknown_policy_msg("NONEXISTENT"),
            invoke_perform_module=True)
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    def test_diff_after_real_change_uses_read_back(self, powerscale_module_mock):
        powerscale_module_mock.module._diff = True
        self.set_module_params(self.get_module_args,
                               {"schedule": "every day at 11pm",
                                "enabled": True})
        self.set_get_responses(
            powerscale_module_mock,
            MockJobTypeApi.job_type(),
            MockJobTypeApi.job_type(schedule="every day at 11:00pm"))
        powerscale_module_mock.perform_module_operation()
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['diff'] == {
            'before': {'schedule': None},
            'after': {'schedule': "every day at 11:00pm"}}

    def test_no_diff_when_normalized_no_change(self, powerscale_module_mock):
        powerscale_module_mock.module._diff = True
        stored = MockJobTypeApi.job_type(schedule="every day at 11:00pm")
        self.set_module_params(self.get_module_args,
                               {"schedule": "every day at 11pm"})
        self.set_get_responses(powerscale_module_mock, stored, stored)
        powerscale_module_mock.perform_module_operation()
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is False
        assert 'diff' not in exit_args

    def test_no_diff_when_diff_mode_off(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"priority": 8})
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(),
                               MockJobTypeApi.job_type(priority=8))
        powerscale_module_mock.perform_module_operation()
        assert 'diff' not in powerscale_module_mock.module.exit_json.call_args[1]

    # -------------------------------------------------------------------------
    # Multi-error validation (AC-014)
    # -------------------------------------------------------------------------
    def test_multiple_invalid_values_one_message(self, powerscale_module_mock,
                                                 raw_args):
        raw_args.return_value = {"job_type_id": "FSAnalyze", "priority": 99,
                                 "policy": "NONEXISTENT", "enabled": None}
        self.set_module_params(self.get_module_args,
                               {"priority": 99, "policy": "NONEXISTENT",
                                "enabled": None})
        self.set_policies(powerscale_module_mock)
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        with pytest.raises(SystemExit):
            powerscale_module_mock.perform_module_operation()
        fail = powerscale_module_mock.module.fail_json
        fail.assert_called_once()
        msg = fail.call_args.kwargs['msg']
        assert msg.startswith("3 invalid settings for job type 'FSAnalyze':")
        assert MockJobTypeApi.priority_range_msg(99) in msg
        assert MockJobTypeApi.unknown_policy_msg("NONEXISTENT") in msg
        assert MockJobTypeApi.null_enabled_msg() in msg
        assert msg.count(" | ") == 2
        assert msg.endswith(MockJobTypeApi.cluster_suffix())
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    def test_two_invalid_values_without_policy_fail_before_get(
            self, powerscale_module_mock, raw_args):
        raw_args.return_value = {"job_type_id": "FSAnalyze", "priority": 0,
                                 "enabled": None}
        self.set_module_params(self.get_module_args,
                               {"priority": 0, "enabled": None})
        powerscale_module_mock.job_api.get_job_type = MagicMock()
        with pytest.raises(SystemExit):
            powerscale_module_mock.perform_module_operation()
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert msg.startswith("2 invalid settings for job type 'FSAnalyze':")
        assert MockJobTypeApi.priority_range_msg(0) in msg
        assert MockJobTypeApi.null_enabled_msg() in msg
        powerscale_module_mock.job_api.get_job_type.assert_not_called()

    def test_all_values_valid_proceeds(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args,
                               {"priority": 6, "policy": "LOW",
                                "enabled": True})
        self.set_policies(powerscale_module_mock)
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(priority=8),
                               MockJobTypeApi.job_type())
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.module.fail_json.assert_not_called()
        assert self.put_body(powerscale_module_mock) == {"priority": 6}

    # -------------------------------------------------------------------------
    # Result reporting (AC-015)
    # -------------------------------------------------------------------------
    def test_result_is_read_back_not_input(self, powerscale_module_mock):
        read_back = MockJobTypeApi.job_type(
            priority=6, schedule="every day at 11:00pm")
        self.set_module_params(self.get_module_args,
                               {"priority": 6,
                                "schedule": "every day at 11pm"})
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(priority=8),
                               read_back)
        powerscale_module_mock.perform_module_operation()
        details = powerscale_module_mock.module.exit_json.call_args[1][
            'job_type_details']
        assert details == read_back
        assert details['schedule'] == "every day at 11:00pm"

    def test_result_includes_settable_and_read_only_fields(
            self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"priority": 6})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.perform_module_operation()
        details = powerscale_module_mock.module.exit_json.call_args[1][
            'job_type_details']
        for field in ('schedule', 'enabled', 'priority', 'policy', 'id',
                      'description', 'hidden', 'allow_multiple_instances'):
            assert field in details

    # -------------------------------------------------------------------------
    # Connection and authorization errors (AC-016)
    # -------------------------------------------------------------------------
    def test_prereq_connection_failure_names_cluster(self, mocker):
        message = ("Unable to fetch version of array test.example.com, "
                   "failed with error: Connection timed out")
        mocker.patch.object(utils, 'validate_module_pre_reqs', return_value={
            "all_packages_found": False, "error_message": message})
        module_mock = JobType()
        module_mock.module.fail_json.assert_any_call(msg=message)

    @pytest.mark.parametrize("status", [401, 403])
    def test_unauthorized_get_names_privilege(self, powerscale_module_mock, status):
        self.set_module_params(self.get_module_args, {"priority": 5})
        powerscale_module_mock.job_api.get_job_type = MagicMock(
            side_effect=MockApiException(status, "Privilege check failed"))
        self.capture_fail_json_call(MockJobTypeApi.unauthorized_msg(),
                                    invoke_perform_module=True)
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert MockJobTypeApi.cluster_suffix() in msg
        assert "test_password" not in msg
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    @pytest.mark.parametrize("status", [401, 403])
    def test_unauthorized_put_names_privilege(self, powerscale_module_mock, status):
        self.set_module_params(self.get_module_args, {"priority": 5})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.job_api.update_job_type = MagicMock(
            side_effect=MockApiException(status, "Privilege check failed"))
        self.capture_fail_json_call(MockJobTypeApi.unauthorized_msg(),
                                    invoke_perform_module=True)
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert "modify" in msg
        assert "test_password" not in msg

    def test_api_error_trailing_space_not_doubled(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"priority": 5})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.job_api.update_job_type = MagicMock(
            side_effect=MockApiException(403, "Privilege check failed "))
        with pytest.raises(SystemExit):
            powerscale_module_mock.perform_module_operation()
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert "  " not in msg

    def test_unauthorized_policy_list_names_privilege(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"policy": "LOW"})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.job_api.list_job_policies = MagicMock(
            side_effect=MockApiException(403, "Privilege check failed"))
        self.capture_fail_json_call(MockJobTypeApi.unauthorized_msg(),
                                    invoke_perform_module=True)

    def test_unauthorized_logged_as_structured_event(self, powerscale_module_mock,
                                                     mocker):
        log = mocker.patch(MockJobTypeApi.MODULE_PATH + '.LOG')
        self.set_module_params(self.get_module_args, {"priority": 5})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.job_api.update_job_type = MagicMock(
            side_effect=MockApiException(403, "Privilege check failed"))
        with pytest.raises(SystemExit):
            powerscale_module_mock.perform_module_operation()
        logged = ' '.join(str(c) for c in log.error.call_args_list)
        for part in ("event=authorization_failure",
                     "actor=dellemc.powerscale.job_type",
                     "action=modify", "resource=FSAnalyze",
                     "outcome=failure", "privilege=ISI_PRIV_JOB_ENGINE"):
            assert part in logged
        assert "test_password" not in logged

    def test_unexpected_error_not_reported_as_unreachable(
            self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"priority": 5})
        powerscale_module_mock.job_api.get_job_type = MagicMock(
            side_effect=KeyError('types'))
        with pytest.raises(SystemExit):
            powerscale_module_mock.perform_module_operation()
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert "Unable to reach" not in msg
        assert "Failed to read job type 'FSAnalyze': KeyError" in msg
        assert MockJobTypeApi.cluster_suffix() in msg

    @pytest.mark.parametrize("method", ["get_job_type", "update_job_type",
                                        "list_job_policies"])
    def test_connection_lost_mid_run_names_cluster(self, powerscale_module_mock,
                                                   method):
        self.set_module_params(self.get_module_args,
                               {"priority": 5, "policy": "LOW"})
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(priority=8))
        self.set_policies(powerscale_module_mock)
        setattr(powerscale_module_mock.job_api, method, MagicMock(
            side_effect=ConnectionError("Connection refused")))
        self.capture_fail_json_call(MockJobTypeApi.unreachable_msg(),
                                    invoke_perform_module=True)
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert "Connection refused" in msg
        assert MockJobTypeApi.cluster_suffix() in msg

    # -------------------------------------------------------------------------
    # Version gating (AC-017)
    # -------------------------------------------------------------------------
    @pytest.mark.parametrize("field, value", [
        ("consec_job_non_success_alert_severity", "critical"),
        ("consec_job_non_success_alert_threshold", 3),
        ("max_job_instances_history", 1000),
    ])
    def test_v26_field_on_older_onefs_fails(self, powerscale_module_mock,
                                            field, value):
        self.set_module_params(self.get_module_args, {field: value})
        powerscale_module_mock.job_api.get_job_type = MagicMock()
        self.capture_fail_json_call(
            MockJobTypeApi.version_gate_msg(field, "9.14"),
            invoke_perform_module=True)
        powerscale_module_mock.job_api.get_job_type.assert_not_called()
        powerscale_module_mock.job_api.update_job_type.assert_not_called()

    def test_core_fields_on_older_onefs_use_sdk(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"priority": 8})
        self.set_get_responses(powerscale_module_mock,
                               MockJobTypeApi.job_type(),
                               MockJobTypeApi.job_type(priority=8))
        powerscale_module_mock.perform_module_operation()
        assert self.put_body(powerscale_module_mock) == {"priority": 8}
        powerscale_module_mock.job_api.api_client.call_api.assert_not_called()

    def test_v26_field_on_915_uses_platform_26(self, powerscale_module_mock,
                                               onefs_version):
        call_api = self.use_v26(
            powerscale_module_mock, onefs_version,
            MockJobTypeApi.job_type_v26(),
            MockJobTypeApi.job_type_v26(max_job_instances_history=1000))
        self.set_module_params(self.get_module_args,
                               {"max_job_instances_history": 1000})
        powerscale_module_mock.perform_module_operation()
        puts = [c for c in call_api.call_args_list if c[0][1] == 'PUT']
        assert len(puts) == 1
        assert puts[0][0][0] == MockJobTypeApi.V26_PATH
        assert puts[0][1]['body'] == {"max_job_instances_history": 1000}
        assert all(c[0][0] == MockJobTypeApi.V26_PATH and
                   c[0][2] == {'JobTypeId': 'FSAnalyze'}
                   for c in call_api.call_args_list)
        powerscale_module_mock.job_api.get_job_type.assert_not_called()
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['job_type_details'][
            'max_job_instances_history'] == 1000

    def test_core_field_on_915_returns_v26_fields(self, powerscale_module_mock,
                                                  onefs_version):
        self.use_v26(powerscale_module_mock, onefs_version,
                     MockJobTypeApi.job_type_v26(priority=8),
                     MockJobTypeApi.job_type_v26())
        self.set_module_params(self.get_module_args, {"priority": 6})
        powerscale_module_mock.perform_module_operation()
        details = powerscale_module_mock.module.exit_json.call_args[1][
            'job_type_details']
        for field in ("consec_job_non_success_alert_severity",
                      "consec_job_non_success_alert_threshold",
                      "max_job_instances_history"):
            assert field in details

    def test_v26_streak_change_is_not_a_change(self, powerscale_module_mock,
                                               onefs_version):
        # current_consec_job_non_success_streak is read-only and can move
        # between the two reads; it must not count as a change.
        self.use_v26(powerscale_module_mock, onefs_version,
                     MockJobTypeApi.job_type_v26(
                         schedule="every day at 11:00pm"),
                     MockJobTypeApi.job_type_v26(
                         schedule="every day at 11:00pm",
                         current_consec_job_non_success_streak=1))
        self.set_module_params(self.get_module_args,
                               {"schedule": "every day at 11pm"})
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1][
            'changed'] is False

    def test_v26_job_type_id_passed_as_path_param(self, powerscale_module_mock,
                                                  onefs_version):
        # The SDK client URL-encodes path parameters, so an identifier with
        # '/', '?' or '#' cannot change the request target.
        call_api = self.use_v26(powerscale_module_mock, onefs_version,
                                MockJobTypeApi.job_type_v26())
        self.set_module_params(self.get_module_args,
                               {"job_type_id": "FSAnalyze/../x?y",
                                "priority": 6})
        powerscale_module_mock.perform_module_operation()
        path, method, path_params = call_api.call_args_list[0][0][:3]
        assert path == MockJobTypeApi.V26_PATH
        assert path_params == {'JobTypeId': 'FSAnalyze/../x?y'}

    def test_v26_get_404_names_job_type(self, powerscale_module_mock,
                                        onefs_version):
        onefs_version.return_value = (9, 15)
        powerscale_module_mock.job_api.api_client.call_api = MagicMock(
            side_effect=MockApiException(404, "Job type FSAnalyse does not exist"))
        self.set_module_params(self.get_module_args,
                               {"job_type_id": "FSAnalyse", "priority": 5})
        self.capture_fail_json_call(
            "Job type 'FSAnalyse' does not exist on the cluster.",
            invoke_perform_module=True)

    def test_version_gate_joins_other_errors(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args,
                               {"priority": 99,
                                "max_job_instances_history": 1000})
        with pytest.raises(SystemExit):
            powerscale_module_mock.perform_module_operation()
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert msg.startswith("2 invalid settings for job type 'FSAnalyze':")
        assert MockJobTypeApi.priority_range_msg(99) in msg
        assert MockJobTypeApi.version_gate_msg(
            "max_job_instances_history", "9.14") in msg

    # -------------------------------------------------------------------------
    # Alert and report history settings (AC-018)
    # -------------------------------------------------------------------------
    def test_set_alert_severity_and_threshold(self, powerscale_module_mock,
                                              onefs_version):
        call_api = self.use_v26(
            powerscale_module_mock, onefs_version,
            MockJobTypeApi.job_type_v26(
                consec_job_non_success_alert_severity="warning",
                consec_job_non_success_alert_threshold=0),
            MockJobTypeApi.job_type_v26(
                consec_job_non_success_alert_severity="critical",
                consec_job_non_success_alert_threshold=3))
        self.set_module_params(self.get_module_args, {
            "consec_job_non_success_alert_severity": "critical",
            "consec_job_non_success_alert_threshold": 3})
        powerscale_module_mock.perform_module_operation()
        put = [c for c in call_api.call_args_list if c[0][1] == 'PUT'][0]
        assert put[1]['body'] == {
            "consec_job_non_success_alert_severity": "critical",
            "consec_job_non_success_alert_threshold": 3}
        details = powerscale_module_mock.module.exit_json.call_args[1][
            'job_type_details']
        assert details['consec_job_non_success_alert_severity'] == "critical"
        assert details['consec_job_non_success_alert_threshold'] == 3

    def test_argspec_rejects_unknown_alert_severity(self):
        result = validate_args({"job_type_id": "FSAnalyze",
                                "consec_job_non_success_alert_severity":
                                    "panic"})
        msg = result.errors.msg
        assert "consec_job_non_success_alert_severity" in msg
        for value in ("info", "warning", "critical", "emergency"):
            assert value in msg

    @pytest.mark.parametrize("value", [0, 20])
    def test_alert_threshold_bounds_accepted(self, powerscale_module_mock,
                                             onefs_version, value):
        self.use_v26(powerscale_module_mock, onefs_version,
                     MockJobTypeApi.job_type_v26(),
                     MockJobTypeApi.job_type_v26(
                         consec_job_non_success_alert_threshold=value))
        self.set_module_params(self.get_module_args, {
            "consec_job_non_success_alert_threshold": value})
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.module.fail_json.assert_not_called()

    @pytest.mark.parametrize("value", [-1, 21, 25, True])
    def test_alert_threshold_out_of_range(self, powerscale_module_mock,
                                          onefs_version, value):
        onefs_version.return_value = (9, 15)
        self.set_module_params(self.get_module_args, {
            "consec_job_non_success_alert_threshold": value})
        self.capture_fail_json_call(
            MockJobTypeApi.threshold_range_msg(value),
            invoke_perform_module=True)
        powerscale_module_mock.job_api.api_client.call_api.assert_not_called()

    def test_set_max_job_instances_history(self, powerscale_module_mock,
                                           onefs_version):
        self.use_v26(powerscale_module_mock, onefs_version,
                     MockJobTypeApi.job_type_v26(max_job_instances_history=4000),
                     MockJobTypeApi.job_type_v26(max_job_instances_history=1000))
        self.set_module_params(self.get_module_args,
                               {"max_job_instances_history": 1000})
        powerscale_module_mock.perform_module_operation()
        exit_args = powerscale_module_mock.module.exit_json.call_args[1]
        assert exit_args['changed'] is True
        assert exit_args['job_type_details']['max_job_instances_history'] == 1000

    @pytest.mark.parametrize("value", [0, -5, True])
    def test_max_job_instances_history_below_minimum(
            self, powerscale_module_mock, onefs_version, value):
        onefs_version.return_value = (9, 15)
        self.set_module_params(self.get_module_args,
                               {"max_job_instances_history": value})
        self.capture_fail_json_call(MockJobTypeApi.history_min_msg(value),
                                    invoke_perform_module=True)

    @pytest.mark.parametrize("field", [
        "consec_job_non_success_alert_severity",
        "consec_job_non_success_alert_threshold",
        "max_job_instances_history"])
    def test_explicit_null_v26_field_fails(self, powerscale_module_mock,
                                           onefs_version, raw_args, field):
        onefs_version.return_value = (9, 15)
        raw_args.return_value = {"job_type_id": "FSAnalyze", field: None}
        self.set_module_params(self.get_module_args, {field: None})
        self.capture_fail_json_call(
            "Invalid value for setting '%s' of job type 'FSAnalyze'" % field,
            invoke_perform_module=True)

    def test_v26_errors_join_multi_error_message(self, powerscale_module_mock,
                                                 onefs_version):
        onefs_version.return_value = (9, 15)
        self.set_module_params(self.get_module_args, {
            "priority": 99,
            "consec_job_non_success_alert_threshold": 50,
            "max_job_instances_history": 0})
        with pytest.raises(SystemExit):
            powerscale_module_mock.perform_module_operation()
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert msg.startswith("3 invalid settings for job type 'FSAnalyze':")
        assert MockJobTypeApi.priority_range_msg(99) in msg
        assert MockJobTypeApi.threshold_range_msg(50) in msg
        assert MockJobTypeApi.history_min_msg(0) in msg

    def test_all_seven_settings_in_argspec_and_return(self):
        from ansible_collections.dellemc.powerscale.plugins.modules import \
            job_type as job_type_module
        import yaml
        returned = yaml.safe_load(job_type_module.RETURN)[
            'job_type_details']['contains']
        options = yaml.safe_load(job_type_module.DOCUMENTATION)['options']
        for field in ("enabled", "schedule", "priority", "policy",
                      "consec_job_non_success_alert_severity",
                      "consec_job_non_success_alert_threshold",
                      "max_job_instances_history"):
            assert field in get_job_type_parameters()
            assert field in options
            assert field in returned


class TestGetOneFSVersion(PowerScaleUnitBase):
    get_module_args = MockJobTypeApi.COMMON_ARGS

    @pytest.fixture
    def module_object(self):
        return JobType

    @pytest.mark.parametrize("release, expected", [
        ("9.15.0.0", (9, 15)), ("9.14.1.2", (9, 14)), ("10.0.0.0", (10, 0))])
    def test_parses_release(self, powerscale_module_mock, release, expected):
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.isi_sdk.ClusterApi.return_value \
            .get_cluster_config.return_value = MockSDKResponse(
                MockJobTypeApi.cluster_config(release))
        assert powerscale_module_mock.get_onefs_version() == expected

    def test_unparsable_release_not_reported_as_unreachable(
            self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.isi_sdk.ClusterApi.return_value \
            .get_cluster_config.return_value = MockSDKResponse(
                MockJobTypeApi.cluster_config("unknown"))
        with pytest.raises(SystemExit):
            powerscale_module_mock.get_onefs_version()
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert "Unable to reach" not in msg
        assert "OneFS version" in msg
        assert "ValueError" in msg

    def test_version_read_failure_names_cluster(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {})
        powerscale_module_mock.isi_sdk.ClusterApi.return_value \
            .get_cluster_config.side_effect = MockApiException(500, "boom")
        with pytest.raises(SystemExit):
            powerscale_module_mock.get_onefs_version()
        msg = powerscale_module_mock.module.fail_json.call_args.kwargs['msg']
        assert "OneFS version" in msg
        assert MockJobTypeApi.cluster_suffix() in msg


class TestGetRawModuleArgs:

    def test_returns_supplied_args(self, mocker):
        mocker.patch(MockJobTypeApi.MODULE_PATH + '.basic._load_params',
                     return_value={"schedule": None})
        assert real_get_raw_module_args() == {"schedule": None}

    def test_returns_none_when_args_unavailable(self, mocker):
        mocker.patch(MockJobTypeApi.MODULE_PATH + '.basic._load_params',
                     side_effect=Exception("no args"))
        assert real_get_raw_module_args() is None
