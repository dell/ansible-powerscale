#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing hardening profiles on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: hardening

version_added: '3.12.0'

short_description: Manage security hardening profiles on PowerScale
description:
- Apply and remove security hardening profiles, such as C(root-lockdown)
  and C(STIG), on a PowerScale cluster.
- The profile name is validated against the profiles on the cluster.
- Optionally validates the Root Lockdown Mode prerequisites before applying.
- Supports Multi-Party Authorization (MPA). When approval is required, the
  module fails with the MPA request ID, or waits for approval and retries
  once.
- This module requires OneFS 9.14 or later.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Sankaranarayanan RM (@sankaranarayanan-rm)

options:
  profile:
    description:
    - The hardening profile name, for example C(root-lockdown) or C(STIG).
    - Must be one of the profiles returned by the cluster.
    type: str
    required: true
  action:
    description:
    - C(apply) applies the profile.
    - C(remove) disables the profile and restores the default settings.
    type: str
    required: true
    choices: ['apply', 'remove']
  check_prerequisites:
    description:
    - Before applying, verify the Root Lockdown Mode prerequisites, an
      active Hardening license, an active SmartLock license, an enabled
      C(compadmin) user with the shell C(/bin/zsh) or C(/usr/local/bin/zsh),
      and a user with both the SystemAdmin and SecurityAdmin roles.
    - The module fails, naming every missing prerequisite, and makes no
      change when any is missing.
    - Ignored when I(action) is C(remove).
    type: bool
    default: false
  force:
    description:
    - Send the remove request even when the cluster already shows the profile
      as not applied, so the module always reports C(changed=true).
    - Needed for the second disable of C(root-lockdown). After the first
      disable and a full cluster reboot, OneFS shows the profile as not
      applied but the root account stays disabled until the disable is run
      again.
    - Ignored when I(action) is C(apply).
    type: bool
    default: false
  mpa_wait_for_approval:
    description:
    - When MPA approval is required, wait until the MPA request is approved
      and then retry the operation once.
    - When C(false), the module fails with the MPA request ID.
    type: bool
    default: false
  mpa_wait_timeout:
    description:
    - Seconds to wait for MPA approval.
    type: int
    default: 600

notes:
- The I(check_mode) is supported. Check mode makes no change, but still
  validates the profile, the exclusivity rule and the prerequisites.
- The C(root-lockdown) and C(STIG) profiles cannot both be applied.
- Applying or removing C(root-lockdown) needs a cluster reboot to take full
  effect. Use M(dellemc.powerscale.hardening_info) to list the nodes that
  still need a reboot.
- Removing C(root-lockdown) takes two disables with a full cluster reboot
  between them. The first disable starts the removal, and after the reboot a
  second disable, with I(force=true), re-enables the root account. Each
  disable needs its own MPA approval. See the Root Lockdown removal sample
  playbook.
- Approving MPA requests is not supported by this module.
- For the role prerequisite, users who are direct members of the roles and
  users who are members of a group that holds the role are counted.
  Groups nested inside a group are not expanded.
'''

EXAMPLES = r'''
- name: Apply root lockdown after checking the prerequisites
  dellemc.powerscale.hardening:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    profile: "root-lockdown"
    action: "apply"
    check_prerequisites: true

- name: Apply root lockdown and wait for MPA approval
  dellemc.powerscale.hardening:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    profile: "root-lockdown"
    action: "apply"
    mpa_wait_for_approval: true
    mpa_wait_timeout: 1800

- name: Remove root lockdown (first disable)
  dellemc.powerscale.hardening:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    profile: "root-lockdown"
    action: "remove"

- name: Remove root lockdown (second disable, after the cluster reboot)
  dellemc.powerscale.hardening:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    profile: "root-lockdown"
    action: "remove"
    force: true

- name: Remove the STIG profile
  dellemc.powerscale.hardening:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    profile: "STIG"
    action: "remove"
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool

