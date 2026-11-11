#!/usr/bin/python
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2024-2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

""" Ansible module for managing Users on PowerScale"""
from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

DOCUMENTATION = r'''
---
module: user
short_description: Manage users on the PowerScale Storage System
description:
- Managing Users on the PowerScale Storage System includes create user,
  delete user, update user, get user, add role and remove role.
version_added: "1.2.0"
extends_documentation_fragment:
  - dellemc.powerscale.powerscale
author:
- P Srinivas Rao (@srinivas-rao5) <ansible.team@dell.com>
- Trisha Datta (@trisha-dell) <ansible.team@dell.com>
options:
  user_name:
    description:
    - The name of the user account.
    type: str
  user_id:
    description:
    - The I(user_id) is auto generated or can be assigned at the time of creation.
    - For all other operations either I(user_name) or I(user_id) is needed.
    type: int
  password:
    description:
    - The password for the user account.
    - Required only in the creation of a user account.
    - If given in other operations then the password will be ignored.
    type: str
  access_zone:
    description:
    - This option mentions the zone in which a user is created.
    - For creation, I(access_zone) acts as an attribute for the user.
    - For all other operations I(access_zone) acts as a filter.
    type: str
    default: 'system'
  provider_type:
    description:
    - This option defines the type which will be used to
      authenticate the user.
    - Creation, Modification and Deletion is allowed for local users.
    - Adding and removing roles is allowed for all users of the
      system access zone.
    - Getting user details is allowed for all users.
    - If the I(provider_type) is 'ads' then domain name of the Active
      Directory Server has to be mentioned in the I(user_name).
      The format for the I(user_name) should be 'DOMAIN_NAME\user_name'
      or "DOMAIN_NAME\\user_name".
    - This option acts as a filter for all operations except creation.
    type: str
    default: 'local'
    choices: [ 'local', 'file', 'ldap', 'ads', 'nis']
  enabled:
    description:
    - Enabled is a bool variable which is used to enable or disable
      the user account.
    type: bool
  primary_group:
    description:
    - A user can be member of multiple groups of which one group has
      to be assigned as primary group.
    - This group will be used for access checks and
      can also be used when creating files.
    - A user can be added to the group using Group Name.
    type: str
  home_directory:
    description:
    - The path specified in this option acts as a home directory
      for the user.
    - The directory which is given should not be already in use.
    - For a user in a system access zone, the absolute path has to be given.
    - For users in a non-system access zone, the path relative to
      the non-system Access Zone's base directory has to be given.
    type: str
  shell:
    description:
    - This option is for choosing the type of shell for the user account.
    type: str
  full_name:
    description:
    - The additional information about the user can be provided using
      full_name option.
    type: str
  email:
    description:
    - The email id of the user can be added using email option.
    - The email id can be set at the time of creation and modified later.
    type: str
  state:
    description:
    - The state option is used to mention the existence of
      the user account.
    type: str
    required: true
    choices: [ 'absent', 'present' ]
  role_name:
    description:
    - The name of the role which a user will be assigned.
    - User can be added to multiple roles.
    type: str
  role_state:
    description:
    - The I(role_state) option is used to mention the existence of the role
      for a particular user.
    - It is required when a role is added or removed from user.
    type: str
    choices: ['present-for-user', 'absent-for-user']
  password_expires:
    description:
    - Whether the user's password is subject to the password expiration
      policy defined on the PowerScale cluster.
    - When C(true), the cluster's password-age policy applies and the
      user must change their password before it reaches the configured
      I(max_password_age).
    - When C(false), the password never expires regardless of
      cluster-level policy.
    - Only supported for local users (I(provider_type)=C(local)).
      The module will fail with a parameter-specific error if used
      with a non-local provider.
    - Omitting this parameter on update leaves the current setting
      unchanged (idempotent).
    type: bool
  expiry:
    description:
    - Unix epoch timestamp (integer) at which the user account expires.
    - After this timestamp the account is disabled and the user can no
      longer authenticate.
    - Set to C(0) to clear a previously configured account expiry,
      making the account permanent.
    - Only supported for local users (I(provider_type)=C(local)).
      The module will fail with a parameter-specific error if used
      with a non-local provider.
    - The valid range is C(0) to C(4294967295) (inclusive). Boolean
      values are rejected even though Python treats C(bool) as a
      subclass of C(int).
    - Omitting this parameter on update leaves the current expiry
      unchanged (idempotent).
    - "B(Epoch conversion tip:) Use C(date -d '2025-06-30T23:59:59Z'
      +%s) on Linux or C(Get-Date '2025-06-30T23:59:59Z' -UFormat %s)
      in PowerShell to obtain the epoch value. All timestamps are
      in UTC."
    type: int
  update_password:
    description:
    - This parameter controls the way the I(password) is updated during
      the creation and modification of a user.
    - C(always) will update password for each execution.
    - C(on_create) will only set while creating a user.
    - For modifying I(password), set the I(update_password) to
      C(always).
    choices: ['always', 'on_create']
    default: always
    type: str
attributes:
  check_mode:
    description: Runs task to validate without performing action on the target machine.
    support: full
  diff_mode:
    description: Runs the task to report the changes made or to be made.
    support: full
'''

