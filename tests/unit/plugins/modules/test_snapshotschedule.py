# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2025 Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for Snapshot Schedule module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
from mock.mock import MagicMock
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils
from ansible_collections.dellemc.powerscale.plugins.modules.snapshotschedule \
    import SnapshotSchedule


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
