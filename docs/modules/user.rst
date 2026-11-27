.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _user_module:


user -- Manage users on the PowerScale Storage System
=====================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Managing Users on the PowerScale Storage System includes create user, delete user, update user, get user, add role and remove role.



Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system running OneFS 9.12.x, 9.13.x, 9.15.x or 9.16.x.
- Ansible\-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  user_name (optional, str, None)
    The name of the user account.


  user_id (optional, int, None)
    The :emphasis:`user\_id` is auto generated or can be assigned at the time of creation.

    For all other operations either :emphasis:`user\_name` or :emphasis:`user\_id` is needed.


  password (optional, str, None)
    The password for the user account.

    Required only in the creation of a user account.

    If given in other operations then the password will be ignored.


  access_zone (optional, str, system)
    This option mentions the zone in which a user is created.

    For creation, :emphasis:`access\_zone` acts as an attribute for the user.

    For all other operations :emphasis:`access\_zone` acts as a filter.


  provider_type (optional, str, local)
    This option defines the type which will be used to authenticate the user.

    Creation, Modification and Deletion is allowed for local users.

    Adding and removing roles is allowed for all users of the system access zone.

    Getting user details is allowed for all users.

    If the :emphasis:`provider\_type` is 'ads' then domain name of the Active Directory Server has to be mentioned in the :emphasis:`user\_name`. The format for the :emphasis:`user\_name` should be 'DOMAIN\_NAME\\user\_name' or "DOMAIN\_NAME\\\\user\_name".

    This option acts as a filter for all operations except creation.


  enabled (optional, bool, None)
    Enabled is a bool variable which is used to enable or disable the user account.


  primary_group (optional, str, None)
    A user can be member of multiple groups of which one group has to be assigned as primary group.

    This group will be used for access checks and can also be used when creating files.

    A user can be added to the group using Group Name.


  home_directory (optional, str, None)
    The path specified in this option acts as a home directory for the user.

    The directory which is given should not be already in use.

    For a user in a system access zone, the absolute path has to be given.

    For users in a non\-system access zone, the path relative to the non\-system Access Zone's base directory has to be given.


  shell (optional, str, None)
    This option is for choosing the type of shell for the user account.


  full_name (optional, str, None)
    The additional information about the user can be provided using full\_name option.


  email (optional, str, None)
    The email id of the user can be added using email option.

    The email id can be set at the time of creation and modified later.


  state (True, str, None)
    The state option is used to mention the existence of the user account.


  role_name (optional, str, None)
    The name of the role which a user will be assigned.

    User can be added to multiple roles.


  role_state (optional, str, None)
    The :emphasis:`role\_state` option is used to mention the existence of the role for a particular user.

    It is required when a role is added or removed from user.


  password_expires (optional, bool, None)
    Whether the user's password is subject to the password expiration policy defined on the PowerScale cluster.

    When :literal:`true`\ , the cluster's password\-age policy applies and the user must change their password before it reaches the configured :emphasis:`max\_password\_age`.

    When :literal:`false`\ , the password never expires regardless of cluster\-level policy.

    Only supported for local users (\ :emphasis:`provider\_type`\ =\ :literal:`local`\ ). The module will fail with a parameter\-specific error if used with a non\-local provider.

    Omitting this parameter on update leaves the current setting unchanged (idempotent).


  expiry (optional, int, None)
    Unix epoch timestamp (integer) at which the user account expires.

    After this timestamp the account is disabled and the user can no longer authenticate.

    Set to :literal:`0` to clear a previously configured account expiry, making the account permanent.

    Only supported for local users (\ :emphasis:`provider\_type`\ =\ :literal:`local`\ ). The module will fail with a parameter\-specific error if used with a non\-local provider.

    The valid range is :literal:`0` to :literal:`4294967295` (inclusive). Boolean values are rejected even though Python treats :literal:`bool` as a subclass of :literal:`int`.

    Omitting this parameter on update leaves the current expiry unchanged (idempotent).

    :strong:`Epoch conversion tip:`\  Use :literal:`date \-d '2025\-06\-30T23:59:59Z' +%s` on Linux or :literal:`Get\-Date '2025\-06\-30T23:59:59Z' \-UFormat %s` in PowerShell to obtain the epoch value. All timestamps are in UTC.


  update_password (optional, str, always)
    This parameter controls the way the :emphasis:`password` is updated during the creation and modification of a user.

    :literal:`always` will update password for each execution.

    :literal:`on\_create` will only set while creating a user.

    For modifying :emphasis:`password`\ , set the :emphasis:`update\_password` to :literal:`always`.


  onefs_host (True, str, None)
    IP address or FQDN of the PowerScale cluster.


  port_no (False, str, 8080)
    Port number of the PowerScale cluster.It defaults to 8080 if not specified.


  verify_ssl (True, bool, None)
    boolean variable to specify whether to validate SSL certificate or not.

    :literal:`true` \- indicates that the SSL certificate should be verified.

    :literal:`false` \- indicates that the SSL certificate should not be verified.


  api_user (True, str, None)
    username of the PowerScale cluster.


  api_password (True, str, None)
    the password of the PowerScale cluster.





Notes
-----

.. note::
   - The :emphasis:`check\_mode` is supported.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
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



Return Values
-------------

changed (always, bool, )
  Whether or not the resource has changed.


user_details (When user exists, complex, )
  Details of the user.


  email (, str, )
    The email of the user.


  enabled (, bool, )
    Enabled is a bool variable which is used to enable or disable the user account.


  gecos (, str, )
    The full description of the user.


  gid (, complex, )
    The details of the primary group for the user.


    id (, str, )
      The id of the primary group.


    name (, str, )
      The name of the primary group.


    type (, str, )
      The resource's type is mentioned.



  home_directory (, str, )
    The directory path acts as the home directory for the user's account.


  name (, str, )
    The name of the user.


  provider (, str, )
    The provider contains the provider type and access zone.


  roles (For all users in system access zone., list, )
    The list of all the roles of which user is a member.


  shell (, str, )
    The type of shell for the user account.


  uid (, complex, )
    Details about the id and name of the user.


    id (, str, )
      The id of the user.


    name (, str, )
      The name of the user.


    type (, str, )
      The resource's type is mentioned.



  expired (, bool, )
    Whether the user account has expired based on the configured :emphasis:`expiry` timestamp. :literal:`true` means the account is disabled and the user cannot authenticate.


  password_expired (, bool, )
    Whether the user's password has exceeded the cluster's maximum password age. :literal:`true` means the user must change their password at next login.


  password_expiry (, int, )
    Unix epoch timestamp (seconds since 1970\-01\-01 UTC) at which the user's password will expire. Only meaningful when :emphasis:`password\_expires` is :literal:`true`.


  max_password_age (, int, )
    Maximum password age in seconds before the password must be changed. This value comes from the cluster's password policy and is read\-only.






Status
------





Authors
~~~~~~~

- P Srinivas Rao (@srinivas-rao5) <ansible.team@dell.com>
- Trisha Datta (@trisha-dell) <ansible.team@dell.com>

