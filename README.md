# Ansible Modules for Dell Technologies PowerScale

[![Contributor Covenant](https://img.shields.io/badge/Contributor%20Covenant-v2.0%20adopted-ff69b4.svg)](https://github.com/dell/ansible-powerscale/blob/main/docs/CODE_OF_CONDUCT.md)
[![License](https://img.shields.io/github/license/dell/ansible-powerscale)](https://github.com/dell/ansible-powerscale/blob/main/LICENSE)
[![Python version](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![Ansible version](https://img.shields.io/badge/ansible-2.16+-blue.svg)](https://pypi.org/project/ansible/)
[![isilon-sdk](https://img.shields.io/github/v/release/dell/python-powerscale?include_prereleases&label=isilon-sdk&style=flat-square)](https://github.com/Isilon/isilon_sdk_python)
[![GitHub release (latest by date including pre-releases)](https://img.shields.io/github/v/release/dell/ansible-powerscale?include_prereleases&label=latest&style=flat-square)](https://github.com/dell/ansible-powerscale/releases)
[![codecov](https://codecov.io/gh/dell/ansible-powerscale/branch/main/graph/badge.svg)](https://app.codecov.io/gh/dell/ansible-powerscale)

The Ansible Modules for Dell Technologies (Dell) PowerScale allow Data Center and IT administrators to use RedHat Ansible to automate and orchestrate the configuration and management of Dell PowerScale arrays.

The Ansible Modules for Dell PowerScale support the following features:
- Create user, groups, filesystem, NFS export, smart quotas, SMB share, snapshot and snapshot schedule of a filesystem.
- Modify user, groups, filesystem, access zone, NFS export, smart quotas, SMB share, snapshot and snapshot schedule of a filesystem.
- Delete user, groups, filesystem, NFS export, smart quotas, SMB share, snapshot and snapshot schedule of a filesystem.
- Get details of user, groups, node, filesystem, access zone, NFS export, smart quotas, SMB share, snapshot and snapshot schedule of a filesystem.
- Get details of SyncIQ policies, SyncIQ jobs, SyncIQ reports, SyncIQ target reports and SyncIQ performance rules of the cluster.
- Add, modify and remove Active Directory and LDAP to Authentication providers list.
- Map or unmap Active Directory and LDAP Authentication providers to Access zone.
- Create, modify and delete SyncIQ policy.
- Create job on SyncIQ policy and modify the state of SyncIQ Job.
- Create, modify and delete SyncIQ performance rule.
- Create, modify and delete Groupnet, Subnet, Network Pool and Network Rule.
- Get details of Groupnet, Subnet, Network Pool and Network Rule.
- Modify cluster email settings.
- Get cluster email settings and NTP Server details.
- Add and remove NTP Servers
- Create an access zone.
- Get network and smart pool settings.
- Modify network and smart pool settings.
- Get Filepool policy and Storagepool tiers.
- Create, delete Filepool policy and Storagepool tiers.
- Create, modify, get and delete NFS aliases.
- Get attributes and entities of the array.
- Find and close the SMB open files.
- Create, modify, get details and delete a user mapping rule.
- Create, modify, get details and delete an S3 bucket.
- Get details and modify NFS default settings.
- Get details and modify NFS global settings.
- Get details and modify NFS zone settings.
- Get details and modify SyncIQ global settings.
- Get details, modify, import, and delete SyncIQ certificates.
- Get details and modify SMB global settings.
- Get details and modify SNMP settings.
- Get details, import, modify, setting default and delete server certificates.
- Get details, create, modify, and delete auth roles.
- Get details, and modify support assist settings.
- Get details, create, modify, and delete Alert Channel.
- Get details, create, modify, and delete Alert Rule.
- Get details, create, and delete Writable Snapshots.
- Get details and modify alert settings.
- Get details and modify IPMI configuration settings.
- Use query parameters and filters for Info module.
- Configure advanced ACL permissions with multiple Access Control Entries (ACEs) per trustee, supporting differentiated inheritance flags for fine-grained directory and file access control.
- Manage cross-provider users, nested groups, and well-known SIDs as group members.
- Manage event alert suppression by suppressing, unsuppressing, and querying event IDs.
- Configure per-quota notification rules with check mode and diff mode support.
- Configure notification rule schedules for ongoing conditions (`violated`, `expired`) and holdoff for instant conditions (`exceeded`, `denied`).
- Manage password expiration policy and account expiry for local users.
- Configure LDAP group search bases, provider domains, and authentication modes.
- Enable Multi-Party Authorization (MPA), and get details of MPA approvers and MPA privileged actions.

The tasks can be executed by running simple playbooks written in yaml syntax.

## Table of contents

* [Code of conduct](https://github.com/dell/ansible-powerscale/blob/main/docs/CODE_OF_CONDUCT.md)
* [Maintainer guide](https://github.com/dell/ansible-powerscale/blob/main/docs/MAINTAINER_GUIDE.md)
* [Committer guide](https://github.com/dell/ansible-powerscale/blob/main/docs/COMMITTER_GUIDE.md)
* [Contributing guide](https://github.com/dell/ansible-powerscale/blob/main/docs/CONTRIBUTING.md)
* [Branching strategy](https://github.com/dell/ansible-powerscale/blob/main/docs/BRANCHING.md)
* [List of adopters](https://github.com/dell/ansible-powerscale/blob/main/docs/ADOPTERS.md)
* [Maintainers](https://github.com/dell/ansible-powerscale/blob/main/docs/MAINTAINERS.md)
* [Support](#support)
* [Security](https://github.com/dell/ansible-powerscale/blob/main/docs/SECURITY.md)
* [License](#license)
* [Supported platforms](#supported-platforms)
* [Prerequisites](#prerequisites)
* [List of Ansible modules for Dell PowerScale](#list-of-ansible-modules-for-dell-powerscale)
* [Installation and execution of Ansible modules for Dell PowerScale](#installation-and-execution-of-ansible-modules-for-dell-powerscale)
* [Release notes](#release-notes)
* [Maintanence](#maintanence)

## License
Ansible collection for PowerScale is released and licensed under the GPL-3.0 license. See [LICENSE](https://github.com/dell/ansible-powerscale/blob/main/LICENSE) for the full terms.

## Supported platforms
  * Dell PowerScale OneFS versions 9.12.x, 9.13.x, 9.15.x, and 9.16.x

## Prerequisites
This table provides information about the software prerequisites for the Ansible Modules for Dell PowerScale.

| **Ansible Modules** | **OneFS Version** | **Python version** | **Python SDK version** | **Ansible**              |
|---------------------|-----------------------|--------------------|----------------------------|--------------------------|
| v3.11.0 | 9.12.x <br> 9.13.x <br> 9.15.x <br> 9.16.x | 3.13 <br> 3.14 | 0.7.0 | 2.18 <br> 2.19 <br> 2.20 |
| v3.12.0 | 9.14 <br> 9.15 <br> 9.16 | 3.12+ | 0.7.0 | >=2.16.0 |

# List of Ansible modules for Dell PowerScale

### Identity & Access Management

* [User Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/user.rst)
* [Group Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/group.rst)
* [Active Directory Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/ads.rst)
* [LDAP Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/ldap.rst)
* [User Mapping Rule Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/user_mapping_rule.rst)
* [Roles](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/roles.rst)
* [MPA Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/mpa.rst)
* [MPA Approver Info Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/mpa_approver_info.rst)
* [MPA Dell Approval Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/mpa_dell_approval.rst)
* [MPA Privilege Action Info Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/mpa_privilege_action_info.rst)
* [MPA Request Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/mpa_request.rst)
* [MPA Request Info Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/mpa_request_info.rst)
* [Hardening Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/hardening.rst)
* [Hardening Info Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/hardening_info.rst)
* [Hardening Report Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/hardening_report.rst)
* [Cluster Reboot Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/cluster_reboot.rst)

### File System & Data Protection

* [File System Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/filesystem.rst)
* [Snapshot Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/snapshot.rst)
* [Snapshot Schedule Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/snapshotschedule.rst)
* [Smart Quota Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/smartquota.rst)

### Storage Management & Data Placement

* [Smart Pool Setting Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/smartpoolsettings.rst)
* [Storagepool Tier Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/storagepooltier.rst)
* [Filepool Policy Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/filepoolpolicy.rst)

### Protocol Services

* [NFS Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/nfs.rst)
* [NFS Alias Module](https://github.com/dell/ansible-powerscale/tree/main/docs/modules/nfs_alias.rst)
* [NFS Default Settings Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/nfs_default_settings.rst)
* [NFS Global Settings Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/nfs_global_settings.rst)
* [NFS Zone Settings Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/nfs_zone_settings.rst)
* [SMB Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/smb.rst)
* [SMB File Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/smb_file.rst)
* [SMB Global Settings Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/smb_global_settings.rst)
* [S3 Bucket Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/s3_bucket.rst)
* [S3 Global Settings Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/s3_global_settings.rst)
* [S3 Key Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/s3_key.rst)
* [S3 Zone Settings Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/s3_zone_settings.rst)

### Network Configuration

* [Groupnet Module](https://github.com/dell/ansible-powerscale/tree/main/docs/modules/groupnet.rst)
* [Subnet Module](https://github.com/dell/ansible-powerscale/tree/main/docs/modules/subnet.rst)
* [Network Pool Module](https://github.com/dell/ansible-powerscale/tree/main/docs/modules/networkpool.rst)
* [Network Rule Module](https://github.com/dell/ansible-powerscale/tree/main/docs/modules/networkrule.rst)
* [Network Setting Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/networksettings.rst)

### Access Zones & System Settings

* [Access Zone Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/accesszone.rst)
* [Settings Module](https://github.com/dell/ansible-powerscale/tree/main/docs/modules/settings.rst)
* [Cluster Services Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/cluster_services.rst)

### SyncIQ (Replication)

* [SyncIQ Policy Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/synciqpolicy.rst)
* [SyncIQ Jobs Module](https://github.com/dell/ansible-powerscale/tree/main/docs/modules/synciqjob.rst)
* [SyncIQ Performance Rules Module](https://github.com/dell/ansible-powerscale/tree/main/docs/modules/synciqrules.rst)
* [SyncIQ Reports Module](https://github.com/dell/ansible-powerscale/tree/main/docs/modules/synciqreports.rst)
* [SyncIQ Target Reports Module](https://github.com/dell/ansible-powerscale/tree/main/docs/modules/synciqtargetreports.rst)
* [SyncIQ Global Settings Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/synciq_global_settings.rst)
* [SyncIQ Certificate Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/synciqcertificate.rst)

### System Monitoring & Support
* [Node Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/node.rst)
* [SNMP Settings Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/snmp_settings.rst)
* [Server Certificate Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/server_certificate.rst)
* [Alert Settings](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/alert_settings.rst)
* [Alert Channel](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/alert_channel.rst)
* [Alert Rule](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/alert_rule.rst)
* [Event Alert Suppression](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/event_alert_suppression.rst)
* [Writable Snapshots](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/writable_snapshots.rst)
* [Support Assist](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/support_assist.rst)
* [IPMI Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/ipmi.rst)
* [Info Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/info.rst)
* [Syslog Server Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/syslog_server.rst)
* [Syslog Server Info Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/syslog_server_info.rst)
* [Syslog Rule Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/syslog_rule.rst)
* [Syslog Rule Info Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/syslog_rule_info.rst)

### Job Management

* [Job Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/job.rst)
* [Job Event Info Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/job_event_info.rst)
* [Job Info Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/job_info.rst)
* [Job Policy Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/job_policy.rst)
* [Job Report Info Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/job_report_info.rst)
* [Job Type Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/job_type.rst)
* [Job Type Info Module](https://github.com/dell/ansible-powerscale/blob/main/docs/modules/job_type_info.rst)


## Check Mode and Diff Mode Support

The `dellemc.powerscale` collection supports Ansible **Check Mode** (`--check`) and **Diff Mode** (`--diff`) across its management modules, allowing operators to preview infrastructure changes safely without mutating the cluster and inspect structured before/after state diffs.

### Behavior
- **Check Mode (`--check`)**: Simulates the playbook run without performing any modifying API requests against the PowerScale cluster. Accurately reports `changed: true` if an operation would alter the system, or `changed: false` if desired state is already satisfied.
- **Diff Mode (`--diff`)**: Returns structured `diff` data containing `before` and `after` dictionaries showing the exact parameters being created, modified, or removed.
- **Execution Mode Diff**: When run with `--diff` (without `--check`), changes are applied to the cluster and the structured before/after diff is returned in the module result.

### Secret and Sensitive Field Exclusion
In compliance with Ansible security best practices and Dell security policies:
- Sensitive parameters marked with `no_log: true` (e.g. `password`, `privacy_password`, `secret_key`, `old_secret_key`, `certificate_key_password`) are **never** included in diff outputs.
- Certificate and private key material paths (`certificate_path`, `certificate_key_path`) are excluded from diff output.

### Module Support Matrix (ER-74631)

| Module | Check Mode | Diff Mode | Notes |
|---|---|---|---|
| `accesszone` | Full | Full | Safe preview of access zone create, modify, delete |
| `alert_settings` | Full | Full | Maintenance mode, Celog, and alert settings |
| `cluster_services` | Full | Full | Enable/disable cluster protocol and data services |
| `filepoolpolicy` | Full | Full | File pool policy management |
| `filesystem` | Full | Full | Directory, ACL, owner, group, and quota diffs |
| `group` | Full | Full | Cross-provider membership, group create/delete |
| `groupnet` | Full | Full | DNS servers, search suffixes, and groupnet properties |
| `networkrule` | Full | Full | Network provisioning rules |
| `networksettings` | Full | Full | Cluster network settings |
| `nfs_alias` | Full | Full | NFS aliases |
| `nfs_default_settings` | Full | Full | Default NFS export and security settings |
| `nfs_global_settings` | Full | Full | Global NFS service configuration |
| `nfs_zone_settings` | Full | Full | Zone-specific NFS export settings |
| `role` | Full | Full | RBAC roles, privileges, and members |
| `s3_bucket` | Full | Full | S3 buckets and ACL policies |
| `s3_key` | Full | Full | Secret keys excluded from diff output |
| `server_certificate` | Partial | Full | Check mode partial for key-path updates |
| `settings` | Full | Full | NTP, email, cluster identity, and owner settings |
| `smartpoolsettings` | Full | Full | SmartPools storage pool settings |
| `smartquota` | Full | Full | Directory, user, group quotas and notifications |
| `smb` | Full | Full | SMB share properties and permissions |
| `smb_file` | Full | Full | SMB open files operations |
| `smb_global_settings` | Full | Full | Global SMB protocol settings |
| `snapshot` | Full | Full | Snapshot creation, retention, and deletion |
| `snapshotschedule` | Full | Full | Snapshot schedules |
| `snmp_settings` | Full | Full | SNMP settings; passwords excluded from diff |
| `storagepooltier` | Full | Full | Storage pool tier management |
| `subnet` | Full | Full | Subnet settings and gateway configurations |
| `synciq_global_settings` | Full | Full | SyncIQ global replication settings |
| `synciqcertificate` | Full | Full | SyncIQ certificates; key paths excluded |
| `synciqjob` | Full | Full | SyncIQ replication jobs |
| `synciqrules` | Full | Full | SyncIQ bandwidth and network performance rules |
| `user` | Full | Full | Users and roles; passwords excluded from diff |
| `user_mapping_rule` | Full | Full | User mapping rules |

## Installation and execution of Ansible modules for Dell PowerScale

* From [Galaxy](https://galaxy.ansible.com/dellemc/powerscale) or [Automation Hub](https://console.redhat.com/ansible/automation-hub/repo/published/dellemc/powerscale):
Install the latest Ansible collection from the Ansible Galaxy or Automation Hub
  ```
  ansible-galaxy collection install dellemc.powerscale
  ```

* To upgrade:
Update the `dellemc.powerscale` collection to the latest version available on [Galaxy](https://galaxy.ansible.com/dellemc/powerscale) and [Automation Hub](https://console.redhat.com/ansible/automation-hub/repo/published/dellemc/powerscale)
  ```
  ansible-galaxy collection install dellemc.powerscale --upgrade
  ```

* To install a specific version:
Install a specific version of the collection from the [Galaxy](https://galaxy.ansible.com/dellemc/powerscale) and [Automation Hub](https://console.redhat.com/ansible/automation-hub/repo/published/dellemc/powerscale)
  ```
  ansible-galaxy collection install dellemc.powerscale:==<version>
  ```

For detailed installation and execution steps, see the [installation guide](https://github.com/dell/ansible-powerscale/blob/main/docs/INSTALLATION.md).

## Release notes
For information about changes in each release, see the [CHANGELOG.rst](https://github.com/dell/ansible-powerscale/blob/main/CHANGELOG.rst).

## Support

The support is available through [GitHub Issues](https://github.com/dell/ansible-powerscale/issues) or at [Dell Community forum](https://www.dell.com/community/Automation/bd-p/Automation).

As Red Hat Ansible Certified Content, this collection is entitled to support through the Ansible Automation Platform (AAP) using the **Create issue** button on the top right corner. If a support case cannot be opened with Red Hat, and the collection was obtained from Ansible Galaxy or GitHub, you can seek community support through the [Ansible Forum](https://forum.ansible.com/).

## Maintenance

Ansible Modules for Dell Technologies PowerScale deprecation cycle is aligned with [Ansible](https://docs.ansible.com/ansible/latest/dev_guide/module_lifecycle.html).
