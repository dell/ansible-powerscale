.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _hardening_module:


hardening -- Manage security hardening profiles on PowerScale
=============================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Apply and remove security hardening profiles, such as :literal:`root-lockdown` and :literal:`STIG`, on a PowerScale cluster.

The profile name is validated against the profiles on the cluster.

Optionally validates the Root Lockdown Mode prerequisites before applying.

Supports Multi-Party Authorization (MPA). When approval is required, the module fails with the MPA request ID, or waits for approval and retries once.

This module requires OneFS 9.14 or later.


Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  profile (True, str, None)
    The hardening profile name, for example :literal:`root-lockdown` or :literal:`STIG`.

    Must be one of the profiles returned by the cluster.


  action (True, str, None)
    :literal:`apply` applies the profile.

    :literal:`remove` disables the profile and restores the default settings.

    Valid choices are :literal:`apply`, :literal:`remove`.


  check_prerequisites (optional, bool, False)
    Before applying, verify the Root Lockdown Mode prerequisites, an active Hardening license, an active SmartLock license, an enabled :literal:`compadmin` user with the shell :literal:`/bin/zsh` or :literal:`/usr/local/bin/zsh`, and a user with both the SystemAdmin and SecurityAdmin roles.

    The module fails, naming every missing prerequisite, and makes no change when any is missing.

    Ignored when :emphasis:`action` is :literal:`remove`.


  force (optional, bool, False)
    Send the remove request even when the cluster already shows the profile as not applied, so the module always reports :literal:`changed=true`.

    Needed for the second disable of :literal:`root-lockdown`. After the first disable and a full cluster reboot, OneFS shows the profile as not applied but the root account stays disabled until the disable is run again.

    Ignored when :emphasis:`action` is :literal:`apply`.


  mpa_wait_for_approval (optional, bool, False)
    When MPA approval is required, wait until the MPA request is approved and then retry the operation once.

    When :literal:`false`, the module fails with the MPA request ID.


  mpa_wait_timeout (optional, int, 600)
    Seconds to wait for MPA approval.


  onefs_host (True, str, None)
    IP address or FQDN of the PowerScale cluster.


  port_no (False, str, 8080)
    Port number of the PowerScale cluster.It defaults to 8080 if not specified.


  verify_ssl (True, bool, None)
    boolean variable to specify whether to validate SSL certificate or not.

    :literal:`true` - indicates that the SSL certificate should be verified.

    :literal:`false` - indicates that the SSL certificate should not be verified.


  api_user (True, str, None)
    username of the PowerScale cluster.


  api_password (True, str, None)
    the password of the PowerScale cluster.





Notes
-----

.. note::
   - The :emphasis:`check\_mode` is supported. Check mode makes no change, but still validates the profile, the exclusivity rule and the prerequisites.
   - The :literal:`root-lockdown` and :literal:`STIG` profiles cannot both be applied.
   - Applying or removing :literal:`root-lockdown` needs a cluster reboot to take full effect. Use the :ref:`dellemc.powerscale.hardening_info <ansible_collections.dellemc.powerscale.hardening_info_module>` module to list the nodes that still need a reboot.
   - Removing :literal:`root-lockdown` takes two disables with a full cluster reboot between them. The first disable starts the removal, and after the reboot a second disable, with :emphasis:`force=true`, re-enables the root account. Each disable needs its own MPA approval. See the Root Lockdown removal sample playbook.
   - Approving MPA requests is not supported by this module.
   - For the role prerequisite, users who are direct members of the roles and users who are members of a group that holds the role are counted. Groups nested inside a group are not expanded.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Apply root lockdown after checking the prerequisites
      dellemc.powerscale.hardening:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        profile: "root-lockdown"
        action: "apply"
        check_prerequisites: true
    
    - name: Apply root lockdown and wait for MPA approval
      dellemc.powerscale.hardening:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        profile: "root-lockdown"
        action: "apply"
        mpa_wait_for_approval: true
        mpa_wait_timeout: 1800
    
    - name: Remove root lockdown (first disable)
      dellemc.powerscale.hardening:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        profile: "root-lockdown"
        action: "remove"
    
    - name: Remove root lockdown (second disable, after the cluster reboot)
      dellemc.powerscale.hardening:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        profile: "root-lockdown"
        action: "remove"
        force: true
    
    - name: Remove the STIG profile
      dellemc.powerscale.hardening:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        profile: "STIG"
        action: "remove"



Return Values
-------------

changed (always, bool, false)
  Whether or not the resource has changed.




message (when the profile was applied or removed, str, Hardening profile applied)
  The cluster message for the apply or remove operation.




prerequisites (when :emphasis:`check\_prerequisites` is :literal:`true` and :emphasis:`action` is :literal:`apply`, dict, {'met': True, 'missing': []})
  The result of the prerequisite check.


  met (, bool, )
    Whether every prerequisite is met.


  missing (, list, )
    The missing prerequisites.




profile (always, dict, {'applied': False, 'description': 'Enable security settings that disable the root account.', 'name': 'root-lockdown'})
  The profile as read before any change.


  applied (, bool, )
    Whether the profile was applied.


  description (, str, )
    The profile description.


  name (, str, )
    The profile name.




report (when the profile was applied, list, )
  The rule results returned by the apply operation.





Status
------





Authors
~~~~~~~

- Sankaranarayanan RM (@sankaranarayanan-rm)
