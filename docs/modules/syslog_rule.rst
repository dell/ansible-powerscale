.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _syslog_rule_module:


syslog_rule -- Manage syslog routing rules on a PowerScale Storage System
=========================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Managing syslog routing rules on a PowerScale system includes creating a rule, replacing a differing rule, removing a rule, and retrieving the current configuration via check mode and diff mode.

Requires OneFS 9.15 or later.

The platform has no in\-place update for rules (HTTP 405); a rule that differs from the request is replaced as one change \-\- the original is deleted and the new definition is created. If the create fails, the original is restored; if the restore also fails, the task fails with the original rule definition in the message for manual recovery.



Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible\-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  name (True, str, None)
    The unique name of the syslog routing rule.

    Must be 1\-255 characters matching :literal:`^[A\-Za\-z0\-9\_]+$`.


  selectors (optional, list, None)
    The list of facility/severity selectors that determine which messages this rule routes.

    Required when :emphasis:`state=present`\ ; 1\-1024 entries.


    facility (True, str, None)
      The syslog facility to match, or :literal:`\*` for all facilities.

      The allowed values are the facilities the OneFS API accepts, :literal:`\*`\ , :literal:`kern`\ , :literal:`user`\ , :literal:`mail`\ , :literal:`daemon`\ , :literal:`auth`\ , :literal:`syslog`\ , :literal:`lpr`\ , :literal:`news`\ , :literal:`uucp`\ , :literal:`cron`\ , :literal:`authpriv`\ , :literal:`ftp`\ , :literal:`ntp`\ , :literal:`security`\ , :literal:`console`\ , :literal:`local0` to :literal:`local7`\ , :literal:`audit`\ , :literal:`cevents`\ , :literal:`cifs`\ , :literal:`ifs`\ , :literal:`ifsaccess`\ , :literal:`ifsidi`\ , :literal:`ifsmaster`\ , :literal:`ifssnap`\ , :literal:`ifssstore`\ , :literal:`istat`\ , :literal:`lbfo`\ , :literal:`mark` and :literal:`nfs`.


    severity (True, str, None)
      The minimum/exact severity to match (see :emphasis:`qualifier`\ ), or :literal:`\*` for all severities.

      The allowed values are :literal:`\*`\ , :literal:`emerg`\ , :literal:`alert`\ , :literal:`crit`\ , :literal:`err`\ , :literal:`error`\ , :literal:`warning`\ , :literal:`warn`\ , :literal:`notice`\ , :literal:`info`\ , :literal:`debug` and :literal:`none`.


    qualifier (optional, str, None)
      How :emphasis:`severity` is compared against incoming messages.

      When omitted, this module always sends :literal:`equal\_to` explicitly rather than relying on undocumented platform default behavior.



  tag (optional, str, None)
    An optional tag applied to messages routed by this rule.

    1\-255 characters with no whitespace.


  destination (optional, str, None)
    Where this rule routes matching messages.

    Either the name of a configured syslog remote server (no :literal:`/`\ ), or a :literal:`/var/log/...` file path.

    Required when :emphasis:`state=present`.


  state (optional, str, present)
    The desired state of the syslog routing rule.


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
   - This module has no protocol or encryption option for the connection between the PowerScale cluster and the rule's destination server; that connection is plain UDP/TCP as configured on the cluster, and the customer is responsible for trusting the network path. A file\-path destination is local to the cluster and is not affected by this limitation.
   - Requires an API account with the :literal:`ISI\_PRIV\_LOGIN\_PAPI` and :literal:`ISI\_PRIV\_SYSLOG` (write) privileges. The built\-in :literal:`SystemAdmin` and :literal:`SecurityAdmin` roles have write access; :literal:`AuditAdmin` has read\-only access (sufficient for :emphasis:`syslog\_rule\_info` but not for this module). Root access is not required.
   - Creating, replacing and deleting syslog servers and rules is not gated by Multi\-Party Authorization (MPA). On a cluster with MPA enabled these calls complete immediately and no approval request is created, so this module has no MPA wait or request\-ID behavior. Checked on OneFS 9.15 and 9.16 clusters with MPA enabled.
   - A rule whose :emphasis:`selectors`\ , :emphasis:`tag`\ , or :emphasis:`destination` differs from an existing rule of the same name is replaced as a single change (delete the original, create the new definition), because the platform has no in\-place update for rules. This is the opposite of :emphasis:`syslog\_server`\ , which fails rather than replacing on difference. During a replace there is a brief window, between the delete and the create, in which messages matching the old selectors are not routed by this rule.
   - When :emphasis:`qualifier` is omitted on a selector, the platform does not record an explicit comparison mode (confirmed live \-\- the field is simply absent from the stored rule). To make results predictable and idempotent regardless of the platform's internal default matching behavior, this module always sends an explicit :literal:`equal\_to` when a selector omits :emphasis:`qualifier`.
   - :emphasis:`tag` and a non\-path :emphasis:`destination` must not contain whitespace; this mirrors the platform's own restriction on these fields and catches invalid input before any call is made.
   - A file :emphasis:`destination` must be a canonical path under :literal:`/var/log/` with no :literal:`..` traversal segment and must name a file, not a directory \-\- :literal:`/var/log` and :literal:`/var/log/` are both rejected. Note that the platform does not currently reject every unsafe variant of this on its own (for example, directory\-destination requests), so this module's own validation is the enforcement point.
   - A rule with roughly 128\-255 or more selectors can become impossible to delete due to a known platform defect; this module does not work around it and surfaces the platform's error as\-is if it occurs.
   - A rule created against a brand\-new :literal:`/var/log/...` file that has never been written to on a given cluster node silently loses the matching messages on that node. The platform pushes the rule to every node, but only the node that served the create\-rule call creates the file, and no error is reported. Confirmed live on OneFS 9.15.0.2 and 9.16.0.0 clusters. This is a platform\-level limitation \-\- the PAPI has no per\-node file\-creation call for this module to make. It does not affect a destination file that already exists on every node.
   - To recover a node that is not logging, create the file on that node and send its :literal:`syslogd` a SIGHUP (for example, create the file with :literal:`touch` and then reload :literal:`syslogd`). Creating the file alone is not enough. This needs root shell access on each node and is not done through the API.
   - A non\-path :emphasis:`destination` is matched against configured server names with an exact, case\-sensitive comparison (for example :literal:`Splunk` and :literal:`splunk` are treated as different servers).
   - This module manages syslog routing rules only. It is unrelated to OneFS audit syslog forwarding (\ :literal:`isi audit settings`\ ), which is a separate feature with its own configuration surface.
   - Rules configured by any means other than this module's API calls (for example, directly through the OneFS CLI or WebUI in a way that bypasses the PAPI endpoint) are not guaranteed to be visible to or manageable by this module.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Create a rule routing all errors to a server
      dellemc.powerscale.syslog_rule:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        name: "rule1"
        selectors:
          - facility: "*"
            severity: "error"
        destination: "splunk"
        state: "present"

    - name: Create a rule routing auth warnings to a file, with a tag
      dellemc.powerscale.syslog_rule:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        name: "rule2"
        selectors:
          - facility: "auth"
            severity: "warning"
            qualifier: "equal_to"
        tag: "auth-events"
        destination: "/var/log/auth_events.log"
        state: "present"

    - name: Remove a rule
      dellemc.powerscale.syslog_rule:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        name: "rule1"
        state: "absent"



Return Values
-------------

changed (always, bool, False)
  A boolean indicating if the task had to make changes.


diff (when diff mode is enabled, dict, )
  The differences between the before and after states.


  before (, dict, )
    The rule configuration before changes.


  after (, dict, )
    The rule configuration after changes.



syslog_rule_details (always, dict, {'name': 'rule1', 'selectors': [{'facility': '*', 'severity': 'error'}], 'tag': None, 'destination': 'splunk'})
  The current syslog routing rule configuration after module execution. Empty when the rule does not exist (e.g. after a successful removal).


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

