# Copyright: (c) 2025-2026, Dell Technologies
# Conftest to handle ansible-core 2.19+ argparse compatibility with pytest

import sys
import json
import os
import pytest
from mock.mock import MagicMock, PropertyMock


from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell import utils as _utils

UTILS_PATH = 'ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell.utils'


@pytest.fixture(autouse=True, scope="function")
def _restore_shared_utils_module():
    """Undo direct assignments on the shared utils module after every test.

    Several tests set functions on utils directly (for example utils.determine_error = MagicMock())
    and never restore them, which breaks tests that run later in the same process. Take a copy of the
    module attributes before the test and put them back afterwards. It also gives each test its own
    utils.isi_sdk mock.
    """
    saved = dict(vars(_utils))
    # utils.isi_sdk is one shared mock, so anything a test sets on an API object created from it
    # (for example SyncApi(...).list_sync_jobs) would stay for later tests. Use a fresh one per test.
    fresh_sdk = MagicMock()
    type(fresh_sdk).major = PropertyMock(return_value=9)
    type(fresh_sdk).minor = PropertyMock(return_value=7)
    _utils.isi_sdk = fresh_sdk
    yield
    for name in list(vars(_utils)):
        if name not in saved:
            delattr(_utils, name)
    for name, value in saved.items():
        if vars(_utils).get(name) is not value:
            setattr(_utils, name, value)


def get_test_password():
    """Get test password from environment or use a secure default."""
    return os.environ.get('TEST_API_PASSWORD', 'test_api_secure_default')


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
