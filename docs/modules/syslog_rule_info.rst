.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _syslog_rule_info_module:


syslog_rule_info -- Get syslog routing rule information on a PowerScale Storage System
======================================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Retrieving information about the syslog routing rules configured on a PowerScale system, including selectors, tag, and destination of each rule, optionally scoped to the rules targeting one syslog remote server.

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
    The name of a specific syslog routing rule to retrieve.

    Mutually exclusive with :emphasis:`server\_name`.


  server_name (False, str, None)
    List only the rules that route to this syslog remote server.

    Mutually exclusive with :emphasis:`name`.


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
   - This module reports syslog routing rules only. It is unrelated to OneFS audit syslog forwarding (\ :literal:`isi audit settings`\ ), which is a separate feature with its own configuration surface.
   - Rules configured by any means other than this module's sibling :emphasis:`syslog\_rule` module (for example, directly through the OneFS CLI or WebUI in a way that bypasses the PAPI endpoint) are not guaranteed to be visible to this module.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Get all configured syslog routing rules
      dellemc.powerscale.syslog_rule_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"

    - name: Get a specific syslog routing rule by name
      dellemc.powerscale.syslog_rule_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        name: "rule1"

    - name: Get the rules routing to one syslog server
      dellemc.powerscale.syslog_rule_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        server_name: "splunk"



Return Values
-------------

changed (always, bool, False)
  Whether or not the resource has changed. Always :literal:`false` for this read\-only module.


syslog_rule_details (always, list, [{'name': 'rule1', 'selectors': [{'facility': '*', 'severity': 'error'}], 'tag': None, 'destination': 'splunk'}])
  The list of configured syslog routing rules. Empty when none are configured, or when a specific :emphasis:`name` or :emphasis:`server\_name` is not found.


  name (, str, )
    The rule name.


  selectors (, list, )
    The facility/severity/qualifier selectors.


  tag (, str, )
    The tag applied to routed messages, when set.


  destination (, str, )
    The server name or file path this rule routes to.






Status
------





Authors
~~~~~~~

- Devin AI (@devin-ai-integration)

