# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2025 Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for Snapshot module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import calendar
import copy
from datetime import datetime, timedelta, timezone
import pytest
from mock.mock import patch, MagicMock
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils


from ansible_collections.dellemc.powerscale.plugins.modules import snapshot as snapshot_module
from ansible_collections.dellemc.powerscale.plugins.modules.snapshot import Snapshot, \
    get_snapshot_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.\
    module_utils import mock_snapshot_api as MockSnapshotApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.\
    module_utils import mock_mpa_api as MockMpaApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_sdk_response \
    import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.mock_api_exception \
    import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.powerscale_unit_base \
    import PowerScaleUnitBase


class TestSnapshot(PowerScaleUnitBase):
    get_snapshot_args = {
        "snapshot_name": None,
        "path": None,
        "access_zone": 'System',
        "new_snapshot_name": None,
        "expiration_timestamp": None,
        "desired_retention": None,
        "retention_unit": None,
        "alias": None,
        "state": None
    }

    snapshot_name_1 = "ansible_test_snapshot"

    @pytest.fixture(autouse=True)
    def _reset_shared_args(self):
        """Give every test a fresh copy of the class-level arguments the tests change in place."""
        cls = type(self)
        if '_pristine_shared_args' not in cls.__dict__:
            cls._pristine_shared_args = {
                name: copy.deepcopy(getattr(cls, name)) for name in ('get_snapshot_args',)}
        for name, value in cls._pristine_shared_args.items():
            setattr(cls, name, copy.deepcopy(value))

    @pytest.fixture
    def module_object(self, mocker):
        return Snapshot

    def test_get_snapshot_by_name_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.SNAPSHOT))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot.assert_called()

    def test_get_snapshot_wo_name_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        self.capture_fail_json_call(
            MockSnapshotApi.get_snapshot_wo_name_failed_msg(), invoke_perform_module=True)

    def test_get_snapshot_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            side_effect=utils.ApiException)
        self.capture_fail_json_call(
            MockSnapshotApi.get_snapshot_failed_msg(), invoke_perform_module=True)

    def test_create_snapshot_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"path": "/ifs/ansible_test_snapshot",
                                       "access_zone": "sample_zone",
                                       "snapshot_name": "ansible_test_snapshot",
                                       "desired_retention": "2",
                                       "retention_unit": "days",
                                       "alias": "snap_alias_1",
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.isi_sdk.SnapshotSnapshotCreateParams = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.CREATE_SNAPSHOT_PARAMS))
        with patch.object(powerscale_module_mock.snapshot_api,
                          'get_snapshot_snapshot',
                          side_effect=MockApiException(404)):
            powerscale_module_mock.perform_module_operation()
            powerscale_module_mock.snapshot_api.create_snapshot_snapshot.assert_called()
            assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_create_snapshot_wo_retention_unit_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"path": "/ifs/ansible_test_snapshot",
                                       "access_zone": "sample_zone",
                                       "snapshot_name": "ansible_test_snapshot",
                                       "desired_retention": "2",
                                       "alias": "snap_alias_1",
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            return_value=None)
        powerscale_module_mock.isi_sdk.SnapshotSnapshotCreateParams = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.CREATE_SNAPSHOT_PARAMS))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.create_snapshot_snapshot.assert_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_create_snapshot_retention_unit_hours_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"path": "/ifs/ansible_test_snapshot",
                                       "access_zone": "sample_zone",
                                       "snapshot_name": "ansible_test_snapshot",
                                       "desired_retention": "3",
                                       "retention_unit": "hours",
                                       "alias": "snap_alias_1",
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            return_value=None)
        powerscale_module_mock.isi_sdk.SnapshotSnapshotCreateParams = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.CREATE_SNAPSHOT_PARAMS))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.create_snapshot_snapshot.assert_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    @pytest.mark.parametrize("retention_unit, retention", [
        ("hours", timedelta(hours=3)), ("days", timedelta(days=3))])
    def test_create_snapshot_expiry_on_whole_second(self, powerscale_module_mock,
                                                    retention_unit, retention):
        """The UTC expiry is computed even when the current time has no
        microseconds, which str()-based parsing could not handle."""
        frozen = datetime(2026, 12, 8, 12, 0, 0, tzinfo=timezone.utc)

        class FrozenDatetime(datetime):
            @classmethod
            def now(cls, tz=None):
                return frozen.astimezone(tz) if tz else frozen.replace(tzinfo=None)

            @classmethod
            def utcnow(cls):
                return frozen.replace(tzinfo=None)

        self.get_snapshot_args.update({"path": "/ifs/ansible_test_snapshot",
                                       "snapshot_name": "ansible_test_snapshot",
                                       "desired_retention": "3",
                                       "retention_unit": retention_unit,
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            return_value=None)
        with patch.object(snapshot_module, 'datetime', FrozenDatetime):
            powerscale_module_mock.perform_module_operation()
        expires = powerscale_module_mock.isi_sdk.SnapshotSnapshotCreateParams \
            .call_args[1]['expires']
        assert expires == calendar.timegm((frozen + retention).timetuple())

    def test_create_snapshot_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"path": "/ifs/ansible_test_snapshot",
                                       "access_zone": "sample_zone",
                                       "snapshot_name": "ansible_test_snapshot",
                                       "desired_retention": "2",
                                       "retention_unit": "days",
                                       "alias": "snap_alias_1",
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            return_value=None)
        powerscale_module_mock.isi_sdk.SnapshotSnapshotCreateParams = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.CREATE_SNAPSHOT_PARAMS))
        powerscale_module_mock.snapshot_api.create_snapshot_snapshot = MagicMock(
            side_effect=utils.ApiException)
        self.capture_fail_json_call(
            MockSnapshotApi.create_snapshot_failed_msg(), invoke_perform_module=True)

    def test_create_snapshot_wo_desired_retention(self, powerscale_module_mock):
        self.set_module_params(self.get_snapshot_args, {"path": "/ifs/ansible_test_snapshot",
                                                        "access_zone": "sample_zone",
                                                        "snapshot_name": "ansible_test_snapshot",
                                                        "desired_retention": "none",
                                                        "state": "present"})
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            return_value=None)
        self.powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_create_snapshot_invalid_desired_retention_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"path": "/ifs/ansible_test_snapshot",
                                       "access_zone": "sample_zone",
                                       "snapshot_name": "ansible_test_snapshot",
                                       "desired_retention": "string",
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            return_value=None)
        self.capture_fail_json_call(
            MockSnapshotApi.create_snapshot_invalid_desired_retention_failed_msg(), invoke_perform_module=True)

    def test_create_snapshot_wo_retention_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"path": "/ifs/ansible_test_snapshot",
                                       "access_zone": "sample_zone",
                                       "snapshot_name": "ansible_test_snapshot",
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            return_value=None)
        self.capture_fail_json_call(
            MockSnapshotApi.create_snapshot_wo_retention_failed_msg(), invoke_perform_module=True)

    def test_create_snapshot_with_new_name_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"path": "/ifs/ansible_test_snapshot",
                                       "access_zone": "sample_zone",
                                       "snapshot_name": "ansible_test_snapshot",
                                       "desired_retention": "2",
                                       "retention_unit": "days",
                                       "alias": "snap_alias_1",
                                       "new_snapshot_name": "new_name",
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            return_value=None)
        self.capture_fail_json_call(
            MockSnapshotApi.create_snapshot_with_new_name_failed_msg(), invoke_perform_module=True)

    def test_create_snapshot_without_path_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"access_zone": "sample_zone",
                                       "snapshot_name": "ansible_test_snapshot",
                                       "desired_retention": "2",
                                       "retention_unit": "days",
                                       "alias": "snap_alias_1",
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            return_value=None)
        self.capture_fail_json_call(
            MockSnapshotApi.create_snapshot_without_path_failed_msg(), invoke_perform_module=True)

    def test_create_snapshot_invalid_access_zone_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"path": "/ifs/ansible_test_snapshot",
                                       "access_zone": "invalid_zone",
                                       "snapshot_name": "ansible_test_snapshot",
                                       "desired_retention": "2",
                                       "retention_unit": "days",
                                       "alias": "snap_alias_1",
                                       "state": "present"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(
            return_value=None)
        powerscale_module_mock.zone_summary_api.get_zones_summary_zone = MagicMock(
            side_effect=utils.ApiException)
        self.capture_fail_json_call(
            MockSnapshotApi.invalid_access_zone_failed_msg(),
            invoke_perform_module=True)

    def test_rename_snapshot_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "new_snapshot_name": "renamed_snapshot_name_1",
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot.to_dict = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.isi_sdk.SnapshotSnapshot = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.RENAME_SNAPSHOT_PARAMS))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot.assert_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_rename_snapshot_same_name_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "new_snapshot_name": self.snapshot_name_1,
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is False

    def test_rename_snapshot_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "new_snapshot_name": "renamed_snapshot_name_1",
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot.to_dict = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.SNAPSHOT))
        powerscale_module_mock.isi_sdk.SnapshotSnapshot = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.RENAME_SNAPSHOT_PARAMS))
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot = MagicMock(
            side_effect=utils.ApiException)
        self.capture_fail_json_call(
            MockSnapshotApi.rename_snapshot_failed_msg(), invoke_perform_module=True)

    def test_get_snapshot_alias_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "alias": "alias_name_2",
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.snapshot_api.list_snapshot_snapshots.to_dict = MagicMock(
            return_value=MockSnapshotApi.ALIAS)
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.list_snapshot_snapshots.assert_called()

    def test_get_snapshot_alias_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "alias": "alias_name_2",
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.snapshot_api.list_snapshot_snapshots = MagicMock(
            side_effect=utils.ApiException)
        self.capture_fail_json_call(
            MockSnapshotApi.get_snapshot_alias_failed_msg(), invoke_perform_module=True)

    def test_modify_snapshot_expiration_timestamp_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "expiration_timestamp": '2025-01-18T11:50:20Z',
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.isi_sdk.SnapshotSnapshot = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.MODIFY_SNAPSHOT_PARAMS))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot.assert_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_modify_snapshot_expiration_timestamp_wo_expires_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "expiration_timestamp": '2025-01-18T11:50:20Z',
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT_WO_EXPIRES)
        powerscale_module_mock.isi_sdk.SnapshotSnapshot = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.MODIFY_SNAPSHOT_PARAMS))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot.assert_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_modify_non_existing_path_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "path": "/ifs/non_existing_path",
                                       "expiration_timestamp": '2025-01-18T11:50:20Z',
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        self.capture_fail_json_call(
            MockSnapshotApi.modify_non_existing_path_failed_msg(), invoke_perform_module=True)

    def test_modify_snapshot_expiration_timestamp_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "expiration_timestamp": '2025-01-18T11:50:20Z',
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.isi_sdk.SnapshotSnapshot = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.MODIFY_SNAPSHOT_PARAMS))
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot = MagicMock(
            side_effect=utils.ApiException)
        self.capture_fail_json_call(
            MockSnapshotApi.modify_snapshot_failed_msg(), invoke_perform_module=True)

    def test_modify_snapshot_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "desired_retention": "2",
                                       "retention_unit": "days",
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.isi_sdk.SnapshotSnapshot = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.MODIFY_SNAPSHOT_PARAMS))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot.assert_called()

    def test_modify_snapshot_no_retention_unit_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "desired_retention": "2",
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.isi_sdk.SnapshotSnapshot = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.MODIFY_SNAPSHOT_PARAMS))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot.assert_called()

    def test_modify_snapshot_retention_unit_hours_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "desired_retention": "2",
                                       "retention_unit": "hours",
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.isi_sdk.SnapshotSnapshot = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.MODIFY_SNAPSHOT_PARAMS))
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot.assert_called()

    def test_modify_snapshot_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "desired_retention": "2",
                                       "retention_unit": "days",
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.isi_sdk.SnapshotSnapshot = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.MODIFY_SNAPSHOT_PARAMS))
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot = MagicMock(
            side_effect=utils.ApiException)
        self.capture_fail_json_call(
            MockSnapshotApi.modify_snapshot_failed_msg(), invoke_perform_module=True)

    def test_modify_snapshot_wo_desired_retention_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "retention_unit": "days",
                                       "state": "present"})

        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.isi_sdk.SnapshotSnapshot = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.MODIFY_SNAPSHOT_PARAMS))
        self.capture_fail_json_call(
            MockSnapshotApi.modify_snapshot_wo_desired_retention_failed_msg(), invoke_perform_module=True)

    def test_delete_snapshot_by_name_response(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "state": "absent"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.delete_snapshot_snapshot.assert_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_delete_snapshot_exception(self, powerscale_module_mock):
        self.get_snapshot_args.update({"snapshot_name": self.snapshot_name_1,
                                       "state": "absent"})
        powerscale_module_mock.module.params = self.get_snapshot_args
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.snapshot_api.delete_snapshot_snapshot = MagicMock(
            side_effect=utils.ApiException)
        self.capture_fail_json_call(
            MockSnapshotApi.delete_snapshot_exception_failed_msg(), invoke_perform_module=True)

    def test_compute_expiration_hours(self, powerscale_module_mock):
        """Test _compute_expiration with hours unit."""
        from datetime import datetime, timedelta
        import time

        snap_creation_timestamp = time.time()
        desired_retention = "2"
        retention_unit = "hours"

        result = Snapshot._compute_expiration(
            desired_retention, retention_unit, snap_creation_timestamp)
        expected = snap_creation_timestamp + (2 * 3600)
        assert abs(result - expected) < 1  # Allow 1 second tolerance

    def test_compute_expiration_days(self, powerscale_module_mock):
        """Test _compute_expiration with days unit."""
        from datetime import datetime, timedelta
        import time

        snap_creation_timestamp = time.time()
        desired_retention = "1"
        retention_unit = "days"

        result = Snapshot._compute_expiration(
            desired_retention, retention_unit, snap_creation_timestamp)
        expected = snap_creation_timestamp + (1 * 24 * 3600)
        assert abs(result - expected) < 1  # Allow 1 second tolerance

    def test_compute_expiration_none_retention(self, powerscale_module_mock):
        """Test _compute_expiration with 'none' retention."""
        import time

        snap_creation_timestamp = time.time()
        desired_retention = "none"
        retention_unit = "hours"

        result = Snapshot._compute_expiration(
            desired_retention, retention_unit, snap_creation_timestamp)
        assert result is None

    def test_compute_expiration_none_value(self, powerscale_module_mock):
        """Test _compute_expiration with None retention."""
        import time

        snap_creation_timestamp = time.time()
        desired_retention = None
        retention_unit = "hours"

        result = Snapshot._compute_expiration(
            desired_retention, retention_unit, snap_creation_timestamp)
        assert result is None

    def test_compute_expiration_invalid_unit(self, powerscale_module_mock):
        """Test _compute_expiration with invalid retention unit."""
        import time

        snap_creation_timestamp = time.time()
        desired_retention = "2"
        retention_unit = "invalid"

        result = Snapshot._compute_expiration(
            desired_retention, retention_unit, snap_creation_timestamp)
        assert result is None

    def test_check_timestamp_modified_diff(self, powerscale_module_mock):
        """Test _check_timestamp_modified when timestamps differ by more than 2 minutes."""
        import time
        from datetime import datetime, timedelta

        snap_data = {'expires': time.time()}
        expiration_timestamp = time.time() + 300  # 5 minutes difference
        desired_retention = "2"
        mod_details = {}

        result = powerscale_module_mock._check_timestamp_modified(
            snap_data, expiration_timestamp, desired_retention, mod_details)
        assert result is True
        assert mod_details['is_timestamp_modified'] is True

    def test_check_timestamp_modified_same(self, powerscale_module_mock):
        """Test _check_timestamp_modified when timestamps are the same."""
        import time

        snap_data = {'expires': time.time()}
        expiration_timestamp = snap_data['expires']
        desired_retention = "2"
        mod_details = {}

        result = powerscale_module_mock._check_timestamp_modified(
            snap_data, expiration_timestamp, desired_retention, mod_details)
        assert result is False

    def test_check_timestamp_modified_new_expiration(self, powerscale_module_mock):
        """Test _check_timestamp_modified when existing expires is None."""
        import time

        snap_data = {'expires': None}
        expiration_timestamp = time.time()
        desired_retention = "2"
        mod_details = {}

        result = powerscale_module_mock._check_timestamp_modified(
            snap_data, expiration_timestamp, desired_retention, mod_details)
        assert result is True
        assert mod_details['is_timestamp_modified'] is True

    def test_check_timestamp_modified_set_to_none(self, powerscale_module_mock):
        """Test _check_timestamp_modified when setting expiration to None."""
        import time

        snap_data = {'expires': time.time()}
        expiration_timestamp = None
        desired_retention = "none"
        mod_details = {}

        result = powerscale_module_mock._check_timestamp_modified(
            snap_data, expiration_timestamp, desired_retention, mod_details)
        assert result is True
        assert mod_details['is_timestamp_modified'] is True

    # ------------------------------------------------------------------
    # Story-74631-part1 Phase 3/6 (ER FR-3.3, FR-6, FR-7): check-mode
    # safety and structured diff for snapshot.
    # ------------------------------------------------------------------

    def test_create_snapshot_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: create in check mode makes no write call, changed=True."""
        self.set_module_params(self.get_snapshot_args, {
            "path": "/ifs/ansible_test_snapshot", "access_zone": "sample_zone",
            "snapshot_name": "ansible_test_snapshot", "desired_retention": "2",
            "retention_unit": "days", "alias": None, "new_snapshot_name": None,
            "expiration_timestamp": None, "state": "present"})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(return_value=None)
        powerscale_module_mock.isi_sdk.SnapshotSnapshotCreateParams = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.CREATE_SNAPSHOT_PARAMS))
        powerscale_module_mock.snapshot_api.create_snapshot_snapshot = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.create_snapshot_snapshot.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_delete_snapshot_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: delete in check mode makes no write call, changed=True."""
        self.set_module_params(self.get_snapshot_args, {
            "snapshot_name": self.snapshot_name_1, "state": "absent", "access_zone": "System", "path": None})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.snapshot_api.delete_snapshot_snapshot = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.delete_snapshot_snapshot.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_rename_snapshot_check_mode_no_api_call(self, powerscale_module_mock):
        """AC-001/AC-002: rename in check mode makes no write call, changed=True."""
        self.set_module_params(self.get_snapshot_args, {
            "snapshot_name": self.snapshot_name_1, "new_snapshot_name": "renamed_snap",
            "state": "present", "desired_retention": None, "retention_unit": None,
            "alias": None, "expiration_timestamp": None, "access_zone": "System", "path": None})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot = MagicMock()
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot.assert_not_called()
        assert powerscale_module_mock.module.exit_json.call_args[1]['changed'] is True

    def test_diff_on_create(self, powerscale_module_mock):
        """AC-004/AC-005: create diff has before={} and the create params in after."""
        self.set_module_params(self.get_snapshot_args, {
            "path": "/ifs/ansible_test_snapshot", "access_zone": "sample_zone",
            "snapshot_name": "ansible_test_snapshot", "desired_retention": "2",
            "retention_unit": "days", "alias": "snap_alias_1", "new_snapshot_name": None,
            "expiration_timestamp": None, "state": "present"})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.snapshot_api.get_snapshot_snapshot = MagicMock(return_value=None)
        powerscale_module_mock.isi_sdk.SnapshotSnapshotCreateParams = MagicMock(
            return_value=MockSDKResponse(MockSnapshotApi.CREATE_SNAPSHOT_PARAMS))
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['diff']['before'] == {}
        assert result['diff']['after']['snapshot_name'] == 'ansible_test_snapshot'
        assert 'path' not in result['diff']['after']

    def test_diff_on_delete(self, powerscale_module_mock):
        """AC-004/AC-005: delete diff has after={} and before populated."""
        self.set_module_params(self.get_snapshot_args, {
            "snapshot_name": self.snapshot_name_1, "state": "absent", "access_zone": "System", "path": None})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.snapshot_api.delete_snapshot_snapshot = MagicMock()
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['diff']['after'] == {}
        assert result['diff']['before'] != {}

    def test_diff_on_rename(self, powerscale_module_mock):
        """AC-004/AC-005: rename diff shows old/new name."""
        self.set_module_params(self.get_snapshot_args, {
            "snapshot_name": self.snapshot_name_1, "new_snapshot_name": "renamed_snap",
            "state": "present", "desired_retention": None, "retention_unit": None,
            "alias": None, "expiration_timestamp": None, "access_zone": "System", "path": None})
        powerscale_module_mock.module._diff = True
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot = MagicMock()
        powerscale_module_mock.perform_module_operation()
        result = powerscale_module_mock.module.exit_json.call_args[1]
        assert result['diff']['before']['name'] == self.snapshot_name_1
        assert result['diff']['after']['name'] == 'renamed_snap'


class TestSnapshotMpa(PowerScaleUnitBase):
    """Story 5 (BR-56398): MPA-gated snapshot operations."""

    args = {
        "snapshot_name": "ansible_test_snapshot", "path": None,
        "access_zone": 'System', "new_snapshot_name": None,
        "expiration_timestamp": None, "desired_retention": None,
        "retention_unit": None, "alias": None, "state": "absent",
        "mpa_wait_for_approval": False, "mpa_wait_timeout": 600,
    }

    @pytest.fixture
    def module_object(self, mocker):
        return Snapshot

    @pytest.fixture(autouse=True)
    def existing_snapshot(self, powerscale_module_mock):
        # utils is a shared mock, so give each test its own clients.
        powerscale_module_mock.api_client = MagicMock()
        powerscale_module_mock.snapshot_api = MagicMock()
        powerscale_module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)

    def setup(self, module_mock, params=None):
        self.set_module_params(self.args, params or {})
        return module_mock

    @staticmethod
    def pending(action='Delete Snapshot'):
        return MockApiException(403, MockMpaApi.mpa_pending_body(action))

    def assert_pending_failure(self, module_mock):
        kwargs = module_mock.module.fail_json.call_args.kwargs
        assert kwargs['msg'] == MockMpaApi.MPA_PENDING_MSG
        assert kwargs['mpa_request_id'] == MockMpaApi.MPA_REQUEST_ID
        assert kwargs['mpa_request_status'] == 'pending'

    def test_delete_pending_fails_with_request_id(self, powerscale_module_mock):
        """AC-011, AC-014: a held delete fails with the unchanged ID."""
        self.setup(powerscale_module_mock)
        delete = powerscale_module_mock.snapshot_api.delete_snapshot_snapshot
        delete.side_effect = self.pending()
        self.capture_fail_json_call('MPA request paareq0123456789abcdef',
                                    invoke_perform_module=True)
        self.assert_pending_failure(powerscale_module_mock)
        assert delete.call_count == 1

    def test_delete_waits_and_retries_once(self, powerscale_module_mock):
        """AC-011: with waiting, the delete completes after approval."""
        self.setup(powerscale_module_mock, {'mpa_wait_for_approval': True})
        delete = powerscale_module_mock.snapshot_api.delete_snapshot_snapshot
        delete.side_effect = [self.pending(), None]
        powerscale_module_mock.api_client.call_api.return_value = \
            MockMpaApi.mpa_request_status('approved')
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args.kwargs[
            'changed'] is True
        assert delete.call_count == 2
        path = powerscale_module_mock.api_client.call_api.call_args.args[0]
        assert path == '/platform/23/mpa/requests/' + MockMpaApi.MPA_REQUEST_ID

    @pytest.mark.parametrize('status', ['rejected', 'cancelled'])
    def test_delete_rejected_no_retry(self, powerscale_module_mock, status):
        """AC-011: rejection fails with the ID and no retry."""
        self.setup(powerscale_module_mock, {'mpa_wait_for_approval': True})
        delete = powerscale_module_mock.snapshot_api.delete_snapshot_snapshot
        delete.side_effect = self.pending()
        powerscale_module_mock.api_client.call_api.return_value = \
            MockMpaApi.mpa_request_status(status)
        self.capture_fail_json_call(
            'MPA request %s is %s' % (MockMpaApi.MPA_REQUEST_ID, status),
            invoke_perform_module=True)
        assert delete.call_count == 1

    def test_delete_wait_timeout(self, powerscale_module_mock):
        """AC-011: timeout fails with the ID and the pending status."""
        self.setup(powerscale_module_mock, {'mpa_wait_for_approval': True,
                                            'mpa_wait_timeout': 1})
        powerscale_module_mock.snapshot_api.delete_snapshot_snapshot \
            .side_effect = self.pending()
        powerscale_module_mock.api_client.call_api.return_value = \
            MockMpaApi.mpa_request_status('pending')
        self.capture_fail_json_call('timed out after 1 seconds',
                                    invoke_perform_module=True)
        kwargs = powerscale_module_mock.module.fail_json.call_args.kwargs
        assert kwargs['mpa_request_id'] == MockMpaApi.MPA_REQUEST_ID
        assert kwargs['mpa_request_status'] == 'pending'

    def test_rename_pending_fails_with_request_id(self, powerscale_module_mock):
        """AC-011: a held rename fails with the request ID."""
        self.setup(powerscale_module_mock, {
            'state': 'present', 'new_snapshot_name': 'renamed'})
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot \
            .side_effect = self.pending('Modify Snapshot Name')
        self.capture_fail_json_call('MPA request paareq0123456789abcdef',
                                    invoke_perform_module=True)
        self.assert_pending_failure(powerscale_module_mock)

    def test_modify_expiry_pending_fails_with_request_id(
            self, powerscale_module_mock):
        """AC-011: a held expiry change fails with the request ID."""
        self.setup(powerscale_module_mock, {
            'state': 'present', 'expiration_timestamp': '2025-01-18T11:50:20Z'})
        powerscale_module_mock.snapshot_api.update_snapshot_snapshot \
            .side_effect = self.pending('Modify Snapshot')
        self.capture_fail_json_call('MPA request paareq0123456789abcdef',
                                    invoke_perform_module=True)
        self.assert_pending_failure(powerscale_module_mock)

    def test_modify_expiry_waits_and_retries(self, powerscale_module_mock):
        """AC-011: with waiting, the expiry change completes after approval."""
        self.setup(powerscale_module_mock, {
            'state': 'present', 'expiration_timestamp': '2025-01-18T11:50:20Z',
            'mpa_wait_for_approval': True})
        update = powerscale_module_mock.snapshot_api.update_snapshot_snapshot
        update.side_effect = [self.pending('Modify Snapshot'), None]
        powerscale_module_mock.api_client.call_api.return_value = \
            MockMpaApi.mpa_request_status('approved')
        powerscale_module_mock.perform_module_operation()
        assert update.call_count == 2

    def test_mpa_off_no_extra_api_call(self, powerscale_module_mock):
        """AC-011: with MPA off, behaviour is unchanged and no MPA call."""
        self.setup(powerscale_module_mock, {'mpa_wait_for_approval': True})
        powerscale_module_mock.perform_module_operation()
        powerscale_module_mock.snapshot_api.delete_snapshot_snapshot \
            .assert_called_once()
        powerscale_module_mock.api_client.call_api.assert_not_called()

    def test_non_mpa_error_unchanged(self, powerscale_module_mock):
        """AC-011: a non-MPA error keeps the module's existing message."""
        self.setup(powerscale_module_mock, {'mpa_wait_for_approval': True})
        powerscale_module_mock.snapshot_api.delete_snapshot_snapshot \
            .side_effect = MockApiException(400, 'snapshot is locked')
        self.capture_fail_json_call(
            'Failed to delete snapshot: ansible_test_snapshot with error: '
            'snapshot is locked', invoke_perform_module=True)
        powerscale_module_mock.api_client.call_api.assert_not_called()

    def test_check_mode_no_mpa_call(self, powerscale_module_mock):
        """AC-013: check mode makes no gated call and no MPA call."""
        self.setup(powerscale_module_mock, {'mpa_wait_for_approval': True})
        powerscale_module_mock.module.check_mode = True
        powerscale_module_mock.perform_module_operation()
        assert powerscale_module_mock.module.exit_json.call_args.kwargs[
            'changed'] is True
        powerscale_module_mock.snapshot_api.delete_snapshot_snapshot \
            .assert_not_called()
        powerscale_module_mock.api_client.call_api.assert_not_called()

    def test_argument_spec(self):
        spec = get_snapshot_parameters()
        assert spec['mpa_wait_for_approval'] == {'type': 'bool',
                                                 'default': False}
        assert spec['mpa_wait_timeout'] == {'type': 'int', 'default': 600}
