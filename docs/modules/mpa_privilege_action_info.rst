.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _mpa_privilege_action_info_module:


mpa_privilege_action_info -- Get Multi-Party Authorization privileged action information on PowerScale
======================================================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

List the privileged actions that Multi-Party Authorization (MPA) gates on a PowerScale cluster, with the service that owns each action and whether a request can be created manually or automatically.

The metadata returned by the cluster is authoritative for the set of actions on that OneFS version.

This module requires OneFS 9.14 or later.

The cluster only returns this metadata when MPA is enabled.


Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  service (optional, str, None)
    Return only the actions owned by this service or component.


  action (optional, str, None)
    Return only the privileged action with this name.


  manual (optional, bool, None)
    When :literal:`true`, return only actions whose requests can be created manually through the UI, CLI or API.

    When :literal:`false`, return only actions that cannot be created manually.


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
   - This is a read-only info module and does not make any changes.
   - The :emphasis:`check\_mode` is supported.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: List all MPA privileged actions
      dellemc.powerscale.mpa_privilege_action_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
    
    - name: List the actions that can be requested manually
      dellemc.powerscale.mpa_privilege_action_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        manual: true
    
    - name: List the actions of one service
      dellemc.powerscale.mpa_privilege_action_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        service: "snapshot"



Return Values
-------------

changed (always, bool, false)
  Whether or not the resource has changed.




privileged_actions (always, list, [{'action': 'apply_hardening', 'auto_creation': True, 'description': 'Apply a hardening profile', 'display_name': 'Apply hardening', 'manual_creation': True, 'number_of_approvals_required': 2, 'service': 'hardening', 'service_display_name': 'Hardening'}])
  The privileged actions gated by MPA.


  action (, str, )
    The privileged action name.


  auto_creation (, bool, )
    Whether a request is created automatically when the action is attempted.


  description (, str, )
    Description of the action.


  display_name (, str, )
    Display name of the action.


  manual_creation (, bool, )
    Whether a request can be created manually.


  number_of_approvals_required (, int, )
    Approvals needed, when the cluster reports it.


  service (, str, )
    The service or component that owns the action.


  service_display_name (, str, )
    Display name of the owning service.





Status
------





Authors
~~~~~~~

- Sankaranarayanan RM (@sankaranarayanan-rm)
