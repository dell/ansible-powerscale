# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for the Hardening Report module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
# pylint: disable=unused-import
from ansible_collections.dellemc.powerscale\
    .tests.unit.plugins.module_utils\
    .shared_library.initial_mock \
    import utils

from ansible_collections.dellemc.powerscale.plugins.modules.hardening_report \
    import HardeningReport, get_hardening_report_parameters
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    import mock_hardening_api as Mock
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_sdk_response import MockSDKResponse
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .mock_api_exception import MockApiException
from ansible_collections.dellemc.powerscale.tests.unit.plugins.module_utils \
    .shared_library.powerscale_unit_base import PowerScaleUnitBase


def report(time, node_status='Not Compliant', rules=None):
    """A report with one root-lockdown node, generated at time."""
    return {"report": {"profiles": [
        {"name": "root-lockdown", "applied": True,
         "cluster_wide": {"status": "Applied", "time": time, "rules": []},
         "nodes": [{"lnn": 1, "name": "Node 1", "status": node_status,
                    "time": time, "rules": rules or []}]},
        {"name": "STIG", "applied": False,
         "cluster_wide": {"status": "Not Applied", "time": time,
                          "rules": []},
         "nodes": []}]}}


REBOOT_RULE = [{"name": "check_rlm_sysctls", "status": "Not Applied",
                "error_message": "Node reboot is required to update "
                                 "root-lockdown status"}]


