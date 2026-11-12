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

    def test_update_job_type_failure(self, powerscale_module_mock):
        self.set_module_params(self.get_module_args, {"enabled": False})
        self.set_get_responses(powerscale_module_mock, MockJobTypeApi.job_type())
        powerscale_module_mock.job_api.update_job_type = MagicMock(
            side_effect=MockApiException)
        self.capture_fail_json_call(MockJobTypeApi.modify_failed_msg(),
                                    invoke_perform_module=True)
