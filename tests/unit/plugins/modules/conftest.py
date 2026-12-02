# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2025-2026, Dell Technologies
# Conftest to handle ansible-core 2.19+ argparse compatibility with pytest

import sys
import json
import os
import pytest
from mock.mock import MagicMock


from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell import utils as _utils

UTILS_PATH = 'ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell.utils'

# Some other test modules assign mocks directly on the shared utils module and never restore them
# (for example test_filesystem.py sets utils.determine_error). Keep the real functions, taken at
# import time before any test runs, so the MPA, hardening and reboot tests do not depend on test order.
# Remove this guard once those tests use mocker.patch.
_LEAKY_UTILS_FUNCTIONS = (
    'determine_error', 'get_acl_object', 'get_size_bytes', 'convert_size_with_unit',
    'validate_threshold_overhead_parameter', 'get_threshold_overhead_parameter',
    'get_network_pool_details', 'get_nfs_map_object',
)
_REAL_UTILS_FUNCTIONS = {name: getattr(_utils, name) for name in _LEAKY_UTILS_FUNCTIONS if hasattr(_utils, name)}
_GUARDED_TEST_MODULES = ('test_mpa', 'test_hardening', 'test_cluster_reboot')


def get_test_password():
    """Get test password from environment or use a secure default."""
    return os.environ.get('TEST_API_PASSWORD', 'test_api_secure_default')


@pytest.fixture(autouse=True, scope="function")
def _restore_shared_utils_functions(request, monkeypatch):
    """Put back the real utils functions before each MPA, hardening and reboot test."""
    if request.module.__name__.rsplit('.', 1)[-1].startswith(_GUARDED_TEST_MODULES):
        for name, real in _REAL_UTILS_FUNCTIONS.items():
            monkeypatch.setattr(_utils, name, real)


@pytest.fixture(autouse=True, scope="function")
def _patch_ansible_for_unit_tests(monkeypatch, mocker):
    """Patch ansible-core 2.19 argparse and SDK connection for unit tests.

    Ansible-core 2.19 changed _load_params to use argparse which conflicts
    with pytest command-line arguments. This fixture provides the required
    module arguments via sys.argv so AnsibleModule can initialize properly.
    It also mocks SDK connection functions to prevent real API calls.
    """
    args = {
        "ANSIBLE_MODULE_ARGS": {
            "onefs_host": "test.example.com",
            "api_user": "admin",
            "api_password": get_test_password(),
            "verify_ssl": "False"
        }
    }
    monkeypatch.setattr(
        sys, 'argv',
        [sys.argv[0], json.dumps(args)]
    )

    # Mock SDK validation and connection to prevent real API calls
    mocker.patch(
        f'{UTILS_PATH}.validate_module_pre_reqs',
        return_value=dict(all_packages_found=True, error_message=None)
    )
    mocker.patch(
        f'{UTILS_PATH}.get_powerscale_connection',
        return_value=MagicMock()
    )
    # Create SDK mock with proper major/minor attributes
    from mock.mock import PropertyMock
    sdk_mock = MagicMock()
    type(sdk_mock).major = PropertyMock(return_value=9)
    type(sdk_mock).minor = PropertyMock(return_value=7)
    mocker.patch(
        f'{UTILS_PATH}.get_powerscale_sdk',
        return_value=sdk_mock
    )
