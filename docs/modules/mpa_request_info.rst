.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _mpa_request_info_module:


mpa_request_info -- Get Multi-Party Authorization request information on PowerScale
===================================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Retrieve the Multi-Party Authorization (MPA) requests on a PowerScale cluster.

Requests can be listed, filtered, or viewed by ID.

All result pages are collected automatically.

This module requires OneFS 9.14 or later.


Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  request_id (optional, str, None)
    The ID of a single MPA request to retrieve.

    The module fails if no request with this ID exists.

    When set, the list filters other than :emphasis:`zone` are ignored.


  status (optional, str, None)
    Return only requests with this status.

    Valid choices are :literal:`approved`, :literal:`cancelled`, :literal:`completed`, :literal:`pending`, :literal:`rejected`.


  action (optional, str, None)
    Return only requests for this privileged action, for example :literal:`apply_hardening`.


  service (optional, str, None)
    Return only requests for actions owned by this service, for example :literal:`hardening`.


  created_by (optional, str, None)
    Return only requests created by this user.


  request_for (optional, str, None)
    Return only requests created for this user.


  zone (optional, str, None)
    The access zone of the requests.


  limit (optional, int, None)
    The number of requests to fetch per page.

    All pages are returned regardless of this value.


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
   - Requests cannot be created, approved or cancelled with this module.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: List all MPA requests
      dellemc.powerscale.mpa_request_info:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
    
    - name: List pending hardening requests created by the current user
      dellemc.powerscale.mpa_request_info:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        status: "pending"
        service: "hardening"
        created_by: "{{api_user}}"
    
    - name: View one MPA request
      dellemc.powerscale.mpa_request_info:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        request_id: "{{request_id}}"



Return Values
-------------

changed (always, bool, false)
  Whether or not the resource has changed.


requests (always, list, [{'id': 'req-1001', 'action': 'apply_hardening', 'service': 'hardening', 'status': 'pending', 'created_by': 'root', 'request_for': 'root', 'creation_time': 1700001000, 'last_update_time': 1700001000, 'zone_id': 1, 'resource_type': 'profile', 'resource_ids': ['root-lockdown'], 'action_payload': [], 'system_created': False}])
  The list of MPA requests.


  action (, str, )
    The privileged action.


  action_payload (, list, )
    The key/value payload of the action.


  approvals (, list, )
    The approval decisions, including :literal:`approval_valid_before`.
    Returned only when :emphasis:`request\_id` is set.


  cluster_guid (, str, )
    The cluster GUID.
    Returned only when :emphasis:`request\_id` is set.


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


  system_created (, bool, )
    Whether the system created the request.


  zone_id (, int, )
    The ID of the access zone of the request.






Status
------





Authors
~~~~~~~

- Sankaranarayanan RM (@sankaranarayanan-rm)
