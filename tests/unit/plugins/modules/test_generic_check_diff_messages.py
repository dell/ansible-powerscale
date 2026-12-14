# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Story-74631-part2 Phase 4 (AC-007): regression guard asserting that none
of the 34 modules in scope for ER-Ansible-BR74631-001 return a generic
check/diff placeholder message (e.g. "Settings would be changed") in place
of structured diff data. A real audit of the source at part2 Phase 4 found
no such phrasing anywhere in these modules; this test locks that finding in
so a future change introducing one is caught in CI rather than in review.
"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import re
from pathlib import Path

import pytest

MODULES_DIR = Path(__file__).parents[4] / "plugins" / "modules"

# All 34 modules remediated by ER-Ansible-BR74631-001 (Story-74631 parts 1-3).
IN_SCOPE_MODULES = [
    "accesszone", "alert_settings", "cluster_services", "filepoolpolicy",
    "filesystem", "group", "groupnet", "networkrule", "networksettings",
    "nfs_alias", "nfs_default_settings", "nfs_global_settings",
    "nfs_zone_settings", "role", "s3_bucket", "s3_key", "server_certificate",
    "settings", "smartpoolsettings", "smartquota", "smb", "smb_file",
    "smb_global_settings", "snapshot", "snapshotschedule", "snmp_settings",
    "storagepooltier", "subnet", "synciq_global_settings",
    "synciqcertificate", "synciqjob", "synciqrules", "user",
    "user_mapping_rule",
]

# Matches a generic "would be <verb>" placeholder assigned to a message
# string (e.g. msg="Settings would be changed"), but not the standard
# Ansible documentation sentence describing what check_mode does in the
# abstract ("Reports whether changes would be made without applying them.").
GENERIC_MESSAGE_PATTERN = re.compile(
    r'''["'][^"']*\bwould be (changed|modified|updated|applied)\b[^"']*["']''',
    re.IGNORECASE,
)
DOCUMENTATION_EXEMPTION = "would be made without applying them"


@pytest.mark.parametrize("module_name", IN_SCOPE_MODULES)
def test_module_has_no_generic_check_diff_message(module_name):
    """No in-scope module returns a generic 'would be changed'-style
    message in place of structured diff data (AC-007)."""
    content = (MODULES_DIR / f"{module_name}.py").read_text(encoding="utf-8")

    for match in GENERIC_MESSAGE_PATTERN.finditer(content):
        if DOCUMENTATION_EXEMPTION in match.group(0):
            continue
        pytest.fail(
            f"{module_name}.py contains a generic check/diff placeholder "
            f"message: {match.group(0)!r}. Replace it with a specific "
            "message and structured diff data (ER FR-2.2 S4, AC-007)."
        )
