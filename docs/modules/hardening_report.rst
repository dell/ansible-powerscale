.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _hardening_report_module:


hardening_report -- Create a security hardening report on PowerScale
====================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Create a new hardening report on a PowerScale cluster and wait until the cluster has generated it.

OneFS creates a report only after a profile is applied or removed, and does not refresh it after a node reboots, so the report keeps showing the state from before the reboot. Use this module to read the current state, for example after the Root Lockdown reboot.

Returns the new report and the nodes that still need a reboot.

This module requires OneFS 9.14 or later.


Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  report_profile (optional, str, None)
    Return the report and the reboot-required nodes for this profile only.

    The profile is validated against the profiles on the cluster.


  wait_timeout (optional, int, 300)
    Seconds to wait for the cluster to generate the new report. A report counts as new when its newest rule-check time differs from the previous report, because the cluster clock can step back after a reboot.

    The module fails when the report is not generated in this time.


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
   - The :emphasis:`check\_mode` is supported. Check mode creates no report and returns :literal:`changed=true` with the existing report.
   - Every run creates a report, so the module always reports :literal:`changed=true`.
   - Creating a report is not a Multi-Party Authorization privileged action.
   - The cluster must be reachable, so with a rolling reboot retry the task until the nodes are back.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Create a hardening report
      dellemc.powerscale.hardening_report:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
    
    - name: Create the root lockdown report until no node needs a reboot
      dellemc.powerscale.hardening_report:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        report_profile: "root-lockdown"
        wait_timeout: 120
      register: rlm_report
      until: rlm_report is succeeded and
             rlm_report.reboot_required_nodes | length == 0
      retries: 30
      delay: 30



Return Values
-------------

changed (always, bool, )
  Whether or not a report was created.




reboot_required_nodes (always, list, [{'lnn': 2, 'name': 'Node 2', 'profile': 'root-lockdown', 'status': 'Not Compliant'}])
  The nodes that the report shows as still needing a reboot.


  lnn (, int, )
    The logical node number.


  name (, str, )
    The node name.


  profile (, str, )
    The profile the node status belongs to.


  status (, str, )
    The node status in the report.




reports (always, dict, {'profiles': [{'applied': True, 'cluster_wide': {}, 'name': 'root-lockdown', 'nodes': [], 'status': 'Compliant'}]})
  The new hardening report, with cluster-wide and per-node rule results for each profile.

  In check mode, the existing report, or :literal:`null` when there is none.





Status
------





Authors
~~~~~~~

- Sankaranarayanan RM (@sankaranarayanan-rm)

