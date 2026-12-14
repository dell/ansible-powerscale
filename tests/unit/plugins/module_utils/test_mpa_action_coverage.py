# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Coverage check for MPA privileged actions (BR-56398 AC-016, AC-016b).

Every privileged action in the saved privilege-action metadata must have an
entry in mpa_action_coverage.json, naming either the owning module or the
reason it is out of scope. Replace the saved metadata with a live capture of
GET /platform/23/mpa/settings/privilege-action/metadata when one is available.
"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import json
import os
import re

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
MODULES_DIR = os.path.normpath(
    os.path.join(HERE, '..', '..', '..', '..', 'plugins', 'modules'))
METADATA_FILE = os.path.join(HERE, 'mpa_privilege_action_metadata.json')
COVERAGE_FILE = os.path.join(HERE, 'mpa_action_coverage.json')
IPV4 = re.compile(r'\b(?:\d{1,3}\.){3}\d{1,3}\b')


def load(path):
    with open(path) as handle:
        return json.load(handle)


def metadata_actions(metadata):
    """Return the set of 'service/action' keys in a metadata response."""
    keys = set()
    for service in metadata.get('privileged-actions-metadata') or []:
        for item in service.get('actions') or []:
            action = (item.get('action_metadata') or {}).get('id')
            keys.add('%s/%s' % (service.get('service'), action))
    return keys


def coverage_problems(metadata, coverage, module_exists):
    """Return a list of problems; empty when the mapping is complete."""
    problems = []
    actions = metadata_actions(metadata)
    entries = coverage.get('actions') or {}
    for key in sorted(actions - set(entries)):
        problems.append('unmapped action: %s' % key)
    for key in sorted(set(entries) - actions):
        problems.append('stale entry, not in metadata: %s' % key)
    for key, entry in sorted(entries.items()):
        owner = entry.get('owning_module')
        reason = entry.get('out_of_scope_reason')
        if bool(owner) == bool(reason):
            problems.append('%s: set exactly one of owning_module and '
                            'out_of_scope_reason' % key)
        if owner and not module_exists(owner) and not entry.get('planned_by'):
            problems.append('%s: owning module %s does not exist and no '
                            'planned_by story is given' % (key, owner))
    return problems


def module_exists(name):
    return os.path.isfile(os.path.join(MODULES_DIR, name + '.py'))


@pytest.fixture(scope='module')
def metadata():
    return load(METADATA_FILE)


@pytest.fixture(scope='module')
def coverage():
    return load(COVERAGE_FILE)


def test_every_action_is_mapped(metadata, coverage):
    """AC-016: every action maps to an owner or an out-of-scope reason."""
    assert coverage_problems(metadata, coverage, module_exists) == []


def test_baseline_size(metadata):
    """The documented baseline is the union of the two Dell tables."""
    assert len(metadata_actions(metadata)) == 15


def test_unmapped_action_fails(metadata, coverage):
    """AC-016b: a metadata action with no entry is reported."""
    extra = json.loads(json.dumps(metadata))
    extra['privileged-actions-metadata'].append({
        'service': 'nfs', 'actions': [
            {'action_metadata': {'id': 'delete_export'}}]})
    assert coverage_problems(extra, coverage, module_exists) == [
        'unmapped action: nfs/delete_export']


def test_stale_entry_fails(metadata, coverage):
    """A mapping entry for an action that is gone is reported."""
    extra = json.loads(json.dumps(coverage))
    extra['actions']['nfs/delete_export'] = {
        'component': 'NFS', 'out_of_scope_reason': 'test'}
    assert coverage_problems(metadata, extra, module_exists) == [
        'stale entry, not in metadata: nfs/delete_export']


@pytest.mark.parametrize('entry, problem', [
    ({'component': 'x'}, 'set exactly one'),
    ({'component': 'x', 'owning_module': 'snapshot',
      'out_of_scope_reason': 'y'}, 'set exactly one'),
    ({'component': 'x', 'owning_module': 'no_such_module'},
     'does not exist'),
])
def test_invalid_entry_fails(metadata, coverage, entry, problem):
    """Entries need exactly one of owner and reason; owners must exist."""
    broken = json.loads(json.dumps(coverage))
    broken['actions']['snapshot/delete_snapshot'] = entry
    problems = coverage_problems(metadata, broken, module_exists)
    assert len(problems) == 1 and problem in problems[0]


def test_planned_owner_allowed(metadata, coverage):
    """A module not yet built is allowed when a story plans it."""
    planned = json.loads(json.dumps(coverage))
    planned['actions']['snapshot/delete_snapshot'] = {
        'component': 'Snapshot', 'owning_module': 'future_module',
        'planned_by': 'some-story'}
    assert coverage_problems(metadata, planned, module_exists) == []


def test_metadata_has_no_addresses(metadata):
    """The saved metadata holds no cluster addresses.

    The _source note is documentation (it cites OneFS version numbers) and
    is not part of the API response, so it is not scanned.
    """
    data = dict((k, v) for k, v in metadata.items() if k != '_source')
    assert not IPV4.search(json.dumps(data))


def test_address_check_detects_an_address(metadata):
    """The address check is not vacuous."""
    assert IPV4.search(json.dumps({'host': '192.0.2.10'}))
