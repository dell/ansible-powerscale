# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2025 Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for Snapshot Schedule module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import copy
import pytest
from mock.mock import MagicMock
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils
from ansible_collections.dellemc.powerscale.plugins.modules.snapshotschedule \
    import SnapshotSchedule, get_snapshotschedule_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_mpa_api as MockMpaApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase


class TestSnapshotSchedule:
    """Test class for SnapshotSchedule helper methods"""

    @pytest.fixture
    def module_mock(self, mocker):
        """Create a mock SnapshotSchedule module."""
        module = mocker.MagicMock(spec=SnapshotSchedule)
        module.module = mocker.MagicMock()
        return module

    def test_check_retention_modified_increase(self, module_mock):
        """Test _check_retention_modified when retention is increased."""
        snapshot_schedule_details = {
            'schedules': [{'duration': 3600}]  # 1 hour in seconds
        }
        retention_in_sec = 7200  # 2 hours in seconds
        snapshot_schedule_modify = {}

        result = SnapshotSchedule._check_retention_modified(
            module_mock, retention_in_sec, snapshot_schedule_details,
            snapshot_schedule_modify)

        assert result is True
        assert snapshot_schedule_modify['duration'] == 7200

    def test_check_retention_modified_same(self, module_mock):
        """Test _check_retention_modified when retention is the same."""
        snapshot_schedule_details = {
            'schedules': [{'duration': 3600}]  # 1 hour in seconds
        }
        retention_in_sec = 3600  # 1 hour in seconds
        snapshot_schedule_modify = {}

        result = SnapshotSchedule._check_retention_modified(
            module_mock, retention_in_sec, snapshot_schedule_details,
            snapshot_schedule_modify)

        assert result is False
        assert snapshot_schedule_modify == {}

    def test_check_retention_modified_below_minimum(self, module_mock):
        """Test _check_retention_modified when retention is below 2 hours."""
        snapshot_schedule_details = {
            'schedules': [{'duration': 3600}]  # 1 hour in seconds
        }
        retention_in_sec = 1800  # 30 minutes in seconds
        snapshot_schedule_modify = {}

        module_mock.module.fail_json = MagicMock()

        result = SnapshotSchedule._check_retention_modified(
            module_mock, retention_in_sec, snapshot_schedule_details,
            snapshot_schedule_modify)

        module_mock.module.fail_json.assert_called_once_with(
            msg="The snapshot desired retention must be at least 2 hours")

    # ------------------------------------------------------------------
    # Story-74631-part1 Phase 3/6 (ER FR-3.3, FR-6, FR-7): check-mode
    # safety and structured diff for snapshotschedule.
    # ------------------------------------------------------------------

    def test_create_snapshot_schedule_check_mode_no_api_call(self, module_mock):
        """AC-001/AC-002: create in check mode makes no write call, changed=True."""
        module_mock.module.check_mode = True
        module_mock.api_instance = MagicMock()
        result = SnapshotSchedule.create_snapshot_schedule(
            module_mock, "sched1", None, "/ifs/data", 2, "hours",
            "weekly", "every 1 weeks at 12:00 PM")
        module_mock.api_instance.create_snapshot_schedule.assert_not_called()
        assert result is True

    def test_delete_snapshot_schedule_check_mode_no_api_call(self, module_mock):
        """AC-001/AC-002: delete in check mode makes no write call, changed=True."""
        module_mock.module.check_mode = True
        module_mock.api_instance = MagicMock()
        result = SnapshotSchedule.delete_snapshot_schedule(module_mock, "sched1")
        module_mock.api_instance.delete_snapshot_schedule.assert_not_called()
        assert result is True

    def test_rename_snapshot_schedule_check_mode_no_api_call(self, module_mock):
        """AC-001/AC-002: rename in check mode makes no write call, changed=True."""
        module_mock.module.check_mode = True
        module_mock.api_instance = MagicMock()
        snapshot_schedule_details = {'schedules': [{'name': 'sched1'}]}
        result = SnapshotSchedule.rename_snapshot_schedule(
            module_mock, snapshot_schedule_details, "sched2")
        module_mock.api_instance.update_snapshot_schedule.assert_not_called()
        assert result is True

    def test_modify_snapshot_schedule_check_mode_no_api_call(self, module_mock):
        """AC-001/AC-002: update in check mode makes no write call, changed=True."""
        module_mock.module.check_mode = True
        module_mock.api_instance = MagicMock()
        module_mock.isi_sdk = MagicMock()
        result = SnapshotSchedule.modify_snapshot_schedule(
            module_mock, "sched1", {"alias": "new_alias"})
        module_mock.api_instance.update_snapshot_schedule.assert_not_called()
        assert result is True

    def test_handle_creation_diff(self, module_mock):
        """AC-004/AC-005: create diff has before={} and the create params in after."""
        module_mock.module.check_mode = False
        module_mock.module._diff = True
        module_mock.module_params = {}
        module_mock.create_snapshot_schedule = MagicMock(return_value=True)
        result = {'changed': False}
        SnapshotSchedule._handle_creation(
            module_mock, "sched1", None, "/ifs/data", 2, "hours",
            "weekly", "every 1 weeks at 12:00 PM", result)
        assert result['diff']['before'] == {}
        assert result['diff']['after']['name'] == 'sched1'
        assert 'path' not in result['diff']['after']

    def test_handle_deletion_diff(self, module_mock):
        """AC-004/AC-005: delete diff has after={} and before populated."""
        module_mock.module._diff = True
        module_mock.module_params = {}
        module_mock.delete_snapshot_schedule = MagicMock(return_value=True)
        snapshot_schedule_details = {'schedules': [{'name': 'sched1', 'alias': 'a1'}]}
        result = {'changed': False}
        SnapshotSchedule._handle_deletion(module_mock, "sched1", result, snapshot_schedule_details)
        assert result['diff']['after'] == {}
        assert result['diff']['before'] != {}

    def test_handle_modification_diff(self, module_mock):
        """AC-004/AC-005: update diff shows only differing keys."""
        module_mock.module._diff = True
        module_mock.module_params = {}
        module_mock.modify_snapshot_schedule = MagicMock(return_value=True)
        snapshot_schedule_details = {'schedules': [{'alias': 'old_alias'}]}
        result = {'changed': False}
        SnapshotSchedule._handle_modification(
            module_mock, "sched1", {"alias": "new_alias"}, result, snapshot_schedule_details)
        assert result['diff']['before']['alias'] == 'old_alias'
        assert result['diff']['after']['alias'] == 'new_alias'


