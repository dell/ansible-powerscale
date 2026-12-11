.. Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
================================
Dellemc.Powerscale Release Notes
================================

.. contents:: Topics

v3.12.0
======

Release Summary
---------------

| Release Date: 2026-12-14
| >- This release adds Multi-Party Authorization (MPA) and security hardening modules, syslog configuration, job type management, extends cluster_services with 5 additional services, and extends check/diff mode support to 34 modules.

Minor Changes
-------------

- Added Multi-Party Authorization (MPA) management modules to enable, configure, and manage MPA for privileged actions requiring dual approval.
- Added security hardening modules to apply security profiles, generate compliance reports, and manage Root Lockdown Mode.
- Added cluster reboot module to support rolling reboots with Root Lockdown Mode.
- Added job type management module to configure persistent job type settings including schedule, priority, impact policy, and alert/report history.
- Added syslog server and syslog rule modules to manage centralized logging configuration.
- Extended cluster_services module to manage 5 additional services (NDMP, SNMP, FTP, SyncIQ, Apache2) and added CLI-only service options with named error handling.
- Extended check mode and diff mode support to 34 modules for preview and verification of changes.
- Added MPA wait options to snapshot and snapshotschedule modules for privileged delete operations.
- Added shared check_diff_utils module for consistent diff output across modules.

Bug Fixes
---------

- Fixed MPA handler to detect OneFS pending-approval message format correctly.
- Fixed check mode safety issues in group and nfs_alias modules.
- Fixed comparison issues in nfs_default_settings and storagepooltier modules.
- Fixed hardening prerequisite checks to include compadmin shell and group-based role membership.
- Fixed SyncIQ reports to handle newer action values on OneFS 9.11+.
- Fixed user_mapping_rule duplicate creation when rule already exists.
- Fixed smartquota notification rules to support schedule parameter for ongoing conditions like 'violated' and 'expired'.

New Modules
-----------

- dellemc.powerscale.cluster_reboot - Reboot a node or the whole PowerScale cluster
- dellemc.powerscale.hardening - Manage security hardening profiles on PowerScale
- dellemc.powerscale.hardening_info - Get security hardening information on PowerScale
- dellemc.powerscale.hardening_report - Create a security hardening report on PowerScale
- dellemc.powerscale.job_type - Manage persistent job type settings on PowerScale
- dellemc.powerscale.mpa - Manage Multi-Party Authorization on PowerScale
- dellemc.powerscale.mpa_approver_info - Get Multi-Party Authorization approver information on PowerScale
- dellemc.powerscale.mpa_dell_approval - Upload Dell approval artifacts for Multi-Party Authorization on PowerScale
- dellemc.powerscale.mpa_privilege_action_info - Get Multi-Party Authorization privileged action information on PowerScale
- dellemc.powerscale.mpa_request - Manage Multi-Party Authorization requests on PowerScale
- dellemc.powerscale.mpa_request_info - Get Multi-Party Authorization request information on PowerScale
- dellemc.powerscale.syslog_server - Manage syslog servers on PowerScale
- dellemc.powerscale.syslog_server_info - Get syslog server details on PowerScale
- dellemc.powerscale.syslog_rule - Manage syslog rules on PowerScale
- dellemc.powerscale.syslog_rule_info - Get syslog rule details on PowerScale

v3.11.0
======

Release Summary
---------------

| Release Date: 2026-09-30
| >- This release adds event alert suppression, expands filesystem, identity, and Smart Quota management, and adds support for PowerScale OneFS 9.15.

Minor Changes
-------------

- Added support for PowerScale OneFS 9.15.
- Added multi-ACE filesystem ACL management with declarative whole-ACL replacement.
- Added cross-provider user membership, nested group membership, and well-known SID management to the Group module.
- Added per-quota notification rule management with check mode and diff mode support to the Smart Quota module.
- Added password expiration policy and account expiry management to the User module.
- Added group search base, provider domain, and authentication mode settings to the LDAP module.
- Updated the Python SDK dependency to isilon-sdk 0.7.0 and set the minimum packaging version to 21.0.
- Updated minimum supported ansible-core version to 2.16.0 for compatibility with Ansible Automation Platform 2.4 lifecycle and Python 3.12.

Bug Fixes
---------