EXAMPLES = r'''
- name: Get User Details using user name
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    port_no: "{{port_no}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    access_zone: "{{access_zone}}"
    provider_type: "{{provider_type}}"
    user_name: "{{account_name}}"
    state: "present"

- name: Create User
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    port_no: "{{port_no}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    access_zone: "{{access_zone}}"
    provider_type: "{{provider_type}}"
    user_name: "{{account_name}}"
    password: "{{account_password}}"
    primary_group: "{{primary_group}}"
    enabled: "{{enabled}}"
    email: "{{email}}"
    full_name: "{{full_name}}"
    home_directory: "{{home_directory}}"
    shell: "{{shell}}"
    role_name: "{{role_name}}"
    role_state: "present-for-user"
    state: "present"

- name: Create User with user id
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    port_no: "{{port_no}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    access_zone: "{{access_zone}}"
    provider_type: "{{provider_type}}"
    user_name: "Test_User"
    user_id: 7000
    password: "{{account_password}}"
    primary_group: "{{primary_group}}"
    enabled: "{{enabled}}"
    email: "{{email}}"
    full_name: "{{full_name}}"
    home_directory: "{{home_directory}}"
    shell: "{{shell}}"
    role_name: "{{role_name}}"
    role_state: "present-for-user"
    state: "present"

- name: Update User's Full Name and email using user name
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    port_no: "{{port_no}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    access_zone: "{{access_zone}}"
    provider_type: "{{provider_type}}"
    user_name: "{{account_name}}"
    email: "{{new_email}}"
    full_name: "{{full_name}}"
    state: "present"

- name: Disable User Account using User Id
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    port_no: "{{port_no}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    access_zone: "{{access_zone}}"
    provider_type: "{{provider_type}}"
    user_id: "{{id}}"
    enabled: false
    state: "present"

- name: Add user to a role using Username
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    port_no: "{{port_no}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    user_name: "{{account_name}}"
    provider_type: "{{provider_type}}"
    role_name: "{{role_name}}"
    role_state: "present-for-user"
    state: "present"

- name: Remove user from a role using User id
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    port_no: "{{port_no}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    user_id: "{{id}}"
    role_name: "{{role_name}}"
    role_state: "absent-for-user"
    state: "present"

- name: Delete User using user name
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    port_no: "{{port_no}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    access_zone: "{{access_zone}}"
    provider_type: "{{provider_type}}"
    user_name: "{{account_name}}"
    state: "absent"

- name: Modify password in non-system access zone update_password as "always"
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    port_no: "{{port_no}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    access_zone: "{{access_zone}}"
    provider_type: "{{provider_type}}"
    user_name: "{{account_name}}"
    password: "new_password"
    update_password: "always"
    state: "present"

- name: Create security user with password expiration enabled
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    provider_type: "local"
    user_name: "security_user"
    password: "S3cur3P@ss!"
    password_expires: true
    state: "present"

- name: Create service account with password expiration disabled
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    provider_type: "local"
    user_name: "svc_backup"
    password: "Svc@P@ss!"
    password_expires: false
    state: "present"

- name: Create contractor account with account expiry
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    provider_type: "local"
    user_name: "contractor_jones"
    password: "Tmp@P@ss!"
    expiry: 1751328000
    password_expires: true
    state: "present"

- name: Preview password_expires change using check mode and diff
  dellemc.powerscale.user:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    provider_type: "local"
    user_name: "security_user"
    password_expires: false
    state: "present"
  check_mode: true
  diff: true
  register: preview
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool
user_details:
    description: Details of the user.
    returned: When user exists
    type: complex
    contains:
        email:
            description: The email of the user.
            type: str
        enabled:
            description: Enabled is a bool variable which is used to enable or
                         disable the user account.
            type: bool
        gecos:
            description: The full description of the user.
            type: str
        gid:
            description: The details of the primary group for the user.
            type: complex
            contains:
                id:
                    description: The id of the primary group.
                    type: str
                name:
                    description: The name of the primary group.
                    type: str
                type:
                    description: The resource's type is mentioned.
                    type: str
        home_directory:
            description: The directory path acts as the home directory
                         for the user's account.
            type: str
        name:
            description: The name of the user.
            type: str
        provider:
            description: The provider contains the provider type and access zone.
            type: str
        roles:
            description: The list of all the roles of which user is a member.
            returned: For all users in system access zone.
            type: list
        shell:
            description: The type of shell for the user account.
            type: str
        uid:
            description: Details about the id and name of the user.
            type: complex
            contains:
                id:
                    description: The id of the user.
                    type: str
                name:
                    description: The name of the user.
                    type: str
                type:
                    description: The resource's type is mentioned.
                    type: str
        expired:
            description: Whether the user account has expired based on the
                         configured I(expiry) timestamp. C(true) means the
                         account is disabled and the user cannot authenticate.
            type: bool
        password_expired:
            description: Whether the user's password has exceeded the cluster's
                         maximum password age. C(true) means the user must
                         change their password at next login.
            type: bool
        password_expiry:
            description: Unix epoch timestamp (seconds since 1970-01-01 UTC)
                         at which the user's password will expire. Only
                         meaningful when I(password_expires) is C(true).
            type: int
        max_password_age:
            description: Maximum password age in seconds before the password
                         must be changed. This value comes from the cluster's
                         password policy and is read-only.
            type: int
diff:
    description: The before/after state of the parameters that changed,
        returned when diff mode is enabled (C(--diff)). Secret (C(no_log))
        parameters, and any other sensitive values documented as excluded
        for this module, are never included.
    returned: When diff mode is active and a change is detected.
    type: dict
    contains:
        before:
            description: The state of the changed parameters before the
                operation (empty for a create).
            type: dict
        after:
            description: The state of the changed parameters after the
                operation, or the desired values under check mode (empty
                for a delete).
            type: dict
    sample: {
        "before": {},
        "after": {}
    }
'''

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils
# Story-74631-part1 Phase 5: shared diff utility for complete diff coverage.
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import check_diff_utils
import re

