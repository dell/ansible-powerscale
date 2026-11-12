# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2025-2026 Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for SyncIQ Reports module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import json

import pytest
from mock.mock import MagicMock
from ansible_collections.dellemc.powerscale.plugins.modules.synciqreports \
    import SyncIQReports


class TestSyncIQReports:
    """Test class for SyncIQReports helper methods"""

    @pytest.fixture
    def module_mock(self, mocker):
        """Create a mock SyncIQReports module."""
        module = mocker.MagicMock(spec=SyncIQReports)
        module.module = mocker.MagicMock()
        module.module.params = {'id': None, 'name': None}
        return module

    def test_resolve_report_id_with_id(self, module_mock):
        """Test _resolve_report_id when id is provided."""
        module_mock.module.params = {'id': 'report123', 'name': None}

        result = SyncIQReports._resolve_report_id(module_mock)

        assert result == 'report123'
        module_mock.module.fail_json.assert_not_called()

    def test_resolve_report_id_with_name(self, module_mock):
        """Test _resolve_report_id when name is provided."""
        module_mock.module.params = {'id': None, 'name': 'report_name'}
        module_mock.get_report_id = MagicMock(return_value='report456')

        result = SyncIQReports._resolve_report_id(module_mock)

        assert result == 'report456'
        module_mock.get_report_id.assert_called_once_with('report_name')

    def test_resolve_report_id_without_id_or_name(self, module_mock):
        """Test _resolve_report_id when neither id nor name is provided."""
        module_mock.module.params = {'id': None, 'name': None}
        module_mock.module.fail_json = MagicMock()

        SyncIQReports._resolve_report_id(module_mock)

        module_mock.module.fail_json.assert_called_once_with(
            msg='Please provide a valid report id or valid report name')

    @staticmethod
    def _raw_response(payload):
        response = MagicMock()
        response.data = json.dumps(payload).encode()
        return response

    def test_get_raw_bypasses_model_enum_validation(self):
        """Reports with an action unknown to the SDK model are returned as-is."""
        payload = {'reports': [{'id': 'r1', 'policy_name': 'p1',
                                'action': 'resync_prep_domain_mark'}]}
        api_call = MagicMock(return_value=self._raw_response(payload))

        result = SyncIQReports._get_raw(api_call, 'r1')

        assert result == payload
        api_call.assert_called_once_with('r1', _preload_content=False)

    def test_get_report_id_with_new_onefs_action(self, module_mock):
        """get_report_id resolves a name when another report has a new action value."""
        payload = {'reports': [
            {'id': 'r0', 'policy_name': 'other', 'action': 'resync_prep_domain_mark'},
            {'id': 'r1', 'policy_name': 'wanted', 'action': 'run'}]}
        module_mock._get_raw = SyncIQReports._get_raw
        module_mock.synciq_api = MagicMock()
        module_mock.synciq_api.get_sync_reports.return_value = self._raw_response(payload)

        assert SyncIQReports.get_report_id(module_mock, 'wanted') == 'r1'
        module_mock.module.fail_json.assert_not_called()

    def test_get_synciq_sub_reports_returns_raw_payload(self, module_mock):
        """Sub-report listing returns the decoded payload."""
        payload = {'subreports': [{'id': 1, 'action': 'resync_prep_domain_mark'}]}
        module_mock._get_raw = SyncIQReports._get_raw
        module_mock.synciq_reports_api = MagicMock()
        module_mock.synciq_reports_api.get_report_subreports.return_value = \
            self._raw_response(payload)

        assert SyncIQReports.get_synciq_sub_reports(module_mock, 'r1') == payload
