.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _cluster_reboot_module:


cluster_reboot -- Reboot a node or the whole PowerScale cluster
===============================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Reboot one node, or all nodes of a PowerScale cluster in a rolling reboot.

A reboot is never implicit. The module fails, and makes no API call, unless :emphasis:`confirm\_reboot` is :literal:`true`.

Use it, for example, after applying or removing the :literal:`root-lockdown` hardening profile, which needs a cluster reboot to take full effect.

This module requires OneFS 9.14 or later.


Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  reboot_type (True, str, None)
    :literal:`rolling` reboots every node of the cluster through the upgrade framework, so that the cluster stays available.

    :literal:`node` reboots the single node given by :emphasis:`node\_lnn`.

    Valid choices are :literal:`node`, :literal:`rolling`.


  node_lnn (optional, int, None)
    The logical node number (LNN) of the node to reboot.

    Required when :emphasis:`reboot\_type` is :literal:`node`.

    Must be a node of the cluster.


  confirm_reboot (optional, bool, False)
    Must be :literal:`true` for the module to reboot anything.

    When :literal:`false` or not set, the module fails without making any API call, also in check mode.


  drain_timeout (optional, int, None)
    For a rolling reboot, the seconds to wait for SMB clients to disconnect from a node before rebooting it.

    :literal:`0` waits indefinitely.

    When not set, nodes reboot regardless of connected SMB clients.


  alert_timeout (optional, int, None)
    For a rolling reboot, the seconds after draining starts at which an alert is raised.

    Must be less than :emphasis:`drain\_timeout`.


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
   - The :emphasis:`check\_mode` is supported. It validates the request and makes no reboot call.
   - A reboot is not idempotent; every confirmed run requests a reboot and returns :literal:`changed=true`.
   - On OneFS 9.16 the rolling reboot is performed by the upgrade framework, which reboots one node per neighborhood at a time.
   - The module returns once the reboot is requested. It does not wait for the nodes to come back.
   - When the cluster runs in Root Lockdown Mode, connect as an administrator with the SystemAdmin role, because the root account is disabled.
   - A node reboot requested through the node that the module is connected to can end the connection. Connect through a different node or the SmartConnect address.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Preview a rolling reboot of the cluster
      dellemc.powerscale.cluster_reboot:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        reboot_type: "rolling"
        confirm_reboot: true
      check_mode: true
    
    - name: Rolling reboot, waiting up to 10 minutes for SMB clients per node
      dellemc.powerscale.cluster_reboot:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        reboot_type: "rolling"
        drain_timeout: 600
        alert_timeout: 300
        confirm_reboot: true
    
    - name: Reboot node 2
      dellemc.powerscale.cluster_reboot:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        reboot_type: "node"
        node_lnn: 2
        confirm_reboot: true



Return Values
-------------

changed (always, bool, True)
  Whether a reboot was requested, or would be in check mode.




msg (always, str, would perform rolling reboot)
  What was done, or what would be done in check mode.




node_lnn (when :emphasis:`reboot\_type` is :literal:`node`, int, 2)
  The node that was rebooted.




reboot_type (always, str, rolling)
  The type of reboot.





Status
------





Authors
~~~~~~~

- Sankaranarayanan RM (@sankaranarayanan-rm)
