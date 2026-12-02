.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _mpa_dell_approval_module:


mpa_dell_approval -- Upload Dell approval artifacts for Multi-Party Authorization on PowerScale
===============================================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Upload a Dell-issued trust anchor certificate to a PowerScale cluster.

Upload a Dell-signed approval for a pending Multi-Party Authorization (MPA) request.

The files are read on the Ansible controller. Their content and paths are never logged or returned.

This module requires OneFS 9.14 or later.


Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  trust_anchor_path (optional, path, None)
    Path on the Ansible controller to the Dell root CA certificate file.

    The file is sent Base64 encoded as a :literal:`Digital_Sign` trust anchor and must be at most 8192 characters once encoded.


  trust_anchor_name (optional, str, None)
    Name of the trust anchor on the cluster.

    When a trust anchor with this name is already uploaded, the module does not upload it again unless :emphasis:`force` is :literal:`true`.

    Without a name, the module cannot detect a repeat upload.


  force (optional, bool, False)
    Upload the trust anchor even if one with the same name exists.


  signed_approval_path (optional, path, None)
    Path on the Ansible controller to the Dell-signed approval file.

    The file must be JSON with :literal:`signed_payload` and :literal:`signature`, where :literal:`signature` holds :literal:`digest` and :literal:`cert_chain`.

    Requires :emphasis:`request\_id`.


  request_id (optional, str, None)
    ID of the pending MPA request the signed approval is for.

    Required with :emphasis:`signed\_approval\_path`.


  mpa_wait_for_approval (optional, bool, False)
    With MPA enabled, uploading a trust anchor is itself a privileged action. When :literal:`true`, wait until its MPA request is approved and then retry the upload once.

    When :literal:`false`, the module fails with the MPA request ID.


  mpa_wait_timeout (optional, int, 600)
    Seconds to wait for MPA approval of the trust-anchor upload.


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
   - The :emphasis:`check\_mode` is supported. Check mode reads the files and the cluster state but uploads nothing.
   - Uploading a trust anchor needs the :literal:`ISI_PRIV_MPA_SETTINGS_GLOBAL` privilege, and uploading a signed approval needs :literal:`ISI_PRIV_SIGNED_APPROVAL_UPLOAD`.
   - A signed approval is uploaded only for a pending request. For an approved or completed request the module reports :literal:`changed=false`.
   - An approval that fails signature verification leaves the request pending.
   - This module does not approve or reject on-premises MPA requests and takes no one-time codes.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Upload the Dell root CA as an MPA trust anchor
      dellemc.powerscale.mpa_dell_approval:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        trust_anchor_path: "/secure/dell_root_ca.pem"
        trust_anchor_name: "dell-root-ca"
    
    - name: Upload the Dell-signed approval for a pending MPA request
      dellemc.powerscale.mpa_dell_approval:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"
        verify_ssl: "{{ verify_ssl }}"
        signed_approval_path: "/secure/signed_approval.json"
        request_id: "{{request_id}}"



Return Values
-------------

changed (always, bool, false)
  Whether anything was uploaded, or would be in check mode.




signed_approval (when :emphasis:`signed\_approval\_path` is set, dict, {'request_id': 'paareq43d57a6172a16de8', 'status': 'approved', 'uploaded': True})
  The result of the signed-approval upload.


  request_id (, str, )
    The MPA request ID.


  status (, str, )
    The request status after the upload.


  uploaded (, bool, )
    Whether the signed approval was uploaded, or would be in check mode.




trust_anchor (when :emphasis:`trust\_anchor\_path` is set, dict, {'name': 'dell-root-ca', 'serial_number': '1A2B3C', 'uploaded': True})
  The result of the trust-anchor upload.


  name (, str, )
    The trust anchor name, if given.


  serial_number (, str, )
    The serial number on the cluster, when known.


  uploaded (, bool, )
    Whether the trust anchor was uploaded, or would be in check mode.





Status
------





Authors
~~~~~~~

- Sankaranarayanan RM (@sankaranarayanan-rm)
