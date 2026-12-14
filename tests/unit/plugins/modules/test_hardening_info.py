# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the Hardening Info module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.hardening_info \
    import HardeningInfo, get_hardening_info_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_hardening_api as Mock
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase


class TestHardeningInfo(PowerScaleUnitBase):
    get_module_args = Mock.INFO_ARGS

    @pytest.fixture
    def module_object(self):
        return HardeningInfo

    @pytest.fixture(autouse=True)
    def onefs_version(self, powerscale_module_mock):
        self.set_release(powerscale_module_mock, Mock.RELEASE_9_15)

    @staticmethod
    def set_release(module_mock, release):
        module_mock.isi_sdk.ClusterApi.return_value.get_cluster_config \
            .return_value = MockSDKResponse(release)

    @staticmethod
    def cluster(module_mock, reports=None, **extra):
        routes = {Mock.LIST_PATH: Mock.profiles(root_lockdown=True),
                  Mock.STATE_PATH: Mock.STATE,
                  Mock.REPORTS_PATH: Mock.REPORT if reports is None
                  else reports}
        routes.update(extra)
        module_mock.api_client.call_api.side_effect = Mock.FakeCluster(routes)

    def run(self, module_mock, params=None):
        self.set_module_params(self.get_module_args, params or {})
        module_mock.perform_module_operation()
        return module_mock.module.exit_json.call_args.kwargs

    def test_profiles_and_state(self, powerscale_module_mock):
        """AC-009: profiles with applied status and the service state."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock)
        assert result['changed'] is False
        applied = dict((p['name'], p['applied']) for p in result['profiles'])
        assert applied == {'root-lockdown': True, 'STIG': False}
        assert result['applied_profiles'] == ['root-lockdown']
        assert result['state'] == 'Available'

    def test_reports_and_reboot_nodes(self, powerscale_module_mock):
        """AC-009: the report and the nodes that still need a reboot."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock)
        assert [p['name'] for p in result['reports']['profiles']] == \
            ['root-lockdown', 'STIG']
        assert result['reports_message'] is None
        assert result['reboot_required_nodes'] == [
            {'profile': 'root-lockdown', 'lnn': 2, 'name': 'node-2',
             'status': 'Reboot Required'}]

    def test_reboot_nodes_from_rule_message(self, powerscale_module_mock):
        """Live OneFS: reboot hint is in a node rule, status is Not Compliant."""
        report = {"report": {"profiles": [
            {"name": "root-lockdown", "applied": True,
             "nodes": [Mock.REBOOT_RULE_NODE,
                       {"lnn": 2, "name": "Node 2", "status": "Compliant",
                        "rules": []}]}]}}
        self.cluster(powerscale_module_mock, reports=report)
        result = self.run(powerscale_module_mock)
        assert result['reboot_required_nodes'] == [
            {'profile': 'root-lockdown', 'lnn': 1, 'name': 'Node 1',
             'status': 'Not Compliant'}]

    def test_reboot_rule_message_ignored_when_applied(
            self, powerscale_module_mock):
        """An applied rule's reboot text does not flag the node."""
        node = {"lnn": 1, "name": "Node 1", "status": "Compliant",
                "rules": [{"name": "r", "status": "Applied",
                           "error_message": "reboot done"}]}
        report = {"report": {"profiles": [
            {"name": "root-lockdown", "applied": True, "nodes": [node]}]}}
        self.cluster(powerscale_module_mock, reports=report)
        assert self.run(powerscale_module_mock)['reboot_required_nodes'] == []

    def test_report_profile_filter(self, powerscale_module_mock):
        """AC-009: report_profile limits the report to one profile."""
        self.cluster(powerscale_module_mock)
        result = self.run(powerscale_module_mock,
                          {'report_profile': 'STIG'})
        assert [p['name'] for p in result['reports']['profiles']] == ['STIG']
        assert result['reboot_required_nodes'] == []

    def test_report_profile_unknown_fails(self, powerscale_module_mock):
        """AC-009: an unknown report_profile names the valid profiles."""
        self.cluster(powerscale_module_mock)
        self.set_module_params(self.get_module_args,
                               {'report_profile': 'bogus'})
        self.capture_fail_json_call(
            'Unknown profile. Valid profiles: root-lockdown, STIG',
            invoke_perform_module=True)

    def test_license_not_installed(self, powerscale_module_mock):
        """AC-009: no Hardening license gives reports null, no failure."""
        self.cluster(powerscale_module_mock, reports=MockApiException(
            403, Mock.LICENSE_NOT_INSTALLED_ERROR))
        result = self.run(powerscale_module_mock)
        assert result['reports'] is None
        assert result['reports_message'] == \
            'Hardening license is not installed'
        assert result['reboot_required_nodes'] == []
        assert result['profiles']
        powerscale_module_mock.module.fail_json.assert_not_called()

    @pytest.mark.parametrize('reports', [
        MockApiException(404, '{"errors": [{"code": "AEC_NOT_FOUND", '
                              '"message": "No report found"}]}'),
        {'report': {'profiles': []}},
        {'report': None},
        {},
    ])
    def test_no_report(self, powerscale_module_mock, reports):
        """AC-009: no generated report gives reports null, no failure."""
        self.cluster(powerscale_module_mock, reports=reports)
        result = self.run(powerscale_module_mock)
        assert result['reports'] is None
        assert result['reports_message'] == 'No hardening report available'
        powerscale_module_mock.module.fail_json.assert_not_called()

    def test_other_forbidden_error_fails(self, powerscale_module_mock):
        """AC-009: a privilege error on reports is not swallowed."""
        self.cluster(powerscale_module_mock, reports=MockApiException(
            403, Mock.PRIVILEGE_ERROR))
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call('Privilege check failed',
                                    invoke_perform_module=True)

    def test_list_error_fails(self, powerscale_module_mock):
        """AC-009: an error reading profiles fails the module."""
        self.cluster(powerscale_module_mock, **{
            Mock.LIST_PATH: MockApiException(500, 'internal failure')})
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call('internal failure',
                                    invoke_perform_module=True)

    def test_check_mode_is_read_only(self, powerscale_module_mock):
        """AC-013: check mode issues only GET calls."""
        self.cluster(powerscale_module_mock)
        powerscale_module_mock.module.check_mode = True
        result = self.run(powerscale_module_mock)
        assert result['changed'] is False
        calls = powerscale_module_mock.api_client.call_api.call_args_list
        assert {c.args[1] for c in calls} == {'GET'}

    def test_old_onefs_fails(self, powerscale_module_mock):
        """AC-013: OneFS older than 9.14 fails with the named message."""
        self.set_module_params(self.get_module_args, {})
        self.set_release(powerscale_module_mock, Mock.RELEASE_9_13)
        self.capture_fail_json_call(
            'This module requires OneFS 9.14 or later',
            invoke_perform_module=True)
        powerscale_module_mock.api_client.call_api.assert_not_called()

    def test_argument_spec(self):
        spec = get_hardening_info_parameters()
        assert spec == {'report_profile': {'type': 'str'}}