profile:
    description: The profile as read before any change.
    returned: always
    type: dict
    contains:
        name:
            description: The profile name.
            type: str
        description:
            description: The profile description.
            type: str
        applied:
            description: Whether the profile was applied.
            type: bool
    sample: {"name": "root-lockdown", "applied": false,
             "description": "Enable security settings that disable the root account."}

message:
    description: The cluster message for the apply or remove operation.
    returned: when the profile was applied or removed
    type: str
    sample: "Hardening profile applied"

report:
    description: The rule results returned by the apply operation.
    returned: when the profile was applied
    type: list

prerequisites:
    description: The result of the prerequisite check.
    returned: when I(check_prerequisites) is C(true) and I(action) is
      C(apply)
    type: dict
    contains:
        met:
            description: Whether every prerequisite is met.
            type: bool
        missing:
            description: The missing prerequisites.
            type: list
    sample: {"met": true, "missing": []}
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils, mpa_utils, mpa_handler
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    .hardening_utils import get_profiles, validate_profile

LOG = utils.get_logger('hardening')

APPLY_PATH = '/platform/23/hardening/apply'
DISABLE_PATH = '/platform/16/hardening/disable'
LICENSE_PATH = '/platform/5/license/licenses/%s'
COMPADMIN_PATH = '/platform/1/auth/users/compadmin'
ROLE_MEMBERS_PATH = '/platform/1/auth/roles/%s/members'
GROUP_MEMBERS_PATH = '/platform/1/auth/groups/%s/members'
EXCLUSIVE = ('root-lockdown', 'STIG')
EXCLUSIVE_ERROR = 'STIG and root-lockdown cannot both be applied ' \
                  'simultaneously'
ACTIVE_LICENSE = ('Licensed', 'Evaluation')
COMPADMIN_SHELLS = ('/bin/zsh', '/usr/local/bin/zsh')


