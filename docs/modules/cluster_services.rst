.. Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _cluster_services_module:


cluster_services
================

Manage cluster services on a PowerScale Storage System

.. versionadded:: 3.10.0

Managing cluster services on a PowerScale system includes enabling or disabling the NFS, SMB, S3, HDFS, Antivirus, NDMP, SNMP, FTP, SyncIQ and Apache2 (HTTP) services, and retrieving the current status of all 15 cluster services.
When no service parameters are provided, the module retrieves the current state of all services (facts gathering).
Five services (isi_esrs_d, isi_ph_rpcd, isi_slow_op_monitor_d, isi_supportassist and auditd) cannot be managed through the PowerScale API. Facts gathering reports them as C(not_manageable_via_api), and requesting a change to any of them fails.

Options
-------

nfs_service
-----------

Specifies if the NFS service should be enabled or disabled.
When set to C(true), the NFS service is enabled.
When set to C(false), the NFS service is disabled.

Type: bool

smb_service
-----------

Specifies if the SMB service should be enabled or disabled.
When set to C(true), the SMB service is enabled.
When set to C(false), the SMB service is disabled.

Type: bool

s3_service
----------

Specifies if the S3 service should be enabled or disabled.
When set to C(true), the S3 service is enabled.
When set to C(false), the S3 service is disabled.

Type: bool

hdfs_service
------------

Specifies if the HDFS service should be enabled or disabled.
When set to C(true), the HDFS service is enabled.
When set to C(false), the HDFS service is disabled.

Type: bool

antivirus_service
-----------------

Specifies if the Antivirus service should be enabled or disabled.
When set to C(true), the Antivirus service is enabled.
When set to C(false), the Antivirus service is disabled.

Type: bool

ndmpd_service
-------------

Specifies if the NDMP service should be enabled or disabled.
When set to C(true), the NDMP service is enabled.
When set to C(false), the NDMP service is disabled.

Type: bool

snmp_service
------------

Specifies if the SNMP service should be enabled or disabled.
When set to C(true), the SNMP service is enabled.
When set to C(false), the SNMP service is disabled.

Type: bool

vsftpd_service
--------------

Specifies if the FTP service should be enabled or disabled.
When set to C(true), the FTP service is enabled.
When set to C(false), the FTP service is disabled.

Type: bool

isi_migrate_service
-------------------

Specifies if the SyncIQ service should be enabled or disabled.
When set to C(true), the SyncIQ service is set to C(on).
When set to C(false), the SyncIQ service is set to C(off).
Only starts or stops the service; SyncIQ policies are not managed.
A C(paused) SyncIQ service is reported as C(false). Setting C(true) on a paused service resumes it.

Type: bool

apache2_service
---------------

Specifies if the Apache2 (HTTP) service should be enabled or disabled.
Controls HTTP and HTTPS file sharing on ports 80, 443, 8082 and 8443.
Disabling it does not affect the PowerScale API or web interface on port 8080, so the module can re-enable it with I(apache2_service=true).

Type: bool

isi_esrs_d_service
------------------

The isi_esrs_d service is CLI-only and cannot be managed through the PowerScale API.
Setting this option to any value makes the task fail with an error naming the service.

Type: bool

isi_ph_rpcd_service
-------------------

The isi_ph_rpcd service is CLI-only and cannot be managed through the PowerScale API.
Setting this option to any value makes the task fail with an error naming the service.

Type: bool

isi_slow_op_monitor_d_service
-----------------------------

The isi_slow_op_monitor_d service is CLI-only and cannot be managed through the PowerScale API.
Setting this option to any value makes the task fail with an error naming the service.

Type: bool

isi_supportassist_service
-------------------------

The isi_supportassist service is CLI-only and cannot be managed through the PowerScale API.
Setting this option to any value makes the task fail with an error naming the service.

Type: bool

auditd_service
--------------

The auditd daemon cannot be managed through the PowerScale API. The API toggles auditing configuration, not the daemon.
Setting this option to any value makes the task fail with an error naming the service.

Type: bool

Notes
-----

* The I(check_mode) is supported.
* The I(diff_mode) is supported.
* When a task requests both manageable and unsupported services, the changes to the manageable services are applied first, then the task fails with one message listing every unsupported service.

Examples
--------

.. code-block:: yaml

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

changed
-------

A
 
b
o
o
l
e
a
n
 
i
n
d
i
c
a
t
i
n
g
 
i
f
 
t
h
e
 
t
a
s
k
 
h
a
d
 
t
o
 
m
a
k
e
 
c
h
a
n
g
e
s
.

Returned: always
Type: bool
Sample: false

cluster_services_details
------------------------

The cluster services details.
When no manageable service is requested, all 15 services are returned. Otherwise only the requested manageable services are returned, with their state after the change.

Returned: always
Type: dict
Sample: {'nfs_service': True, 'smb_service': True, 's3_service': False, 'hdfs_service': False, 'antivirus_service': True, 'ndmpd_service': False, 'snmp_service': False, 'vsftpd_service': False, 'isi_migrate_service': True, 'apache2_service': True, 'isi_esrs_d_service': 'not_manageable_via_api', 'isi_ph_rpcd_service': 'not_manageable_via_api', 'isi_slow_op_monitor_d_service': 'not_manageable_via_api', 'isi_supportassist_service': 'not_manageable_via_api', 'auditd_service': 'not_manageable_via_api'}

Author
------

Saksham Nautiyal (@Saksham-Nautiyal) <ansible.team@dell.com>