- Fixed Smart Quota deletion to remain idempotent when the target path does not exist.
- Fixed Smart Quota notification rules to support the `schedule` parameter for `violated` and `expired` conditions, which is required by the PowerScale API. Added `schedule` as a mutually exclusive alternative to `holdoff` for ongoing notification conditions.

New Modules
-----------

- dellemc.powerscale.event_alert_suppression - Manage event alert suppression on a PowerScale Storage System.

v3.10.0
======

Release Summary
---------------

| Release Date: 2026-06-22
| >- This release adds new modules for Job Management, S3 settings, and Cluster Services.

New Modules
-----------

- Added Job Management modules for PowerScale job operations
- Added S3 Global Settings module for managing S3 global configurations
- Added S3 Key module for managing S3 keys
- Added S3 Zone Settings module for managing S3 zone-specific configurations
- Added Cluster Services module for PowerScale service management

Minor Changes
-------------

- Enhanced S3 capabilities with granular zone and global settings
- Added comprehensive job management and monitoring features

v3.9.1
======

Release Summary
---------------

| Release Date: 2026-03-17
| >- This release brings several bug fixes and minor changes to the PowerScale Ansible Modules.

Minor Changes
-------------

- Added support for PowerScale 9.13.
- Added support for target_compare_initial_sync parameter in SyncIQ policy module to enable data comparison during initial sync.

Bug Fixes
---------

- Fix typo in sdk call in subnet.py

v3.9.0
======

Release Summary
---------------

| Release Date: 2025-06-27
| >- This release brings several bug fixes and minor changes to the PowerScale Ansible Modules.

Minor Changes
-------------

- Adapt to muliple PowerScale versions for Alert Settings modules.
- Adapt to muliple PowerScale versions for Info modules.
- Add `+` as a permission option for Role module.
- Avoid adding duplicated trustee for File System module.
- Performs operator validation for all updates of User Mapping Rule module.
- Support to manage RDMA for NFS Global Settings module on Powerscale 9.8 or later.

Bug Fixes
---------

- Fix defect for Support Assist module about gateway checking.

v3.8.1
======

Bug Fixes
---------