class Hardening(object):
    """Class with hardening profile operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_hardening_parameters())

        self.module = AnsibleModule(
            argument_spec=self.module_params,
            supports_check_mode=True
        )

        PREREQS_VALIDATE = utils.validate_module_pre_reqs(self.module.params)
        if PREREQS_VALIDATE \
                and not PREREQS_VALIDATE["all_packages_found"]:
            self.module.fail_json(
                msg=PREREQS_VALIDATE["error_message"])

        self.api_client = utils.get_powerscale_connection(self.module.params)
        self.isi_sdk = utils.get_powerscale_sdk()
        LOG.info('Got the isi_sdk instance for authorization on to PowerScale')

    def get_optional(self, path):
        """GET a resource, returning None when it does not exist."""
        try:
            return mpa_utils.mpa_call(self.api_client, 'GET', path) or {}
        except Exception as e:
            if getattr(e, 'status', None) == 404:
                return None
            self.module.fail_json(msg='GET %s failed with error: %s'
                                  % (path, utils.determine_error(e)))

    def license_active(self, name):
        licenses = (self.get_optional(LICENSE_PATH % name) or {}) \
            .get('licenses') or [{}]
        return licenses[0].get('status') in ACTIVE_LICENSE

    def role_users(self, role):
        members = (self.get_optional(ROLE_MEMBERS_PATH % role) or {}) \
            .get('members') or []
        users = {m.get('name') for m in members
                 if m.get('type') == 'user'}
        for group in (m for m in members if m.get('type') == 'group'):
            group_members = (self.get_optional(
                GROUP_MEMBERS_PATH % (group.get('id') or group.get('name')))
                or {}).get('members') or []
            users.update(m.get('name') for m in group_members
                         if m.get('type') == 'user')
        return users

    def check_prerequisites(self):
        """Fail naming every missing Root Lockdown prerequisite."""
        missing = []
        if not self.license_active('HARDENING'):
            missing.append('Hardening license is not active')
        if not self.license_active('SMARTLOCK'):
            missing.append('SmartLock license is not active')
        users = (self.get_optional(COMPADMIN_PATH) or {}).get('users') or [{}]
        if not users[0].get('enabled'):
            missing.append('compadmin user is not enabled')
        shell = users[0].get('shell')
        if shell and shell not in COMPADMIN_SHELLS:
            missing.append("compadmin shell is '%s', expected one of %s; "
                           "run: isi auth users modify compadmin --shell %s"
                           % (shell, ', '.join(COMPADMIN_SHELLS),
                              COMPADMIN_SHELLS[-1]))
        if not self.role_users('SystemAdmin') & \
                self.role_users('SecurityAdmin'):
            missing.append('No user has both the SystemAdmin and '
                           'SecurityAdmin roles')
        if missing:
            msg = 'Root Lockdown prerequisites not met: %s' \
                  % '; '.join(missing)
            LOG.error(msg)
            self.module.fail_json(msg=msg, missing_prerequisites=missing)
        return {'met': True, 'missing': []}

    def run_gated(self, path, profile, verb):
        """POST a hardening action through the shared MPA handler."""
        params = self.module.params
        try:
            return mpa_handler.execute_with_mpa(
                self.module, self.api_client,
                lambda: mpa_utils.mpa_call(self.api_client, 'POST', path,
                                           body={'profile': profile}),
                wait=params['mpa_wait_for_approval'],
                timeout=params['mpa_wait_timeout']) or {}
        except Exception as e:
            msg = "Failed to %s hardening profile '%s': %s" \
                  % (verb, profile, utils.determine_error(e))
            LOG.error(msg)
            self.module.fail_json(msg=msg)

    def validate_apply(self, profiles, name, result):
        """Enforce profile exclusivity and run the optional prerequisite
        check before an apply."""
        if name in EXCLUSIVE and any(
                p.get('applied') for p in profiles
                if p.get('name') in EXCLUSIVE and p.get('name') != name):
            self.module.fail_json(msg=EXCLUSIVE_ERROR)
        if self.module.params['check_prerequisites']:
            result['prerequisites'] = self.check_prerequisites()

    def apply_profile(self, name, result):
        """Apply the profile and fail when OneFS reports failed rules."""
        response = self.run_gated(APPLY_PATH, name, 'apply')
        result['report'] = response.get('report')
        if (response.get('message') or '').startswith(
                'Required rules failed'):
            msg = "Hardening profile '%s' was not applied: %s %s" \
                  % (name, response['message'], '; '.join(
                      r.get('error_message') or r.get('name', '')
                      for r in result['report'] or []))
            LOG.error(msg)
            self.module.fail_json(msg=msg, report=result['report'])
        return response

    def perform_module_operation(self):
        """Perform the hardening operation"""
        mpa_utils.check_onefs_version(self.module, self.api_client,
                                      self.isi_sdk)
        params = self.module.params
        name, action = params['profile'], params['action']
        profiles = get_profiles(self.module, self.api_client)
        validate_profile(self.module, profiles, name)
        current = [p for p in profiles if p.get('name') == name][0]
        result = {'changed': False, 'profile': current}

        if action == 'apply':
            self.validate_apply(profiles, name, result)

        needed = bool(current.get('applied')) != (action == 'apply') \
            or (action == 'remove' and params['force'])
        if needed and not self.module.check_mode:
            if action == 'apply':
                response = self.apply_profile(name, result)
            else:
                response = self.run_gated(DISABLE_PATH, name, 'remove')
            result['message'] = response.get('message')
            LOG.info('Hardening profile %s: %s', name, result['message'])
        result['changed'] = needed
        self.module.exit_json(**result)


def get_hardening_parameters():
    """Provide parameters required for the hardening module"""
    return {
        'profile': {'type': 'str', 'required': True},
        'action': {'type': 'str', 'required': True, 'choices': ['apply', 'remove']},
        'check_prerequisites': {'type': 'bool', 'default': False},
        'force': {'type': 'bool', 'default': False},
        'mpa_wait_for_approval': {'type': 'bool', 'default': False},
        'mpa_wait_timeout': {'type': 'int', 'default': 600}
    }


def main():
    """Create the module object and perform the action"""
    obj = Hardening()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
