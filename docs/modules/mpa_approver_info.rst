.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _mpa_approver_info_module:


mpa_approver_info -- Get Multi-Party Authorization approver information on PowerScale
=====================================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Retrieve the Multi-Party Authorization (MPA) approvers registered on a PowerScale cluster.

Approvers can be listed, filtered by registration status, or viewed by ID.

This module requires OneFS 9.14 or later.


Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  registration_status (optional, str, None)
    Return only approvers with this registration status.

    Valid choices are :literal:`Registration_Initiated`, :literal:`Pending_Approval`, :literal:`Registered`, :literal:`Registration_Denied`.


  approver_id (optional, str, None)
    The ID of a single approver to retrieve.

    The module fails if no approver with this ID exists.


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
   - Approvers cannot be registered, approved or removed with this module.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: List all MPA approvers
      dellemc.powerscale.mpa_approver_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
    
    - name: List registered MPA approvers
      dellemc.powerscale.mpa_approver_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        registration_status: "Registered"
    
    - name: View one MPA approver
      dellemc.powerscale.mpa_approver_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        approver_id: "alice"



Return Values
-------------

approvers (always, list, [{'approver_id': 'alice', 'creation_time': 1700000000, 'registration_status': 'Registered', 'registration_update_time': 1700000100}])
  The list of MPA approvers.


  approver_id (, str, )
    The approver ID.


  creation_time (, int, )
    Creation time in Unix epoch seconds.


  registration_status (, str, )
    The registration status of the approver.


  registration_update_time (, int, )
    Last registration update time in Unix epoch seconds.




changed (always, bool, false)
  Whether or not the resource has changed.





Status
------





Authors
~~~~~~~

- Sankaranarayanan RM (@sankaranarayanan-rm)