LOG = utils.get_logger('user')

LOCAL_PROVIDER = 'local'
MIN_EXPIRY_EPOCH = 0
MAX_EXPIRY_EPOCH = 4294967295
LOCAL_ONLY_PARAMS = ('password_expires', 'expiry')
# Story-74631-part1 Phase 5 (ER FR-3.1): all mutable update fields covered
# by the diff, keyed the same way as get_user_params_from_details() so the
# "current" and "desired" sides line up directly.
UPDATE_DIFF_FIELDS = (
    'full_name', 'email', 'shell', 'home_directory',
    'primary_group', 'enabled', 'password_expires', 'expiry',
)


class User(object):
    """Class with user operations"""

    def __init__(self):
        """ Define all parameters required by this module"""

        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_user_parameters())

        required_one_of = [
            ['user_name', 'user_id']
        ]

        # initialize the ansible module
        self.module = AnsibleModule(argument_spec=self.module_params,
                                    supports_check_mode=True,
                                    required_one_of=required_one_of)

        # result is a dictionary that contains changed status and
        # user details
        self.result = {"changed": False}
        PREREQS_VALIDATE = utils.validate_module_pre_reqs(self.module.params)
        if PREREQS_VALIDATE \
                and not PREREQS_VALIDATE["all_packages_found"]:
            self.module.fail_json(
                msg=PREREQS_VALIDATE["error_message"])

        self.api_client = utils.get_powerscale_connection(self.module.params)
        self.api_instance = utils.isi_sdk.AuthApi(self.api_client)
        cluster_api = utils.isi_sdk.ClusterApi(self.api_client)
        major = str(cluster_api.get_cluster_config().to_dict()['onefs_version']['release'].split('.')[0])
        minor = str(cluster_api.get_cluster_config().to_dict()['onefs_version']['release'].split('.')[1])
        self.array_version = major + "." + minor
        self.role_api_instance = utils.isi_sdk.AuthRolesApi(
            self.api_client)
        self.zone_summary_api = utils.isi_sdk.ZonesSummaryApi(self.api_client)

        LOG.info('Got the isi_sdk instance for authorization on to PowerScale')
        check_mode_msg = f'Check mode flag is {self.module.check_mode}'
        LOG.info(check_mode_msg)

    def get_zone_base_path(self, access_zone):
        """Returns the base path of the Access Zone."""
        try:
            zone_path = (self.zone_summary_api.
                         get_zones_summary_zone(access_zone)).to_dict()
            zone_base_path = zone_path['summary']['path']
            LOG.info("Successfully got zone_base_path for %s is %s",
                     access_zone, zone_base_path)
            return zone_base_path
        except Exception:
            error_message = 'Unable to fetch base path of Access Zone %s' % access_zone
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def validate_local_only_params(self, provider):
        """Validate that password_expires and expiry are only used with local
        users. Fails with a parameter-specific message so the user is told
        which parameter is unsupported, rather than the generic
        create/update/delete provider error.
        """
        for param in LOCAL_ONLY_PARAMS:
            if self.module.params.get(param) is None:
                continue
            if provider is None or provider.lower() != LOCAL_PROVIDER:
                error_message = \
                    "%s is only supported for local users," \
                    " got '%s' provider" % (param, provider)
                LOG.error(error_message)
                self.module.fail_json(msg=error_message)

    def validate_expiry(self):
        """Validate that expiry is a Unix epoch timestamp within the range
        accepted by the PowerScale PAPI schema. Timestamps that are already
        in the past are valid input here - the API enforces that policy and
        its error is surfaced to the user.
        """
        expiry = self.module.params.get('expiry')
        if expiry is None:
            return
        # bool is a subclass of int in Python, so True would otherwise be
        # silently accepted as epoch 1.
        if isinstance(expiry, bool) or not isinstance(expiry, int):
            error_message = \
                "expiry must be a Unix epoch timestamp (integer)," \
                " got '%s'" % expiry
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)
        if expiry < MIN_EXPIRY_EPOCH or expiry > MAX_EXPIRY_EPOCH:
            error_message = \
                "expiry must be between %s and %s, got '%s'" \
                % (MIN_EXPIRY_EPOCH, MAX_EXPIRY_EPOCH, expiry)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def _validate_isi_sdk_compatibility(self):
        """Verify the installed isi_sdk exposes password_expires and expiry
        on the AuthUser model.  Only called when the playbook actually sets
        one of these parameters (lazy check per FR-3 / NFR-1).

        Fails with a clear unsupported-version message before any
        create/update API call (FR-2).
        """
        needs_check = (
            self.module.params.get('password_expires') is not None
            or self.module.params.get('expiry') is not None
        )
        if not needs_check:
            return

        sdk_model = getattr(utils.isi_sdk, 'AuthUser', None)
        missing = []
        for attr in ('password_expires', 'expiry'):
            if sdk_model is None or not hasattr(sdk_model, attr):
                missing.append(attr)
        if missing:
            error_message = (
                "The installed isi_sdk does not support the following "
                "attributes on AuthUser: %s.  Upgrade to a OneFS SDK "
                "version that supports password expiration and account "
                "expiry (9.13.x or later)." % ', '.join(missing)
            )
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def check_provider_type(self, provider, message):
        """ Check the provider and return the updated provider"""
        if provider.lower() != "local":
            error_message = \
                "%s user is allowed only" \
                " if provider_type is local, got '%s' provider" \
                % (message, provider)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)
        return provider

    def determine_error(self, error_obj):
        """Determine the error message to return"""
        if isinstance(error_obj, utils.ApiException):
            error = re.sub("[\n \"]+", ' ', str(error_obj.body))
        else:
            error = str(error_obj)
        return error

    def create_user(self, user_name, user_id, password, zone, provider,
                    enabled, primary_group, home_directory, shell,
                    full_name, email):
        """Create User in PowerScale"""
        try:
            if primary_group:
                primary_group = utils.isi_sdk.AuthAccessAccessItemFileGroup(
                    "GROUP:" + primary_group)

            provider = self.check_provider_type(provider, 'Create')
            create_params = {
                'name': user_name, 'uid': user_id, 'password': password,
                'enabled': enabled, 'primary_group': primary_group,
                'home_directory': home_directory, 'shell': shell,
                'gecos': full_name, 'email': email}
            if self.module.params.get('password_expires') is not None:
                create_params['password_expires'] = self.module.params['password_expires']
            if self.module.params.get('expiry') is not None:
                create_params['expiry'] = self.module.params['expiry']
            auth_user = utils.isi_sdk.AuthUserCreateParams(**create_params)

            self.api_instance.create_auth_user(
                auth_user=auth_user,
                zone=zone, provider=provider)

            LOG.info('User %s created successfully', user_name)
        except Exception:
            error_message = "Create User '%s' failed" % user_name
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def delete_user(self, auth_user_id, zone, provider):
        """Delete User in PowerScale"""
        try:
            provider = self.check_provider_type(provider, 'Delete')
            self.api_instance.delete_auth_user(
                auth_user_id=auth_user_id, zone=zone, provider=provider)
            LOG.info("User %s is deleted", auth_user_id)
            return True
        except Exception:
            error_message = "Delete User '%s' failed" % auth_user_id
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def _is_param_changed(self, param, user_details, key=None):
        """Check if a single parameter differs from the current user state."""
        value = self.module.params[param]
        detail_key = key or param
        if value is None:
            return False
        return value != user_details.get(detail_key)

    def is_user_modified_sensitive(self, user_details):
        """ Determines whether the user details are to be modified or not."""
        if self._is_param_changed('enabled', user_details):
            return True
        if self._is_param_changed('password_expires', user_details):
            return True
        if self._is_param_changed('expiry', user_details):
            return True

        for parameter in ('full_name', 'home_directory'):
            if self.module.params[parameter]:
                if not user_details[parameter] or \
                        self.module.params[parameter] != user_details[parameter]:
                    return True
        return False

    def is_user_modified_insensitive(self, user_details):
        """ Determines whether the user details are to be modified or not."""

        parameter_list = ['primary_group', 'shell', 'email']
        for parameter in parameter_list:
            if self.module.params[parameter]:
                if user_details[parameter]:
                    if self.module.params[parameter].lower() != \
                            user_details[parameter].lower():
                        return True
                else:
                    return True
        return False

    def modify_password(self, auth_user_id, zone):
        """Modifying user password if needed"""
        try:
            if self.module.params['update_password'] == "always" and \
                    self.module.params['password'] is not None:
                auth_user = utils.isi_sdk.AuthUser(password=self.module.params['password'])

                self.api_instance.update_auth_user(
                    auth_user=auth_user, auth_user_id=auth_user_id,
                    zone=zone)
                LOG.info("User %s password is updated", auth_user_id)
                return True
            return False
        except Exception:
            error_message = "Update password for User '%s' failed" % auth_user_id
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def update_user(self, auth_user_id, zone, provider, enabled,
                    primary_group, home_directory, shell,
                    full_name, email):
        """Update the User Account details in PowerScale"""
        try:
            if primary_group:
                primary_group = utils.isi_sdk.AuthAccessAccessItemFileGroup(
                    "GROUP:" + primary_group)
            update_params = {'primary_group': primary_group,
                             'home_directory': home_directory,
                             'shell': shell, 'gecos': full_name,
                             'email': email, 'enabled': enabled}
            if self.module.params.get('password_expires') is not None:
                update_params['password_expires'] = self.module.params['password_expires']
            if self.module.params.get('expiry') is not None:
                update_params['expiry'] = self.module.params['expiry']
            auth_user = utils.isi_sdk.AuthUser(**update_params)
            provider = self.check_provider_type(provider, 'Update')
            self.api_instance.update_auth_user(
                auth_user=auth_user, auth_user_id=auth_user_id,
                zone=zone, provider=provider)
            LOG.info("User %s is updated", auth_user_id)
            return True
        except Exception:
            error_message = "Update User '%s' failed" % auth_user_id
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_user_details(self, auth_user_id, zone, provider):
        """Get the User Account Details in PowerScale"""
        error_msg = "Get User Details %s failed"
        try:
            api_response = self.api_instance.get_auth_user(
                auth_user_id=auth_user_id,
                zone=zone, provider=provider)
            LOG.info('Successfully retrieved user details for user ID %s', auth_user_id)
            api_response_dict = api_response.users[0].to_dict()

            return api_response_dict

        except utils.ApiException as e:
            if str(e.status) == "404":
                LOG.info("User not found: %s", auth_user_id)
                return None
            else:
                error_message = error_msg % auth_user_id
                LOG.error(error_message)
                self.module.fail_json(msg=error_message)

        except Exception as e:
            error_message = error_msg % auth_user_id
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def add_role_to_user(self, auth_user_id, role_name):
        """Add a Role to a User in PowerScale"""
        try:
            role_member = utils.isi_sdk.AuthAccessAccessItemFileGroup(
                id=auth_user_id)
            self.role_api_instance.create_role_member(
                role_member, role=role_name)
            message = 'User %s added to role %s ' \
                      % (auth_user_id, role_name)
            LOG.info(message)
            return True
        except Exception:
            error_message = "Add user %s to role %s failed" % (auth_user_id, role_name)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def remove_role_from_user(self, role_member_id, role_name):
        """ Remove a Role from a User in PowerScale"""
        try:
            self.role_api_instance.delete_role_member(
                role_member_id, role=role_name)
            LOG.info('User successfully removed from role %s', role_name)
            return True
        except Exception:
            error_message = "Remove user %s from role %s failed" % (role_member_id, role_name)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def is_user_part_of_role(self, user_name, user_id, role_name):
        """ Determines if the user is part of a given role or not."""
        if role_name:
            roles_for_user = self.get_roles_for_user(user_name, user_id)
            debug_message = "roles for users %s" % roles_for_user
            LOG.debug(debug_message)
            if role_name.lower() in roles_for_user:
                return True
            else:
                return False
        else:
            return False

    def get_roles_for_user_by_name(self, user_name, api_response):
        """ Get the roles for the user by user_name  """
        roles_for_user = []
        for role_name in api_response.roles:
            if role_name.members:
                for member in role_name.members:
                    if member.name and (member.name.lower()
                                        == user_name.lower()):
                        roles_for_user.append(role_name.id.lower())
        return roles_for_user

    def get_roles_for_user_by_id(self, user_id, api_response):
        """ Get the roles for the user by user_id """
        roles_for_user = []
        user_id = "UID:" + str(user_id)
        for role_name in api_response.roles:
            if role_name.members:
                for member in role_name.members:
                    if member.id == user_id:
                        roles_for_user.append(role_name.id.lower())
        return roles_for_user

    def get_roles_for_user(self, user_name, user_id):
        """ Get the roles for the user  """
        try:
            api_response = self.api_instance.list_auth_roles()
            if user_name is not None:
                return self.get_roles_for_user_by_name(user_name, api_response)
            else:
                return self.get_roles_for_user_by_id(user_id, api_response)
        except utils.ApiException as e:
            error_message = "Exception when calling" \
                            " AuthApi->list_auth_roles: %s\n" % e
            LOG.error(error_message)

    def collect_user_details(self, auth_user_id, access_zone, provider_type,
                             role_name, role_state, user_name, user_id):
        """Get the details of the user"""
        user_details = self.get_user_details(
            auth_user_id, access_zone, provider_type)
        if user_details:
            # Error is none so user exists, hence getting the list
            # of roles for the user if the User is in System Access Zone
            get_roles_flag = True
            if (not role_name) and (role_state is None) and \
                    (access_zone.lower() != "system"):
                get_roles_flag = False
                user_details['roles'] = []
            if get_roles_flag:
                user_details['roles'] = self.get_roles_for_user(
                    user_name, user_id)
        return user_details

    def create_new_user(self, user_name, user_id, password, access_zone,
                        provider_type, enabled, primary_group,
                        home_directory, full_name, email,
                        role_state, role_name, auth_user_id):
        """Create a new user.

        Validates required parameters and creates the user. In check mode
        the actual creation is skipped. On validation failure the module
        exits via ``fail_json`` (never returns).
        """
        if not user_name:
            error_message = "Unable to create a user, 'user_name' is" \
                            " missing"
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)
            return False
        if not password:
            error_message = "Unable to create a user, 'password' is" \
                            " missing"
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)
            return False
        # Story-74631-part1 Phase 5 (ER FR-3.1): emit the create diff
        # (before={}, after={desired fields}, password excluded) before
        # the (possibly check-mode-skipped) create call.
        create_diff = self._build_create_diff(
            user_name, user_id, enabled, primary_group, home_directory,
            full_name, email, role_state, role_name)
        if create_diff is not None:
            self.result['diff'] = create_diff
        if self.module.check_mode:
            LOG.info("Check mode: skipping create_user for %s", user_name)
            return True
        shell = self.module.params['shell']
        self.create_user(user_name, user_id, password, access_zone,
                         provider_type, enabled, primary_group,
                         home_directory, shell, full_name, email)

        if role_state == "present-for-user":
            self.add_role_to_user(auth_user_id, role_name)

        return True

    def _handle_role_change(self, user_name, user_id, role_name,
                            role_state, auth_user_id):
        """Process role add/remove for a user. Returns True if changed."""
        role_flag = self.is_user_part_of_role(user_name, user_id, role_name)
        LOG.debug("role_flag %s", role_flag)

        if role_flag and role_state == "absent-for-user":
            if self.module.check_mode:
                return True
            return self.remove_role_from_user(auth_user_id, role_name)
        if not role_flag and role_state == "present-for-user":
            if self.module.check_mode:
                return True
            return self.add_role_to_user(auth_user_id, role_name)
        return False

    def _handle_user_details_update(self, auth_user_id, user_details,
                                    home_directory, access_zone,
                                    provider_type, enabled, primary_group,
                                    full_name, email):
        """Check and apply user detail modifications. Returns True if changed."""
        old_user_details = get_user_params_from_details(user_details)
        modified = (self.is_user_modified_sensitive(old_user_details) or
                    self.is_user_modified_insensitive(old_user_details))
        if not modified:
            return False
        if self.module.check_mode:
            return True
        if home_directory and user_details['home_directory'] == home_directory:
            home_directory = None
        shell = self.module.params['shell']
        return self.update_user(
            auth_user_id, access_zone, provider_type, enabled,
            primary_group, home_directory, shell, full_name, email)

    def modify_existing_user(self, user_name, user_id, role_name, role_state,
                             auth_user_id, user_details, home_directory,
                             access_zone, provider_type, enabled,
                             primary_group, full_name, email):
        """Modifying details of a user"""
        LOG.info("Modifying the user details.")
        # Story-74631-part1 Phase 5 (ER FR-3.1): replaces the
        # expiry-only diff with full field coverage, merged with the
        # role add/remove diff when a role change is requested.
        update_diff = self._build_update_diff(user_details)
        role_diff = self._build_role_diff(
            user_name, user_id, role_name, role_state)
        diff = self._merge_diffs(update_diff, role_diff)
        if diff is not None:
            self.result['diff'] = diff

        role_changed = self._handle_role_change(
            user_name, user_id, role_name, role_state, auth_user_id)
        user_details_changed = self._handle_user_details_update(
            auth_user_id, user_details, home_directory, access_zone,
            provider_type, enabled, primary_group, full_name, email)

        password_changed = False
        if utils.parse_version(self.array_version) < utils.parse_version("9.5") \
                and not self.module.check_mode:
            password_changed = self.modify_password(auth_user_id, access_zone)
        return user_details_changed or role_changed or password_changed

    def delete_existing_user(self, provider_type, auth_user_id, access_zone,
                             role_name, role_state, user_name, user_id):
        """Delete the user and related objects"""
        if provider_type.lower() != 'local':
            self.module.fail_json(
                msg="Cannot delete user from %s provider_type"
                    % provider_type)
        user_details = self.get_user_details(
            auth_user_id, access_zone, provider_type)
        if not user_details:
            return False
        # Story-74631-part1 Phase 5 (ER FR-3.1): emit the delete diff
        # (before={existing details}, after={}) before the (possibly
        # check-mode-skipped) delete call.
        delete_diff = self._build_delete_diff(user_details)
        if delete_diff is not None:
            self.result['diff'] = delete_diff
        if self.module.check_mode:
            return True
        need_roles = role_name or role_state is not None or \
            access_zone.lower() == "system"
        if need_roles:
            roles_for_user = self.get_roles_for_user(user_name, user_id)
            for role in roles_for_user:
                self.remove_role_from_user(auth_user_id, role)
        return self.delete_user(auth_user_id, access_zone, provider_type)

    def set_validate_params(self, access_zone, user_name, user_id,
                            email, role_name, role_state):
        """Set and validate the params"""

        if self.module.params['home_directory'] and \
                access_zone.lower() != 'system':
            self.module.params['home_directory'] = \
                self.get_zone_base_path(access_zone) + \
                self.module.params['home_directory']

        home_directory = self.module.params['home_directory']
        auth_user_id = None
        if user_name:
            auth_user_id = 'USER:' + user_name
        if user_id:
            auth_user_id = 'UID:' + str(user_id)
        if auth_user_id is None:
            self.module.fail_json(
                msg="Invalid user_name or user_id provided.")
        if email and re.search(
                r'^\w+([\.-]?\w+)*@\w+([\.-]?\w+)*(\.\w{2,3})+$',
                email) is None:
            self.module.fail_json(msg="Email is not in the correct format")
        if (role_name and role_state is None) or \
                (not role_name and role_state is not None):
            self.module.fail_json(
                msg="role_name and role_state both are required"
                    " to add or remove user from a role")

        if role_name and access_zone.lower() != 'system':
            self.module.fail_json(
                msg="roles can be assigned to users and groups of"
                    " System Access Zone, got %s" % access_zone)

        return home_directory, auth_user_id

    def _build_update_diff(self, user_details):
        """Build a before/after diff dict for all mutable user fields.

        Story-74631-part1 Phase 5 (ER FR-3.1): supersedes the previous
        expiry-only ``_build_expiry_diff()``; covers full_name, email,
        shell, home_directory, primary_group, enabled, password_expires,
        and expiry. Only differing keys are returned (via
        ``check_diff_utils.compute_diff()``), and ``password``/other
        ``no_log`` fields are excluded as a hard requirement.
        """
        if not getattr(self.module, '_diff', False):
            return None
        current = get_user_params_from_details(user_details)
        before = {}
        after = {}
        for field in UPDATE_DIFF_FIELDS:
            current_value = current.get(field)
            desired_value = self.module.params.get(field)
            if desired_value is None:
                desired_value = current_value
            before[field] = current_value
            after[field] = desired_value
        exclude = check_diff_utils.no_log_keys(get_user_parameters())
        return check_diff_utils.compute_diff(before, after, exclude_keys=exclude)

    def _build_role_diff(self, user_name, user_id, role_name, role_state):
        """Build a before/after diff dict for role add/remove.

        Story-74631-part1 Phase 5 (ER FR-3.1): surfaces the projected
        ``roles`` list change when ``role_name``/``role_state`` are set.
        Returns ``None`` when diff mode is inactive or no role change is
        requested.
        """
        if not getattr(self.module, '_diff', False) or not role_name:
            return None
        current_roles = self.get_roles_for_user(user_name, user_id) or []
        after_roles = list(current_roles)
        role_lower = role_name.lower()
        if role_state == 'present-for-user' and role_lower not in after_roles:
            after_roles.append(role_lower)
        elif role_state == 'absent-for-user' and role_lower in after_roles:
            after_roles = [r for r in after_roles if r != role_lower]
        return check_diff_utils.compute_diff(
            {'roles': current_roles}, {'roles': after_roles})

    def _build_create_diff(self, user_name, user_id, enabled, primary_group,
                           home_directory, full_name, email, role_state,
                           role_name):
        """Build the create diff: before={}, after={desired fields}.

        Story-74631-part1 Phase 5 (ER FR-3.1): ``password`` is never
        included (hard requirement, enforced via ``no_log_keys()``).
        """
        if not getattr(self.module, '_diff', False):
            return None
        after = {}
        if user_name is not None:
            after['user_name'] = user_name
        if user_id is not None:
            after['user_id'] = user_id
        if enabled is not None:
            after['enabled'] = enabled
        if primary_group is not None:
            after['primary_group'] = primary_group
        if home_directory is not None:
            after['home_directory'] = home_directory
        if self.module.params.get('shell') is not None:
            after['shell'] = self.module.params['shell']
        if full_name is not None:
            after['full_name'] = full_name
        if email is not None:
            after['email'] = email
        if self.module.params.get('password_expires') is not None:
            after['password_expires'] = self.module.params['password_expires']
        if self.module.params.get('expiry') is not None:
            after['expiry'] = self.module.params['expiry']
        if role_state == 'present-for-user' and role_name:
            after['roles'] = [role_name.lower()]
        exclude = check_diff_utils.no_log_keys(get_user_parameters())
        return check_diff_utils.compute_diff({}, after, exclude_keys=exclude)

    def _build_delete_diff(self, user_details):
        """Build the delete diff: before={existing fields}, after={}.

        Story-74631-part1 Phase 5 (ER FR-3.1): ``password`` is never
        included (hard requirement, enforced via ``no_log_keys()``).
        """
        if not getattr(self.module, '_diff', False):
            return None
        before = get_user_params_from_details(user_details)
        exclude = check_diff_utils.no_log_keys(get_user_parameters())
        return check_diff_utils.compute_diff(before, {}, exclude_keys=exclude)

    @staticmethod
    def _merge_diffs(*diffs):
        """Merge multiple before/after diff dicts into a single diff.

        Story-74631-part1 Phase 5: lets the update-field diff and the
        role diff coexist in a single ``result['diff']`` payload. Returns
        ``None`` when every input diff is ``None`` or empty.
        """
        merged_before = {}
        merged_after = {}
        has_content = False
        for diff in diffs:
            if not diff:
                continue
            if diff.get('before') or diff.get('after'):
                has_content = True
            merged_before.update(diff.get('before') or {})
            merged_after.update(diff.get('after') or {})
        if not has_content:
            return None
        return {'before': merged_before, 'after': merged_after}

    def check_if_id_exists(self, user_name, user_details):
        """
        Check if the id exists
        :param user_name: User name
        :param user_details: User details
        :return: True if id exists.
        """
        if user_name == user_details['uid']['name']:
            return False
        return True

    def perform_module_operation(self):
        """
        Perform different actions on user module based on parameters
        chosen in playbook
        """
        user_name = self.module.params['user_name']
        user_id = self.module.params['user_id']
        password = self.module.params['password']
        access_zone = self.module.params['access_zone']
        provider_type = self.module.params['provider_type']
        enabled = self.module.params['enabled']
        primary_group = self.module.params['primary_group']
        full_name = self.module.params['full_name']
        email = self.module.params['email']
        state = self.module.params['state']
        role_name = self.module.params['role_name']
        role_state = self.module.params['role_state']

        changed = False
        # Validate the local-only parameters before any API call is issued so
        # an unsupported provider fails fast with a parameter-specific message.
        self.validate_local_only_params(provider_type)
        self.validate_expiry()
        self._validate_isi_sdk_compatibility()
        home_directory, auth_user_id = self.set_validate_params(access_zone, user_name, user_id,
                                                                email, role_name, role_state)
        if state == "present":
            user_details = self.collect_user_details(auth_user_id, access_zone,
                                                     provider_type, role_name, role_state,
                                                     user_name, user_id)
            if user_details is not None and user_name is not None:
                id_exists = self.check_if_id_exists(user_name, user_details)
                if id_exists:
                    error_message = "User already exists with UID %s" % user_id
                    LOG.error(error_message)
                    self.module.fail_json(msg=error_message)
            # If User Details is None, User is created.
            if not user_details:
                changed = self.create_new_user(user_name, user_id, password, access_zone,
                                               provider_type, enabled, primary_group,
                                               home_directory, full_name, email,
                                               role_state, role_name, auth_user_id)

            else:
                changed = self.modify_existing_user(user_name, user_id, role_name,
                                                    role_state, auth_user_id, user_details,
                                                    home_directory, access_zone, provider_type,
                                                    enabled, primary_group, full_name, email)
        # State == Absent (Delete User Account)
        else:
            changed = self.delete_existing_user(provider_type, auth_user_id,
                                                access_zone, role_name, role_state,
                                                user_name, user_id)
        '''
        Finally update the module changed state and saving updated user
        details
        '''
        user_details = self.get_user_details(
            auth_user_id, access_zone, provider_type)
        if user_details and access_zone.lower() == 'system':
            user_details['roles'] = self.get_roles_for_user(user_name, user_id)
        self.result["changed"] = changed
        self.result["user_details"] = user_details
        self.module.exit_json(**self.result)


