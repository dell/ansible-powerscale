.. _cluster_services_module:


cluster_services -- Manage cluster services on a PowerScale Storage System
==========================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Managing cluster services on a PowerScale system includes enabling or disabling the NFS, SMB, S3, HDFS, Antivirus, NDMP, SNMP, FTP, SyncIQ and Apache2 (HTTP) services, and retrieving the current status of all 15 cluster services.

When no service parameters are provided, the module retrieves the current state of all services (facts gathering).

Five services (isi\_esrs\_d, isi\_ph\_rpcd, isi\_slow\_op\_monitor\_d, isi\_supportassist and auditd) cannot be managed through the PowerScale API. Facts gathering reports them as :literal:`not\_manageable\_via\_api`\ , and requesting a change to any of them fails.



Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system.
- Ansible\-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  nfs_service (optional, bool, None)
    Specifies if the NFS service should be enabled or disabled.

    When set to :literal:`true`\ , the NFS service is enabled.

    When set to :literal:`false`\ , the NFS service is disabled.


  smb_service (optional, bool, None)
    Specifies if the SMB service should be enabled or disabled.

    When set to :literal:`true`\ , the SMB service is enabled.

    When set to :literal:`false`\ , the SMB service is disabled.


  s3_service (optional, bool, None)
    Specifies if the S3 service should be enabled or disabled.

    When set to :literal:`true`\ , the S3 service is enabled.

    When set to :literal:`false`\ , the S3 service is disabled.


  hdfs_service (optional, bool, None)
    Specifies if the HDFS service should be enabled or disabled.

    When set to :literal:`true`\ , the HDFS service is enabled.

    When set to :literal:`false`\ , the HDFS service is disabled.


  antivirus_service (optional, bool, None)
    Specifies if the Antivirus service should be enabled or disabled.

    When set to :literal:`true`\ , the Antivirus service is enabled.

    When set to :literal:`false`\ , the Antivirus service is disabled.


  ndmpd_service (optional, bool, None)
    Specifies if the NDMP service should be enabled or disabled.

    When set to :literal:`true`\ , the NDMP service is enabled.

    When set to :literal:`false`\ , the NDMP service is disabled.


  snmp_service (optional, bool, None)
    Specifies if the SNMP service should be enabled or disabled.

    When set to :literal:`true`\ , the SNMP service is enabled.

    When set to :literal:`false`\ , the SNMP service is disabled.

    Enabling SNMP requires at least one SNMP protocol version (v1/v2c or v3) to be enabled on the cluster; otherwise the PowerScale API rejects the request.


  vsftpd_service (optional, bool, None)
    Specifies if the FTP service should be enabled or disabled.

    When set to :literal:`true`\ , the FTP service is enabled.

    When set to :literal:`false`\ , the FTP service is disabled.


  isi_migrate_service (optional, bool, None)
    Specifies if the SyncIQ service should be enabled or disabled.

    When set to :literal:`true`\ , the SyncIQ service is set to :literal:`on`\ .

    When set to :literal:`false`\ , the SyncIQ service is set to :literal:`off`\ .

    Only starts or stops the service; SyncIQ policies are not managed.

    Changing the service requires a SyncIQ license on the cluster.

    A :literal:`paused` SyncIQ service is reported as :literal:`false`\ . Setting :literal:`true` on a paused service resumes it.


  apache2_service (optional, bool, None)
    Specifies if the Apache2 (HTTP) service should be enabled or disabled.

    Controls HTTP and HTTPS file sharing on ports 80, 443, 8082 and 8443.

    Disabling it does not affect the PowerScale API or web interface on port 8080, so the module can re\-enable it with :emphasis:`apache2\_service=true`\ .


  isi_esrs_d_service (optional, bool, None)
    The isi\_esrs\_d service is CLI\-only and cannot be managed through the PowerScale API.

    Setting this option to any value makes the task fail with an error naming the service.


  isi_ph_rpcd_service (optional, bool, None)
    The isi\_ph\_rpcd service is CLI\-only and cannot be managed through the PowerScale API.

    Setting this option to any value makes the task fail with an error naming the service.


  isi_slow_op_monitor_d_service (optional, bool, None)
    The isi\_slow\_op\_monitor\_d service is CLI\-only and cannot be managed through the PowerScale API.

    Setting this option to any value makes the task fail with an error naming the service.


  isi_supportassist_service (optional, bool, None)
    The isi\_supportassist service is CLI\-only and cannot be managed through the PowerScale API.

    Setting this option to any value makes the task fail with an error naming the service.


  auditd_service (optional, bool, None)
    The auditd daemon cannot be managed through the PowerScale API. The API toggles auditing configuration, not the daemon.

    Setting this option to any value makes the task fail with an error naming the service.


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
   - The :emphasis:`diff\_mode` is supported.
   - When a task requests both manageable and unsupported services, the changes to the manageable services are applied first, then the task fails with one message listing every unsupported service.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Get the state of all 15 cluster services (facts gathering)
      dellemc.powerscale.cluster_services:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"  # example
        verify_ssl: "{{ verify_ssl }}"

    - name: Enable NDMP service
      dellemc.powerscale.cluster_services:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"  # example
        verify_ssl: "{{ verify_ssl }}"
        ndmpd_service: true

    - name: Enable NFS, SNMP and FTP services, disable SMB service
      dellemc.powerscale.cluster_services:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"  # example
        verify_ssl: "{{ verify_ssl }}"
        nfs_service: true
        snmp_service: true
        vsftpd_service: true
        smb_service: false

    - name: Disable Apache2 (HTTP/HTTPS file sharing on ports 80, 443, 8082, 8443; the API on 8080 stays up)
      dellemc.powerscale.cluster_services:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"  # example
        verify_ssl: "{{ verify_ssl }}"
        apache2_service: false

    - name: Disable SyncIQ service (policies are not changed)
      dellemc.powerscale.cluster_services:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"  # example
        verify_ssl: "{{ verify_ssl }}"
        isi_migrate_service: false

    - name: Enable NDMP and request a CLI-only service (NDMP is applied, then the task fails)
      dellemc.powerscale.cluster_services:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"  # example
        verify_ssl: "{{ verify_ssl }}"
        ndmpd_service: true
        isi_ph_rpcd_service: true
      ignore_errors: true

    - name: Preview enabling SNMP in check mode with diff
      dellemc.powerscale.cluster_services:
        onefs_host: "{{ onefs_host }}"
        port_no: "{{ port_no }}"
        api_user: "{{ api_user }}"
        api_password: "{{ api_password }}"  # example
        verify_ssl: "{{ verify_ssl }}"
        snmp_service: true
      check_mode: true
      diff: true



