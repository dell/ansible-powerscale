.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _syslog_server_module:


syslog_server -- Manage syslog remote servers on a PowerScale Storage System
============================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Managing syslog remote servers on a PowerScale system includes creating a remote server, removing a remote server (optionally cascading to its attached routing rules), and retrieving the current configuration via check mode and diff mode.

Requires OneFS 9.15 or later.

An existing server cannot be modified in place; a server whose host or port differs from the request causes the task to fail without making any change (no replace\-on\-difference semantics for servers).



Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible\-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  name (True, str, None)
    The unique name of the syslog remote server.

    Must be 1\-255 characters matching :literal:`^[A\-Za\-z0\-9\_]+$`.


  host (optional, str, None)
    The IPv4 address, IPv6 address, or fully\-qualified domain name of the remote syslog server.

    Required when :emphasis:`state=present`.


  port (optional, int, None)
    The port on which the remote syslog server listens.

    When omitted on create, the platform's default port is used.

    A server created without :emphasis:`port` differs from a request that supplies one, and vice versa.


  remove_rules (optional, bool, False)
    When :emphasis:`state=absent` and the server has routing rules attached, whether to cascade\-delete those rules before removing the server.

    When :literal:`false` (the default) and rules are attached, the task fails and lists the attached rule names without making any change.


  state (optional, str, present)
    The desired state of the syslog remote server.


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
   - The :emphasis:`diff` mode is supported.
   - Requires OneFS 9.15 or later.
   - This module has no protocol or encryption option for the connection between the PowerScale cluster and the remote syslog server itself; that connection is plain UDP/TCP as configured on the cluster, and the customer is responsible for trusting the network path between them. This module only manages the cluster\-side configuration.
   - Requires an API account with the :literal:`ISI\_PRIV\_LOGIN\_PAPI` and :literal:`ISI\_PRIV\_SYSLOG` (write) privileges. The built\-in :literal:`SystemAdmin` and :literal:`SecurityAdmin` roles have write access; :literal:`AuditAdmin` has read\-only access (sufficient for :emphasis:`syslog\_server\_info` but not for this module). Root access is not required.
   - Creating and deleting syslog servers and rules is not gated by Multi\-Party Authorization (MPA). On a cluster with MPA enabled these calls complete immediately and no approval request is created, so this module has no MPA wait or request\-ID behavior. Checked on OneFS 9.15 and 9.16 clusters with MPA enabled.
   - An existing server whose :emphasis:`host` or :emphasis:`port` differs from the request causes the task to fail without making any change \-\- servers are never replaced or updated in place, unlike :emphasis:`syslog\_rule`\ , which replaces a differing rule.
   - Host comparison against an existing server is an exact, case\-sensitive string match (for example :literal:`SYSLOG.example.com` and :literal:`syslog.example.com` are treated as different hosts).
   - There is no platform\-stored default port; a server created without :emphasis:`port` is distinct from one created with an explicit port, even if the explicit port happens to equal the platform's runtime default.
   - This module manages remote syslog server destinations only. It is unrelated to OneFS audit syslog forwarding (\ :literal:`isi audit settings`\ ), which is a separate feature with its own configuration surface.
   - Syslog servers configured by any means other than this module's API calls (for example, directly through the OneFS CLI or WebUI in a way that bypasses the PAPI endpoint) are not guaranteed to be visible to or manageable by this module.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Create a syslog server with host and port
      dellemc.powerscale.syslog_server:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        name: "splunk"
        host: "192.0.2.1"
        port: 514
        state: "present"

    - name: Create a syslog server by FQDN with no explicit port
      dellemc.powerscale.syslog_server:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        name: "fqdn_server"
        host: "syslog.example.com"
        state: "present"

    - name: Remove a syslog server with no attached rules
      dellemc.powerscale.syslog_server:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        name: "splunk"
        state: "absent"

    - name: Remove a syslog server and cascade-delete its rules
      dellemc.powerscale.syslog_server:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        name: "splunk"
        state: "absent"
        remove_rules: true

    - name: Check what creating a server would change
      dellemc.powerscale.syslog_server:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        name: "splunk"
        host: "192.0.2.1"
        port: 514
        state: "present"
      check_mode: true



Return Values
-------------

changed (always, bool, False)
  A boolean indicating if the task had to make changes.


diff (when diff mode is enabled, dict, )
  The differences between the before and after states.


  before (, dict, )
    The server configuration before changes.


  after (, dict, )
    The server configuration after changes.



syslog_server_details (always, dict, {'name': 'splunk', 'host': '192.0.2.1', 'port': 514, 'rules': []})
  The current syslog remote server configuration after module execution. Empty when the server does not exist (e.g. after a successful removal).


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

