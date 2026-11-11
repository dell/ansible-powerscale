# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2025 Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Unit Tests for SyncIQ Rules module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import pytest
from mock.mock import MagicMock
from ansible_collections.dellemc.powerscale.plugins.modules.synciqrules \
    import SynciqRules


class TestSynciqRules:
    """Test class for SynciqRules helper methods"""

    @pytest.fixture
    def module_mock(self, mocker):
        """Create a mock SynciqRules module."""
        module = mocker.MagicMock(spec=SynciqRules)
        module.module = mocker.MagicMock()
        return module

    def test_validate_sync_rule_params_with_id(self, module_mock):
        """Test _validate_sync_rule_params when sync_rule_id is provided."""
        sync_rule_id = "rule123"
        rule_type = "type1"
        limit = 100
        schedule = {"days_of_week": "Mon", "begin": "00:00", "end": "23:59"}
        enabled = True
        state = "present"

        SynciqRules._validate_sync_rule_params(
            module_mock, sync_rule_id, rule_type, limit, schedule, enabled,
            state)

        module_mock.module.fail_json.assert_not_called()

    def test_validate_sync_rule_params_missing_rule_type(self, module_mock):
        """Test _validate_sync_rule_params when rule_type is missing."""
        sync_rule_id = None
        rule_type = None
        limit = 100
        schedule = {"days_of_week": "Mon", "begin": "00:00", "end": "23:59"}
        enabled = True
        state = "present"
        module_mock.module.fail_json = MagicMock()

        SynciqRules._validate_sync_rule_params(
            module_mock, sync_rule_id, rule_type, limit, schedule, enabled,
            state)

        module_mock.module.fail_json.assert_called_once()

    def test_validate_sync_rule_params_missing_limit(self, module_mock):
        """Test _validate_sync_rule_params when limit is missing."""
        sync_rule_id = None
        rule_type = "type1"
        limit = None
        schedule = {"days_of_week": "Mon", "begin": "00:00", "end": "23:59"}
        enabled = True
        state = "present"
        module_mock.module.fail_json = MagicMock()

        SynciqRules._validate_sync_rule_params(
            module_mock, sync_rule_id, rule_type, limit, schedule, enabled,
            state)

        module_mock.module.fail_json.assert_called_once()

    def test_validate_sync_rule_params_missing_days_of_week(self, module_mock):
        """Test _validate_sync_rule_params when days_of_week is missing."""
        sync_rule_id = None
        rule_type = "type1"
        limit = 100
        schedule = {"days_of_week": None, "begin": "00:00", "end": "23:59"}
        enabled = True
        state = "present"
        module_mock.module.fail_json = MagicMock()

        SynciqRules._validate_sync_rule_params(
            module_mock, sync_rule_id, rule_type, limit, schedule, enabled,
            state)

        module_mock.module.fail_json.assert_called_once()

    def test_validate_sync_rule_params_missing_enabled(self, module_mock):
        """Test _validate_sync_rule_params when enabled is missing."""
        sync_rule_id = None
        rule_type = "type1"
        limit = 100
        schedule = {"days_of_week": "Mon", "begin": "00:00", "end": "23:59"}
        enabled = None
        state = "present"
        module_mock.module.fail_json = MagicMock()

        SynciqRules._validate_sync_rule_params(
            module_mock, sync_rule_id, rule_type, limit, schedule, enabled,
            state)

        module_mock.module.fail_json.assert_called_once()

    # ------------------------------------------------------------------
    # Story-74631-part1 Phase 3/6 (ER FR-3.3, FR-6, FR-7): check-mode
    # safety and structured diff for synciqrules.
    # ------------------------------------------------------------------

    def test_create_sync_rule_check_mode_no_api_call(self, module_mock):
        """AC-001/AC-002: create in check mode makes no write call, no real id returned."""
        module_mock.module.check_mode = True
        module_mock.api_instance = MagicMock()
        result = SynciqRules.create_sync_rule(module_mock, {"description": "rule1"})
        module_mock.api_instance.create_sync_rule.assert_not_called()
        assert result is None

    def test_modify_sync_rule_check_mode_no_api_call(self, module_mock):
        """AC-001/AC-002: update in check mode makes no write call, changed=True."""
        module_mock.module.check_mode = True
        module_mock.api_instance = MagicMock()
        result = SynciqRules.modify_sync_rule(module_mock, "rule123", {"limit": 10})
        module_mock.api_instance.update_sync_rule.assert_not_called()
        assert result is True

    def test_delete_sync_rule_check_mode_no_api_call(self, module_mock):
        """AC-001/AC-002: delete in check mode makes no write call, changed=True."""
        module_mock.module.check_mode = True
        module_mock.api_instance = MagicMock()
        result = SynciqRules.delete_sync_rule(module_mock, "rule123")
        module_mock.api_instance.delete_sync_rule.assert_not_called()
        assert result is True

    def test_handle_rule_creation_diff(self, module_mock):
        """AC-004/AC-005: create diff has before={} and the rule params in after."""
        module_mock.module.check_mode = False
        module_mock.module._diff = True
        module_mock.module_params = {}
        module_mock.create_sync_rule = MagicMock(return_value="rule123")
        result = {'create_synciq_rule': False}
        sync_rule_dict = {"description": "rule1", "limit": 50}
        returned_id = SynciqRules._handle_rule_creation(module_mock, sync_rule_dict, result)
        assert returned_id == "rule123"
        assert result['diff']['before'] == {}
        assert result['diff']['after']['description'] == 'rule1'

    def test_handle_rule_modification_diff(self, module_mock):
        """AC-004/AC-005: update diff shows only differing keys."""
        module_mock.module._diff = True
        module_mock.module_params = {}
        module_mock.is_sync_rule_modifiable = MagicMock(return_value={"limit": 100})
        module_mock.modify_sync_rule = MagicMock(return_value=True)
        rule_details = {"limit": 50}
        result = {'modify_synciq_rule': False}
        SynciqRules._handle_rule_modification(
            module_mock, "rule123", rule_details, {"limit": 100}, result)
        assert result['diff']['before']['limit'] == 50
        assert result['diff']['after']['limit'] == 100

    def test_handle_rule_deletion_diff(self, module_mock):
        """AC-004/AC-005: delete diff has after={} and before populated."""
        module_mock.module._diff = True
        module_mock.module_params = {}
        module_mock.is_sync_rule_modifiable = MagicMock(return_value={})
        module_mock.delete_sync_rule = MagicMock(return_value=True)
        rule_details = {"description": "rule1", "limit": 50}
        result = {'delete_synciq_rule': False}
        SynciqRules._handle_rule_deletion(
            module_mock, "rule123", rule_details, {"description": "rule1", "limit": 50}, result)
        assert result['diff']['after'] == {}
        assert result['diff']['before'] != {}

    def test_validate_sync_rule_params_absent_without_id(self, module_mock):
        """Test _validate_sync_rule_params when state is absent but no id
        provided."""
        sync_rule_id = None
        rule_type = "type1"
        limit = 100
        schedule = {"days_of_week": "Mon", "begin": "00:00", "end": "23:59"}
        enabled = True
        state = "absent"
        module_mock.module.fail_json = MagicMock()

        SynciqRules._validate_sync_rule_params(
            module_mock, sync_rule_id, rule_type, limit, schedule, enabled,
            state)

        module_mock.module.fail_json.assert_called_once()