Return Values
-------------

changed (always, bool, false)
  A boolean indicating if the task had to make changes.


cluster_services_details (always, dict, {'nfs_service': True, 'smb_service': True, 's3_service': False, 'hdfs_service': False, 'antivirus_service': True, 'ndmpd_service': False, 'snmp_service': False, 'vsftpd_service': False, 'isi_migrate_service': True, 'apache2_service': True, 'isi_esrs_d_service': 'not_manageable_via_api', 'isi_ph_rpcd_service': 'not_manageable_via_api', 'isi_slow_op_monitor_d_service': 'not_manageable_via_api', 'isi_supportassist_service': 'not_manageable_via_api', 'auditd_service': 'not_manageable_via_api'})
  The cluster services details.

  When no manageable service is requested, all 15 services are returned. Otherwise only the requested manageable services are returned, with their state after the change.


  nfs_service (, bool, )
    Whether the NFS service is enabled.


  smb_service (, bool, )
    Whether the SMB service is enabled.


  s3_service (, bool, )
    Whether the S3 service is enabled.


  hdfs_service (, bool, )
    Whether the HDFS service is enabled.


  antivirus_service (, bool, )
    Whether the Antivirus service is enabled.


  ndmpd_service (, bool, )
    Whether the NDMP service is enabled.


  snmp_service (, bool, )
    Whether the SNMP service is enabled.


  vsftpd_service (, bool, )
    Whether the FTP service is enabled.


  isi_migrate_service (, bool, )
    Whether the SyncIQ service is on. A paused service is :literal:`false`\ .


  apache2_service (, bool, )
    Whether the Apache2 (HTTP) service is enabled.


  isi_esrs_d_service (, str, )
    Always :literal:`not\_manageable\_via\_api`\ ; returned when no manageable service is requested.


  isi_ph_rpcd_service (, str, )
    Always :literal:`not\_manageable\_via\_api`\ ; returned when no manageable service is requested.


  isi_slow_op_monitor_d_service (, str, )
    Always :literal:`not\_manageable\_via\_api`\ ; returned when no manageable service is requested.


  isi_supportassist_service (, str, )
    Always :literal:`not\_manageable\_via\_api`\ ; returned when no manageable service is requested.


  auditd_service (, str, )
    Always :literal:`not\_manageable\_via\_api`\ ; returned when no manageable service is requested.






Status
------





Authors
~~~~~~~

- Saksham Nautiyal (@Saksham-Nautiyal) <ansible.team@dell.com>