SCHEDULE = {'schedules': [{
    'name': 'ansible_schedule', 'alias': 'ansible_alias',
    'path': '/ifs/ansible', 'pattern': 'ansible_%Y-%m-%d',
    'schedule': 'every 1 days at 12:00 PM', 'duration': 86400}],
    'snapshot_list': {'snapshots': []}}


class TestSnapshotScheduleMpa(PowerScaleUnitBase):
    """Story 5 (BR-56398): MPA-gated snapshot schedule operations."""

    args = {
        'name': 'ansible_schedule', 'access_zone': 'System', 'path': None,
        'new_name': None, 'pattern': None, 'schedule': None,
        'desired_retention': None, 'retention_unit': 'hours', 'alias': None,
        'state': 'absent', 'mpa_wait_for_approval': False,
        'mpa_wait_timeout': 600,
    }

    @pytest.fixture
    def module_object(self):
        return SnapshotSchedule

    @pytest.fixture(autouse=True)
    def existing_schedule(self, powerscale_module_mock):
        # utils is a shared mock, so give each test its own clients.
        powerscale_module_mock.api_client = MagicMock()
        powerscale_module_mock.api_instance = MagicMock()
        powerscale_module_mock.get_details = MagicMock(
            side_effect=lambda name: copy.deepcopy(SCHEDULE)
            if name == 'ansible_schedule' else None)

    @staticmethod
    def pending(action):
        return MockApiException(403, MockMpaApi.mpa_pending_body(action))

    def assert_pending_failure(self, module_mock):
        kwargs = module_mock.module.fail_json.call_args.kwargs
        assert kwargs['msg'] == MockMpaApi.MPA_PENDING_MSG
        assert kwargs['mpa_request_id'] == MockMpaApi.MPA_REQUEST_ID
        assert kwargs['mpa_request_status'] == 'pending'

    MODIFY = {'state': 'present', 'schedule': 'every 2 days at 12:00 PM'}

    def test_delete_pending_fails_with_request_id(self, powerscale_module_mock):
        """AC-011, AC-014: a held delete fails with the unchanged ID."""
        self.set_module_params(self.args, {})
        delete = powerscale_module_mock.api_instance.delete_snapshot_schedule
        delete.side_effect = self.pending('Delete Snapshot Schedule')
        self.capture_fail_json_call('MPA request paareq43d57a6172a16de8',
                                    invoke_perform_module=True)
        self.assert_pending_failure(powerscale_module_mock)
        assert delete.call_count == 1

    def test_delete_waits_and_retries_once(self, powerscale_module_mock):
        """AC-011: with waiting, the delete completes after approval."""
        self.set_module_params(self.args, {'mpa_wait_for_approval': True})
        delete = powerscale_module_mock.api_instance.delete_snapshot_schedule
        delete.side_effect = [self.pending('Delete Snapshot Schedule'), None]
        powerscale_module_mock.api_client.call_api.return_value = \
            MockMpaApi.mpa_request_status('approved')
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args.kwargs[
            'changed'] is True
        assert delete.call_count == 2

    def test_modify_pending_fails_with_request_id(self, powerscale_module_mock):
        """AC-011: a held schedule change fails with the request ID."""
        self.set_module_params(self.args, self.MODIFY)
        powerscale_module_mock.api_instance.update_snapshot_schedule \
            .side_effect = self.pending('Modify Snapshot Schedule')
        self.capture_fail_json_call('MPA request paareq43d57a6172a16de8',
                                    invoke_perform_module=True)
        self.assert_pending_failure(powerscale_module_mock)

    def test_modify_waits_and_retries_once(self, powerscale_module_mock):
        """AC-011: with waiting, the schedule change completes."""
        self.set_module_params(self.args, dict(
            self.MODIFY, mpa_wait_for_approval=True))
        update = powerscale_module_mock.api_instance.update_snapshot_schedule
        update.side_effect = [self.pending('Modify Snapshot Schedule'), None]
        powerscale_module_mock.api_client.call_api.return_value = \
            MockMpaApi.mpa_request_status('approved')
        powerscale_module_mock.perform_module_operation()
        assert update.call_count == 2

    def test_rename_pending_fails_with_request_id(self, powerscale_module_mock):
        """AC-011: a held rename fails with the request ID."""
        self.set_module_params(self.args, {'state': 'present',
                                           'new_name': 'renamed_schedule'})
        powerscale_module_mock.api_instance.update_snapshot_schedule \
            .side_effect = self.pending('Modify Snapshot Schedule')
        self.capture_fail_json_call('MPA request paareq43d57a6172a16de8',
                                    invoke_perform_module=True)
        self.assert_pending_failure(powerscale_module_mock)

    @pytest.mark.parametrize('status', ['rejected', 'cancelled'])
    def test_rejected_no_retry(self, powerscale_module_mock, status):
        """AC-011: rejection fails with the ID and no retry."""
        self.set_module_params(self.args, {'mpa_wait_for_approval': True})
        delete = powerscale_module_mock.api_instance.delete_snapshot_schedule
        delete.side_effect = self.pending('Delete Snapshot Schedule')
        powerscale_module_mock.api_client.call_api.return_value = \
            MockMpaApi.mpa_request_status(status)
        self.capture_fail_json_call(
            'MPA request %s is %s' % (MockMpaApi.MPA_REQUEST_ID, status),
            invoke_perform_module=True)
        assert delete.call_count == 1

    def test_wait_timeout(self, powerscale_module_mock):
        """AC-011: timeout fails with the ID and the pending status."""
        self.set_module_params(self.args, {'mpa_wait_for_approval': True,
                                           'mpa_wait_timeout': 1})
        powerscale_module_mock.api_instance.delete_snapshot_schedule \
            .side_effect = self.pending('Delete Snapshot Schedule')
        powerscale_module_mock.api_client.call_api.return_value = \
            MockMpaApi.mpa_request_status('pending')
        self.capture_fail_json_call('timed out after 1 seconds',
                                    invoke_perform_module=True)
        assert powerscale_module_mock.module.fail_json.call_args.kwargs[
            'mpa_request_status'] == 'pending'

    def test_mpa_off_no_extra_api_call(self, powerscale_module_mock):
        """AC-011: with MPA off, behaviour is unchanged and no MPA call."""
        self.set_module_params(self.args, dict(
            self.MODIFY, mpa_wait_for_approval=True))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.api_instance.update_snapshot_schedule \
            .assert_called_once()
        powerscale_module_mock.api_client.call_api.assert_not_called()

    def test_non_mpa_error_unchanged(self, powerscale_module_mock):
        """AC-011: a non-MPA error keeps the module's existing message."""
        self.set_module_params(self.args, {'mpa_wait_for_approval': True})
        powerscale_module_mock.api_instance.delete_snapshot_schedule \
            .side_effect = MockApiException(400, 'schedule is in use')
        self.capture_fail_json_call(
            'Failed to delete snapshot schedule: ansible_schedule with '
            'error: schedule is in use', invoke_perform_module=True)
        powerscale_module_mock.api_client.call_api.assert_not_called()

    @pytest.mark.parametrize('params', [{}, MODIFY])
    def test_check_mode_no_mpa_call(self, powerscale_module_mock, params):
        """AC-013: check mode makes no gated call and no MPA call."""
        self.set_module_params(self.args, dict(
            params, mpa_wait_for_approval=True))
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args.kwargs[
            'changed'] is True
        powerscale_module_mock.api_instance.delete_snapshot_schedule \
            .assert_not_called()
        powerscale_module_mock.api_instance.update_snapshot_schedule \
            .assert_not_called()
        powerscale_module_mock.api_client.call_api.assert_not_called()

    def test_argument_spec(self):
        spec = get_snapshotschedule_parameters()
        assert spec['mpa_wait_for_approval'] == {'type': 'bool',
                                                 'default': False}
        assert spec['mpa_wait_timeout'] == {'type': 'int', 'default': 600}
