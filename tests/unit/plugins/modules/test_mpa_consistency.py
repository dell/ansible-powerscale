# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""AC-017: MPA-aware modules report a pending request the same way"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
from mock.mock import MagicMock
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils.shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.snapshot \
    import Snapshot
from ansible_collections.dellemc.powerscale.plugins.modules.snapshotschedule \
    import SnapshotSchedule
from ansible_collections.dellemc.powerscale.plugins.modules.hardening \
    import Hardening
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_mpa_api as MockMpaApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_hardening_api as MockHardening
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_snapshot_api as MockSnapshotApi
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase

MPA = {'mpa_wait_for_approval': False, 'mpa_wait_timeout': 600}
EXPECTED = {
    'msg': MockMpaApi.MPA_PENDING_MSG,
    'mpa_request_id': MockMpaApi.MPA_REQUEST_ID,
    'mpa_request_status': 'pending',
}


def pending(action):
    return MockApiException(403, MockMpaApi.mpa_pending_body(action))


class ConsistencyBase(PowerScaleUnitBase):

    def run_and_capture(self, module_mock, params):
        self.set_module_params(params, {})
        with pytest.raises(SystemExit):
            module_mock.perform_module_operation()
        return module_mock.module.fail_json.call_args.kwargs

    def test_pending_report_is_identical(self, powerscale_module_mock):
        """AC-014, AC-017: same ID, status and wording, ID unchanged."""
        assert self.trigger(powerscale_module_mock) == EXPECTED


class TestSnapshotConsistency(ConsistencyBase):
    @pytest.fixture
    def module_object(self):
        return Snapshot

    def trigger(self, module_mock):
        module_mock.api_client = MagicMock()
        module_mock.snapshot_api = MagicMock()
        module_mock.get_filesystem_snapshot_details = MagicMock(
            return_value=MockSnapshotApi.SNAPSHOT)
        module_mock.snapshot_api.delete_snapshot_snapshot.side_effect = \
            pending('Delete Snapshot')
        return self.run_and_capture(module_mock, dict(
            MPA, snapshot_name='ansible_test_snapshot', path=None,
            access_zone='System', new_snapshot_name=None,
            expiration_timestamp=None, desired_retention=None,
            retention_unit=None, alias=None, state='absent'))


class TestSnapshotScheduleConsistency(ConsistencyBase):
    @pytest.fixture
    def module_object(self):
        return SnapshotSchedule

    def trigger(self, module_mock):
        module_mock.api_client = MagicMock()
        module_mock.api_instance = MagicMock()
        module_mock.get_details = MagicMock(return_value={'schedules': [{
            'name': 'sched', 'alias': None, 'path': '/ifs/a',
            'pattern': 'p', 'schedule': 's', 'duration': 86400}]})
        module_mock.api_instance.delete_snapshot_schedule.side_effect = \
            pending('Delete Snapshot Schedule')
        return self.run_and_capture(module_mock, dict(
            MPA, name='sched', access_zone='System', path=None,
            new_name=None, pattern=None, schedule=None,
            desired_retention=None, retention_unit='hours', alias=None,
            state='absent'))


class TestHardeningConsistency(ConsistencyBase):
    @pytest.fixture
    def module_object(self):
        return Hardening

    def trigger(self, module_mock):
        module_mock.isi_sdk.ClusterApi.return_value.get_cluster_config \
            .return_value = MockSDKResponse(MockHardening.RELEASE_9_15)
        module_mock.api_client = MagicMock()
        module_mock.api_client.call_api.side_effect = \
            MockHardening.FakeCluster({
                MockHardening.LIST_PATH: MockHardening.profiles(),
                ('POST', MockHardening.APPLY_PATH): pending('Apply Hardening')})
        return self.run_and_capture(
            module_mock, dict(MockHardening.HARDENING_ARGS, **MPA))
