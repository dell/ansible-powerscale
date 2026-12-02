.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _mpa_request_module:


mpa_request -- Manage Multi-Party Authorization requests on PowerScale
======================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Create, update and cancel Multi-Party Authorization (MPA) requests on a PowerScale cluster.

Optionally wait until a registered approver approves the request.

This module requires OneFS 9.14 or later.


Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  action (optional, str, None)
    The privileged action to request, for example :literal:`apply_hardening`.

    Required with :emphasis:`service` to create a request.


  service (optional, str, None)
    The service that owns the privileged action, for example :literal:`hardening`.

    Required with :emphasis:`action` to create a request.


  resource_type (optional, str, None)
    The type of resource the action targets.


  resource_ids (optional, list, None)
    The resource IDs the action targets.

    Can be updated while the request is pending.


  request_for (optional, str, None)
    The user the request is created for.


  action_payload (optional, list, None)
    Key/value pairs for the privileged action.

    On update, only the values of keys that already exist on the request can be changed.


    key (True, str, None)
      The payload key.


    value (True, str, None)
      The payload value.



  zone (optional, str, None)
    The access zone of the request.


  request_id (optional, str, None)
    The ID of an existing request to update, wait on or cancel.

    Required when :emphasis:`state` is :literal:`absent`.

    When set, :emphasis:`action`, :emphasis:`service`, :emphasis:`resource\_type` and :emphasis:`request\_for` are ignored.


  state (optional, str, present)
    :literal:`present` creates a request, or updates the request given by :emphasis:`request\_id`.

    :literal:`absent` cancels the request given by :emphasis:`request\_id`.

    Valid choices are :literal:`present`, :literal:`absent`.


  mpa_wait_for_approval (optional, bool, False)
    Wait until the request is approved, rejected or cancelled, or until :emphasis:`mpa\_wait\_timeout` passes.

    The module fails unless the request is approved.

    Ignored in check mode and when :emphasis:`state` is :literal:`absent`.


  mpa_wait_timeout (optional, int, 600)
    Seconds to wait for approval.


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
   - The :emphasis:`check\_mode` is supported.
   - Creating a request is idempotent. A pending request created by :emphasis:`api\_user` with the same action, service, resource type, resource IDs, zone and, when given, :emphasis:`request\_for` and :emphasis:`action\_payload`, is returned with :literal:`changed=false`. Requests created by other users are never reused.
   - Actions that OneFS only creates automatically, such as :literal:`delete_snapshot`, cannot be requested manually.
   - Requests cannot be approved or rejected with this module, and no parameter accepts an approver one-time code.
   - Cancelling sends :literal:`status=cancelled`; OneFS has no request delete.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Request approval to apply the root lockdown hardening profile
      dellemc.powerscale.mpa_request:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        action: "apply_hardening"
        service: "hardening"
        resource_type: "profile"
        resource_ids:
          - "root-lockdown"
      register: mpa_req
    
    - name: Wait for a human approver to approve the request
      dellemc.powerscale.mpa_request:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        request_id: "{{mpa_req.request.id}}"
        mpa_wait_for_approval: true
        mpa_wait_timeout: 1800
    
    - name: Update the resources of a pending request
      dellemc.powerscale.mpa_request:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        request_id: "{{mpa_req.request.id}}"
        resource_ids:
          - "stig"
    
    - name: Cancel a request
      dellemc.powerscale.mpa_request:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        request_id: "{{mpa_req.request.id}}"
        state: "absent"



Return Values
-------------

changed (always, bool, false)
  Whether or not the resource has changed.


request (always, dict, {'id': 'req-1001', 'action': 'apply_hardening', 'service': 'hardening', 'status': 'pending', 'created_by': 'root', 'request_for': 'root', 'creation_time': 1700001000, 'last_update_time': 1700001000, 'zone_id': 1, 'resource_type': 'profile', 'resource_ids': ['root-lockdown'], 'action_payload': [], 'approvals': []})
  The MPA request.
  In check mode, for a request that would be created, the planned request body.


  action (, str, )
    The privileged action.


  action_payload (, list, )
    The key/value payload of the action.


  approvals (, list, )
    The approval decisions.


  created_by (, str, )
    The user who created the request.


  creation_time (, int, )
    Creation time in Unix epoch seconds.


  id (, str, )
    The request ID.


  last_update_time (, int, )
    Last update time in Unix epoch seconds.


  request_for (, str, )
    The user the request was created for.


  resource_ids (, list, )
    The resource IDs the action targets.


  resource_type (, str, )
    The type of resource the action targets.


  service (, str, )
    The service that owns the action.


  status (, str, )
    The request status.


  zone_id (, int, )
    The ID of the access zone of the request.






Status
------





Authors
~~~~~~~

- Sankaranarayanan RM (@sankaranarayanan-rm)
