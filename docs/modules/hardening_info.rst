.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _hardening_info_module:


hardening_info -- Get security hardening information on PowerScale
==================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Retrieve the security hardening profiles, the hardening service state and the latest hardening report on a PowerScale cluster.

Lists the nodes that the report shows as still needing a reboot.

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
   - When no report exists, or the Hardening license is not installed, :emphasis:`reports` is :literal:`null` with a message in :emphasis:`reports\_message` and the module does not fail.
   - Nodes needing a reboot are taken from the report node statuses that mention a reboot, or from a node rule that is not applied and whose message mentions a reboot (OneFS reports a pending Root Lockdown reboot this way, with the node status only :literal:`Not Compliant`).
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Get hardening profiles, state and reports
      dellemc.powerscale.hardening_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
    
    - name: Get the root lockdown report only
      dellemc.powerscale.hardening_info:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        report_profile: "root-lockdown"



Return Values
-------------

applied_profiles (always, list, ['root-lockdown'])
  The names of the applied profiles.




changed (always, bool, false)
  Whether or not the resource has changed.




profiles (always, list, [{'applied': True, 'description': 'Enable security settings that disable the root account.', 'name': 'root-lockdown'}, {'applied': False, 'description': 'Enable all STIG security settings', 'name': 'STIG'}])
  The hardening profiles on the cluster.


  applied (, bool, )
    Whether the profile is applied.


  description (, str, )
    The profile description.


  name (, str, )
    The profile name.




reboot_required_nodes (always, list, [{'lnn': 2, 'name': 'node-2', 'profile': 'root-lockdown', 'status': 'Reboot Required'}])
  The nodes that the report shows as still needing a reboot.


  lnn (, int, )
    The logical node number.


  name (, str, )
    The node name.


  profile (, str, )
    The profile the node status belongs to.


  status (, str, )
    The node status in the report.




reports (always, dict, {'profiles': [{'applied': True, 'cluster_wide': {}, 'name': 'root-lockdown', 'nodes': [], 'status': 'Applied'}], 'status': 'Applied'})
  The latest hardening report, with cluster-wide and per-node rule results for each profile. :literal:`null` when no report exists or the Hardening license is not installed.




reports_message (always, str, Hardening license is not installed)
  Why :emphasis:`reports` is :literal:`null`, otherwise :literal:`null`.




state (always, str, Available)
  The hardening service state, :literal:`Available`, :literal:`Unavailable` or :literal:`Running`.





Status
------





Authors
~~~~~~~

- Sankaranarayanan RM (@sankaranarayanan-rm)