class TestHardeningReport(PowerScaleUnitBase):
    get_module_args = Mock.REPORT_ARGS

    @pytest.fixture
    def module_object(self):
        return HardeningReport

    @pytest.fixture(autouse=True)
    def onefs_version(self, powerscale_module_mock):
        self.set_release(powerscale_module_mock, Mock.RELEASE_9_15)

    @pytest.fixture(autouse=True)
    def no_sleep(self, mocker):
        return mocker.patch(
            'ansible_collections.dellemc.powerscale.plugins.modules'
            '.hardening_report.time.sleep')

    @staticmethod
    def set_release(module_mock, release):
        module_mock.isi_sdk.ClusterApi.return_value.get_cluster_config \
            .return_value = MockSDKResponse(release)

    @staticmethod
    def cluster(module_mock, reports, post=None):
        routes = {Mock.LIST_PATH: Mock.profiles(root_lockdown=True),
                  ('GET', Mock.REPORTS_PATH): reports,
                  ('POST', Mock.REPORTS_PATH): {"message": "Accepted"}
                  if post is None else post}
        fake = Mock.FakeCluster(routes)
        module_mock.api_client.call_api.side_effect = fake
        return fake

    def run(self, module_mock, params=None):
        self.set_module_params(self.get_module_args, params or {})
        module_mock.perform_module_operation()
        return module_mock.module.exit_json.call_args.kwargs

    @staticmethod
    def posts(module_mock):
        return [c.args[0] for c in module_mock.api_client.call_api.call_args_list
                if c.args[1] == 'POST']

    def test_creates_report_and_returns_new_one(self, powerscale_module_mock):
        """The new report is returned once it is newer than the old one."""
        self.cluster(powerscale_module_mock,
                     [report(100, rules=REBOOT_RULE), report(200, 'Compliant')])
        result = self.run(powerscale_module_mock)
        assert result['changed'] is True
        assert self.posts(powerscale_module_mock) == [Mock.REPORTS_PATH]
        assert result['reports']['profiles'][0]['nodes'][0]['time'] == 200
        assert result['reboot_required_nodes'] == []

    def test_waits_until_report_is_newer(self, powerscale_module_mock,
                                         no_sleep):
        """A report that is not newer is read again."""
        self.cluster(powerscale_module_mock, [
            report(100), report(100), report(100), report(300)])
        result = self.run(powerscale_module_mock)
        assert result['reports']['profiles'][0]['nodes'][0]['time'] == 300
        assert no_sleep.call_count == 2

    def test_new_report_with_earlier_time(self, powerscale_module_mock):
        """The cluster clock can step back after a reboot; still a new report."""
        self.cluster(powerscale_module_mock, [report(500), report(100)])
        result = self.run(powerscale_module_mock)
        assert result['reports']['profiles'][0]['nodes'][0]['time'] == 100

    def test_reboot_nodes_from_rule_message(self, powerscale_module_mock):
        """A node rule that asks for a reboot flags the node."""
        self.cluster(powerscale_module_mock,
                     [report(100), report(200, rules=REBOOT_RULE)])
        result = self.run(powerscale_module_mock)
        assert result['reboot_required_nodes'] == [
            {'profile': 'root-lockdown', 'lnn': 1, 'name': 'Node 1',
             'status': 'Not Compliant'}]

    def test_reboot_rule_message_ignored_after_removal(
            self, powerscale_module_mock):
        """Once the profile is removed the rule message is not a reboot."""
        removed = report(200, rules=REBOOT_RULE)
        removed['report']['profiles'][0]['applied'] = False
        self.cluster(powerscale_module_mock, [report(100), removed])
        assert self.run(powerscale_module_mock)['reboot_required_nodes'] == []

    def test_no_previous_report(self, powerscale_module_mock):
        """With no report yet, any new report counts."""
        self.cluster(powerscale_module_mock, [
            MockApiException(404, '{"errors": []}'), report(50)])
        result = self.run(powerscale_module_mock)
        assert result['reports']['profiles'][0]['nodes'][0]['time'] == 50

    def test_report_profile_filter(self, powerscale_module_mock):
        """report_profile limits the report to one profile."""
        self.cluster(powerscale_module_mock, [report(100), report(200)])
        result = self.run(powerscale_module_mock,
                          {'report_profile': 'STIG'})
        assert [p['name'] for p in result['reports']['profiles']] == ['STIG']
        assert result['reboot_required_nodes'] == []

    def test_unknown_report_profile_fails(self, powerscale_module_mock):
        """An unknown report_profile names the valid profiles."""
        self.cluster(powerscale_module_mock, [report(100)])
        self.set_module_params(self.get_module_args,
                               {'report_profile': 'bogus'})
        self.capture_fail_json_call(
            'Unknown profile. Valid profiles: root-lockdown, STIG',
            invoke_perform_module=True)
        assert self.posts(powerscale_module_mock) == []

    def test_timeout_fails(self, powerscale_module_mock, mocker):
        """No new report in wait_timeout fails the module."""
        self.cluster(powerscale_module_mock, [report(100)])
        mocker.patch(
            'ansible_collections.dellemc.powerscale.plugins.modules'
            '.hardening_report.time.time', side_effect=[0, 1, 400, 401])
        self.set_module_params(self.get_module_args, {'wait_timeout': 300})
        self.capture_fail_json_call(
            'was not generated within 300 seconds',
            invoke_perform_module=True)

    def test_check_mode_creates_nothing(self, powerscale_module_mock):
        """Check mode returns the existing report and posts nothing."""
        self.cluster(powerscale_module_mock, [report(100)])
        powerscale_module_mock.module.check_mode = True
        result = self.run(powerscale_module_mock)
        assert result['changed'] is True
        assert result['reports']['profiles'][0]['nodes'][0]['time'] == 100
        assert self.posts(powerscale_module_mock) == []

    def test_license_not_installed_fails(self, powerscale_module_mock):
        """No Hardening license fails with a clear message."""
        self.cluster(powerscale_module_mock, [report(100)],
                     post=MockApiException(403, Mock.LICENSE_NOT_INSTALLED_ERROR))
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call('Hardening license is not installed',
                                    invoke_perform_module=True)

    def test_post_error_fails(self, powerscale_module_mock):
        """Another API error fails with the cluster message."""
        self.cluster(powerscale_module_mock, [report(100)],
                     post=MockApiException(500, Mock.PRIVILEGE_ERROR))
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call('POST /platform/16/hardening/reports '
                                    'failed with error',
                                    invoke_perform_module=True)

    def test_old_onefs_fails(self, powerscale_module_mock):
        """OneFS older than 9.14 is refused."""
        self.set_release(powerscale_module_mock, Mock.RELEASE_9_13)
        self.cluster(powerscale_module_mock, [report(100)])
        self.set_module_params(self.get_module_args, {})
        self.capture_fail_json_call('9.14', invoke_perform_module=True)
        assert self.posts(powerscale_module_mock) == []

    def test_argument_spec(self):
        assert get_hardening_report_parameters() == {
            'report_profile': {'type': 'str'},
            'wait_timeout': {'type': 'int', 'default': 300}}