def get_user_params_from_details(user_details):
    user_params = {
        'user_id': user_details['uid']['id'].split(":")[1],
        'user_name': user_details['id'],
        'access_zone': user_details['provider'].split(":")[1],
        "provider_type":
            user_details['provider'].split(":")[0].split("-")[1],
        'enabled': bool(user_details['enabled']),
        'primary_group': user_details['primary_group_sid']['name'],
        'home_directory': user_details['home_directory'],
        'shell': user_details['shell'],
        'full_name': user_details['gecos'],
        'email': user_details['email'],
        'password_expires': user_details.get('password_expires'),
        'expiry': user_details.get('expiry')}
    return user_params


def get_user_parameters():
    """This method provide parameter required for the ansible user
    modules on PowerScale"""
    return {
        'user_name': {'type': 'str'},
        'user_id': {'type': 'int'},
        'password': {'type': 'str', 'no_log': True},
        'access_zone': {'type': 'str', 'default': 'system'},
        'provider_type': {'type': 'str', 'default': 'local',
                          'choices': ['local', 'file', 'ldap', 'ads', 'nis']},
        'enabled': {'type': 'bool'},
        'primary_group': {'type': 'str'},
        'home_directory': {'type': 'str'},
        'shell': {'type': 'str'},
        'full_name': {'type': 'str'},
        'email': {'type': 'str'},
        'password_expires': {'type': 'bool'},
        'expiry': {'type': 'int'},
        'state': {'type': 'str', 'required': True,
                  'choices': ['present', 'absent']},
        'role_name': {'type': 'str'},
        'role_state': {'type': 'str',
                       'choices': ['present-for-user', 'absent-for-user']},
        'update_password': {'type': 'str', 'choices': ['on_create', 'always'], 'default': 'always'},
    }


def main():
    """ Create PowerScale User object and perform actions on it
        based on user input from playbook"""
    obj = User()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