- GitHub defect fixes for filesystem module. (Issues # 38, # 121 and # 174)

v3.8.0
======

Bug Fixes
---------

- GitHub defect fixes networkpool module for unauthorized error (issue 133), smb share module return error (issue 138) and filesystem modules cannot delete non empty folders and returns invalid error message (issue 148)
- Internal defect fixes for the modules settings, snapshot, group, nfs, smb, smb_global_settings, alert_rule, filesystem, nfs_alias, synciqpolicy, ads and info.

v3.7.0
======

Minor Changes
-------------

- Added check and diff mode support for synciqpolicy module.

Bug Fixes
---------

- Fixed bugs for synciqpolicy module. (Issues 44 and 130)

v3.6.0
======

Minor Changes
-------------

- Added diff mode support for NFS module.
- Fixed failure of listing support_assist details in info module for oneFS version 9.4.0 and below.

v3.5.0
======

Minor Changes
-------------

- Added fix for making the ACL trustee zone-aware for filesystem module.
- Added support to make listing of SMB open files cluster aware.

v3.4.0
======

Minor Changes
-------------

- ADS module has been enhanced to support the additional parameters.
- Added support to list all the paginated data for the users in Info module.
- NFS module is enhanced to remove masked paths in response and also added declarative approach of managing clients.

v3.3.0
======

Minor Changes
-------------

- Added fix for firewall policy issue for network pool operations.
- Added support for listing writable snapshots in Info module.

New Modules
-----------

- dellemc.powerscale.alert_channel - Manage alert channel on a PowerScale Storage System.
- dellemc.powerscale.alert_rule - Manage alert rule on a PowerScale Storage System.
- dellemc.powerscale.writable_snapshots - Manage writable snapshots on PowerScale Storage System.

v3.2.0
======

Minor Changes
-------------

- Added support for check mode and diff mode in network pool module.
- Added support for check mode in Filesystem, NFS and Smart Quota modules.
- Added support for listing filesystems, smart quotas, alert_settings, alert_rules, alert_categories, event_groups and alert_channels in Info module.
- Added support for query parameters and filters in Info module.

New Modules
-----------

- dellemc.powerscale.alert_settings - Manage alert settings on a PowerScale Storage System.

v3.1.0
======

Minor Changes
-------------

- Added support for OneFS 9.8 Lonestar release.
- Added support for running as root, along with other boolean flags such as allow_delete_readonly, allow_execute_always, and inheritable_path_acl in SMB module.

New Modules
-----------

- dellemc.powerscale.roles - Manage auth roles on a PowerScale Storage System.
- dellemc.powerscale.support_assist - Manage support assist settings on a PowerScale Storage System.

v3.0.0
======

Minor Changes
-------------

- Added support for OneFS 9.7 Key West release.

v2.5.0
======

Minor Changes
-------------

- Added support for listing server certificates in Info module.

New Modules
-----------

- dellemc.powerscale.server_certificate - Manage server certificates on a PowerScale Storage System.

v2.4.1
======

Minor Changes
-------------

- Document link fixes in README.

v2.4.0
======

Minor Changes
-------------

- Added support for getting and modifying cluster owner information and cluster identity information through settings module.
- Added support for listing SMB global settings, detailed network interfaces, NTP servers, email settings, cluster identity, cluster owner and SNMP settings through info module.
- Added support for removing the static route for IP address pool through network pool module.

New Modules
-----------

- dellemc.powerscale.smb_global_settings - Manage SMB global settings on a PowerScale Storage System.
- dellemc.powerscale.snmp_settings - Manage SNMP settings on a PowerScale Storage System.

v2.3.0
======

Minor Changes
-------------

- Added support for listing SynciqGlobalSettings and S3 buckets in Info module.
- Added support for manually running a SyncIQ policy.

New Modules
-----------

- dellemc.powerscale.synciq_global_settings - Manage SyncIQ global settings on a PowerScale Storage System.
- dellemc.powerscale.synciqcertificate - Manage SyncIQ target cluster certificate on a PowerScale Storage System.

v2.2.0
======

Minor Changes
-------------

- Added support for listing NFS default settings, NFS global settings and NFS zone settings in Info module.
- Added support for specifying the users and groups to which non-root and root clients are mapped in nfs module.

New Modules
-----------

- dellemc.powerscale.nfs_default_settings - Get details and modify NFS default settings.
- dellemc.powerscale.nfs_global_settings - Get details and modify NFS global settings.
- dellemc.powerscale.nfs_zone_settings - Get details and modify NFS zone settings.

v2.1.0
======

Minor Changes
-------------

- Added support for SmartConnect zone alaises(DNS names) in network pool module.
- Added support for deleting an access zone and reordering the authentication providers in access zone module.
- Added support for service principal names(SPN) in AD module.

New Modules
-----------

- dellemc.powerscale.s3_bucket - Create, modify, get details and delete an S3 bucket.

v2.0.0
======

Minor Changes
-------------

- Added support for PowerScale OneFS 9.5 Islander release.
- Added support for everyone user in filesystem module.
- Added support for ignoring unresolvable hosts for NFS Export.
- Added support for listing LDAP auth providers and user mapping rules in Info module.
- For the execution of the PowerScale Ansible modules, python library "isilon-sdk" needs to be installed.

New Modules
-----------

- dellemc.powerscale.user_mapping_rule - Create, modify, get details, and delete a user mapping rule.

v1.9.0
======

Minor Changes
-------------

- Added support to create a group using group_id.
- Added support to create a user using user_id.
- Added support to list SMB open files through Info module.
- Added support to update the password of the user.
- Enabled the path parameter of Smart Quota module to be consistent with other modules.

New Modules
-----------

- dellemc.powerscale.smb_file - Find and close SMB open files on a PowerScale Storage system.

v1.8.0
======

Minor Changes
-------------

- Added support for security flavors while creating and modifying NFS export.

v1.7.0
======

Minor Changes
-------------

- Access Zone, SMB, SmartQuota, User and Group module is enhanced to support NIS authentication provider.
- Info module is enhanced to support listing of NFS aliases.
- Support to create and modify additional parameters of an SMB share in SMB module.
- SyncIQ Policy module is enhanced to support accelerated_failback and restrict_target_network of a policy.

New Modules
-----------

- dellemc.powerscale.nfs_alias - Manage NFS aliases on a PowerScale Storage System

v1.6.0
======

Minor Changes
-------------

- Added execution environment manifest file to support building an execution environment with ansible-builder.
- Added files required for Ansible execution environment.
- Check mode is supported for Info, Filepool Policy and Storagepool Tier modules.
- Filesystem module is enhanced to support ACL and container parameter.
- Info module is enhanced to support NodePools and Storagepool Tiers Subsets.
- SmartQuota module is enhanced to support container parameter.

New Modules
-----------

- dellemc.powerscale.filepoolpolicy - Manages file pool policy on PowerScale
- dellemc.powerscale.storagepooltier - Manages storage pool tier on PowerScale

v1.5.0
======

Minor Changes
-------------

- ADS module is enhanced to support machine_account and organizational_unit parameters while creating ADS provider.
- Added rotating file handler for log files.
- Removal of dellemc_powerscale prefix from all the modules name.
- SmartQuota module is enhanced to support float values for Quota Parameters.
- Support for recursive force deletion of filesystem directories.

New Modules
-----------

- dellemc.powerscale.networksettings - Manages Network Settings on PowerScale Storage System
- dellemc.powerscale.smartpoolsettings - Manages Smartpool Settings on PowerScale Storage System

v1.4.0
======

Minor Changes
-------------

- Access zone module is enhanced to support creation of an access zone.
- Gather facts module is enhanced to list network groupnets, network subnets, network pools, network rules and network interfaces.
- Support to retrieve and modify email settings in Settings module.
- Support to retrieve, add and remove NTP servers in Settings module.

New Modules
-----------

- dellemc.powerscale.groupnet - Manages groupnet configuration on PowerScale
- dellemc.powerscale.networkpool - Manages Network Pools on PowerScale Storage System
- dellemc.powerscale.networkrule - Manages Network provisioning rules for PowerScale Storage System
- dellemc.powerscale.settings - Manages general settings for PowerScale storage system
- dellemc.powerscale.subnet - Manages subnet configuration on PowerScale

v1.3.0
======

Minor Changes
-------------

- Added dual licensing.
- Gather facts module is enhanced to list SyncIQ policies, SyncIQ Performance rules, SyncIQ reports, SyncIQ target reports, SyncIQ target cluster certificates.

New Modules
-----------

- dellemc.powerscale.synciqjob - Manage SyncIQ jobs on PowerScale
- dellemc.powerscale.synciqpolicy - Manage SyncIQ policies on PowerScale
- dellemc.powerscale.synciqreports - Provides the SyncIQ reports for PowerScale Storage System
- dellemc.powerscale.synciqrules - Manage SyncIQ performance rules on PowerScale Storage System.
- dellemc.powerscale.synciqtargetreports - Provides SyncIQ target reports on PowerScale Storage System

v1.2.0
======

Minor Changes
-------------

- Filesystem module is enhanced to support additional quota parameters.
- Gather facts module is enhanced to list Nodes, NFS Exports, SMB shares and Active clients.
- Map or unmap authentication providers to/from an access zone.
- Rebranded Isilon to PowerScale.
- SmartQuota module is enhanced to support CRUD operations, for default-user and default-group quotas.
- Support extended for OneFS version 9.1.0.

New Modules
-----------

- dellemc.powerscale.ads - Manages the ADS authentication provider on PowerScale
- dellemc.powerscale.ldap - Manage LDAP authentication provider on PowerScale
- dellemc.powerscale.node - Get node info of PowerScale Storage System.

v1.1.0
======

New Modules
-----------

- dellemc.powerscale.smartquota - Manage Smart Quotas on PowerScale

v1.0.0
======

New Modules
-----------

- dellemc.powerscale.accesszone - Manages access zones on PowerScale
- dellemc.powerscale.filesystem - Manage Filesystems on PowerScale
- dellemc.powerscale.group - Manage Groups on the PowerScale Storage System
- dellemc.powerscale.info - Gathering information about PowerScale Storage
- dellemc.powerscale.nfs - Manage NFS exports on a PowerScale Storage System
- dellemc.powerscale.smb - Manage SMB shares on PowerScale Storage System. You can perform these operations
- dellemc.powerscale.snapshot - Manage snapshots on PowerScale
- dellemc.powerscale.snapshotschedule - Manage snapshot schedules on PowerScale
- dellemc.powerscale.user - Manage users on the PowerScale Storage System
