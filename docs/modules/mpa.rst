.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _mpa_module:


mpa -- Manage Multi-Party Authorization on PowerScale
=====================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Enable Multi-Party Authorization (MPA) on a PowerScale cluster.

Enabling MPA cannot be undone. OneFS does not allow MPA to be disabled once it is enabled, and the module fails when disabling is requested.

The module fails, and makes no change, when fewer than two approvers are registered, or when the cluster refuses because it is in Compliance Mode.

This module requires OneFS 9.14 or later.


Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  mpa_enabled (True, bool, None)
    Whether MPA is enabled.

    Only :literal:`true` is accepted. A request for :literal:`false` fails, because MPA cannot be disabled once enabled.


  confirm_irreversible (optional, bool, False)
    Confirms that you understand enabling MPA is irreversible.

    Required when the module has to enable MPA. It is not needed when MPA is already enabled.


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
   - Retention periods for MPA requests are not configurable with this module.
   - The module does not register approvers or approve requests.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Enable MPA (cannot be undone)
      dellemc.powerscale.mpa:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        mpa_enabled: true
        confirm_irreversible: true
    
    - name: Preview enabling MPA in check mode
      dellemc.powerscale.mpa:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        mpa_enabled: true
        confirm_irreversible: true
      check_mode: true



Return Values
-------------

changed (always, bool, false)
  Whether or not the resource has changed.




mpa_settings (always, dict, {'last_update_time': 1700000000, 'mpa_enabled': True})
  The MPA global settings.


  last_update_time (, int, )
    Time of the last MPA state update, in Unix epoch seconds.


  mpa_enabled (, bool, )
    Whether MPA is enabled.





Status
------





Authors
~~~~~~~

- Sankaranarayanan RM (@sankaranarayanan-rm)
