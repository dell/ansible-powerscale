.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _syslog_server_info_module:


syslog_server_info -- Get syslog remote server information on a PowerScale Storage System
=========================================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Retrieving information about the syslog remote servers configured on a PowerScale system, including the name, host, port, and attached routing rule names of each server.

This is a read\-only module and never modifies the cluster.

Requires OneFS 9.15 or later.



Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible\-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  name (False, str, None)
    The name of a specific syslog remote server to retrieve.

    When omitted, all configured servers are returned.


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
   - This module does not make any changes.
   - Requires OneFS 9.15 or later.
   - Requires an API account with the :literal:`ISI\_PRIV\_LOGIN\_PAPI` and :literal:`ISI\_PRIV\_SYSLOG` (read) privileges. The built\-in :literal:`AuditAdmin`\ , :literal:`SystemAdmin`\ , and :literal:`SecurityAdmin` roles all have sufficient read access for this module. Root access is not required.
   - Syslog servers and rules are not gated by Multi\-Party Authorization (MPA), so MPA state does not affect this module.
   - This module reports remote syslog server destinations only. It is unrelated to OneFS audit syslog forwarding (\ :literal:`isi audit settings`\ ), which is a separate feature with its own configuration surface.
   - Syslog servers configured by any means other than this module's sibling :emphasis:`syslog\_server` module (for example, directly through the OneFS CLI or WebUI in a way that bypasses the PAPI endpoint) are not guaranteed to be visible to this module.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Get all configured syslog remote servers
      dellemc.powerscale.syslog_server_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"

    - name: Get a specific syslog remote server by name
      dellemc.powerscale.syslog_server_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        name: "splunk"



Return Values
-------------

changed (always, bool, False)
  Whether or not the resource has changed. Always :literal:`false` for this read\-only module.


syslog_server_details (always, list, [{'name': 'splunk', 'host': '192.0.2.1', 'port': 514, 'rules': ['rule1']}])
  The list of configured syslog remote servers. Empty when none are configured, or when a specific :emphasis:`name` is not found.


  name (, str, )
    The server name.


  host (, str, )
    The remote syslog server host.


  port (, int, )
    The remote syslog server port, when set.


  rules (, list, )
    The names of routing rules attached to this server.






Status
------





Authors
~~~~~~~

- Devin AI (@devin-ai-integration)

