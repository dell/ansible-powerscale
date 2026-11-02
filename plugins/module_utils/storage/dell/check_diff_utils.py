# -*- coding: utf-8 -*-

# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Shared check/diff utility for the dellemc.powerscale collection.

Provides ``compute_diff()`` for building an Ansible-standard
``result['diff']`` (``before``/``after`` dicts containing only the keys
whose values differ) and ``no_log_keys()`` for deriving the baseline
secret-exclusion list from a module's ``argument_spec``.

Design follows the reference pattern already used in ``ldap.py``
(``plugins/modules/ldap.py``), generalized into a shared utility so every
module computes diffs the same way.
"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type


def compute_diff(before, after, exclude_keys=None):
    """Compute an Ansible-standard diff between two state dicts.

    :param before: dict (or None) representing the current state.
    :param after: dict (or None) representing the desired state.
    :param exclude_keys: optional iterable of keys to omit from the diff
     entirely (e.g. secrets). Neither side will contain these keys.
    :return: dict with ``before``/``after`` keys, each containing only the
     keys whose values differ between the two inputs. Keys present in only
     one side (create/delete shapes) are included on the side where they
     are present.
    """
    before = before or {}
    after = after or {}
    exclude = set(exclude_keys or [])

    diff_before = {}
    diff_after = {}

    for key in before:
        if key in exclude:
            continue
        if key not in after or after[key] != before[key]:
            diff_before[key] = before[key]

    for key in after:
        if key in exclude:
            continue
        if key not in before or before[key] != after[key]:
            diff_after[key] = after[key]

    return {'before': diff_before, 'after': diff_after}


def no_log_keys(argument_spec):
    """Return the top-level parameter names flagged ``no_log=True``.

    This is the baseline secret-exclusion guardrail (ER NFR-4): every
    ``compute_diff()`` call SHALL pass these as ``exclude_keys`` so no
    ``no_log`` value can appear in a diff. Only top-level keys are
    inspected; nested ``options`` (suboptions) are not recursed into.

    :param argument_spec: a module's ``argument_spec`` dict.
    :return: list of parameter names with ``no_log: True``.
    """
    if not argument_spec:
        return []

    return [
        name for name, spec in argument_spec.items()
        if isinstance(spec, dict) and spec.get('no_log') is True
    ]
