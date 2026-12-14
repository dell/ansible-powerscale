# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# -*- coding: utf-8 -*-

# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Shared check/diff utility for the dellemc.powerscale collection.

Provides ``compute_diff()`` for building an Ansible-standard
``result['diff']`` (``before``/``after`` dicts containing only the keys
whose values differ), ``normalize_state()`` for order/type-insensitive
comparison, ``no_log_keys()`` for deriving the baseline secret-exclusion
list from a module's ``argument_spec``, and ``filter_secrets()`` for
redacting secrets from any dict before it is logged or embedded in an
error message.

Design follows the reference pattern already used in ``ldap.py``
(``plugins/modules/ldap.py``), generalized into a shared utility so every
module computes diffs the same way.
"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type


def normalize_state(value):
    """Normalize a value for order/type-insensitive comparison.

    Story-74631-part2 (ER FR-1.2): prevents false-positive change
    detection from list ordering, scalar type coercion (``"8080"`` vs
    ``8080``, ``"true"`` vs ``True``), and recurses into nested
    dicts/lists so the same normalization applies at any depth. ``None``
    and missing values both normalize to ``None`` (``compute_diff()``
    relies on this via ``dict.get()`` returning ``None`` for a missing
    key), giving None-vs-missing equivalence for free.

    :param value: any value from a before/after state dict.
    :return: a normalized value suitable for ``==`` comparison. The
     original value (or its structure) is never mutated.
    """
    if isinstance(value, dict):
        return {key: normalize_state(item) for key, item in value.items()}

    if isinstance(value, list):
        normalized_items = [normalize_state(item) for item in value]
        try:
            return sorted(normalized_items, key=lambda item: (type(item).__name__, str(item)))
        except TypeError:
            # Elements that still can't be ordered (e.g. mixed types whose
            # str() values collide in an unorderable way) are compared
            # as-is; order-sensitivity for such values is an acceptable
            # fallback rather than raising out of a diff computation.
            return normalized_items

    # bool is a subclass of int in Python, so this check must come before
    # any numeric handling to avoid treating True/False as 1/0.
    if isinstance(value, bool):
        return value

    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in ('true', 'false'):
            return lowered == 'true'
        try:
            return int(value)
        except ValueError:
            return value

    return value


def compute_diff(before, after, exclude_keys=None):
    """Compute an Ansible-standard diff between two state dicts.

    :param before: dict (or None) representing the current state.
    :param after: dict (or None) representing the desired state.
    :param exclude_keys: optional iterable of keys to omit from the diff
     entirely (e.g. secrets). Neither side will contain these keys.
    :return: dict with ``before``/``after`` keys, each containing only the
     keys whose values differ between the two inputs (compared via
     ``normalize_state()``, so order/type-only differences and
     None-vs-missing are not reported). Keys present in only one side
     (create/delete shapes) are included on the side where they are
     present, with their original (non-normalized) value.
    """
    before = before or {}
    after = after or {}
    exclude = set(exclude_keys or [])

    diff_before = {}
    diff_after = {}

    for key in set(before) | set(after):
        if key in exclude:
            continue
        if normalize_state(before.get(key)) == normalize_state(after.get(key)):
            continue
        if key in before:
            diff_before[key] = before[key]
        if key in after:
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


def filter_secrets(params, no_log_keys):
    """Return a copy of ``params`` with ``no_log_keys`` removed, recursively.

    Story-74631-part2 (ER FR-1.1 S3, NFR-3): used to redact secrets from
    any dict before it is emitted in a DEBUG state-comparison log or
    embedded in an error/exception message -- independent of
    ``compute_diff()``'s own ``exclude_keys`` mechanism, which only
    applies to diff output. Recurses into nested dicts and lists of
    dicts so a secret nested under a suboption (e.g. an SDC entry) is
    also removed.

    :param params: dict (or None) to filter. Not mutated.
    :param no_log_keys: iterable (or None) of key names to remove at any
     depth.
    :return: a new, filtered dict. ``{}`` if ``params`` is falsy.
    """
    if not params:
        return {}

    exclude = set(no_log_keys or [])
    filtered = {}
    for key, value in params.items():
        if key in exclude:
            continue
        if isinstance(value, dict):
            filtered[key] = filter_secrets(value, no_log_keys)
        elif isinstance(value, list):
            filtered[key] = [
                filter_secrets(item, no_log_keys) if isinstance(item, dict) else item
                for item in value
            ]
        else:
            filtered[key] = value
    return filtered
