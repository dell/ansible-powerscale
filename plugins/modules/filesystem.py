#!/usr/bin/python
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2019-2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing filesystems on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: filesystem

version_added: '1.2.0'

short_description: Manage Filesystems on PowerScale

description:
- Managing Filesystems on PowerScale Storage System includes
  Create a new Filesystem,
  Delete a Filesystem,
  Get details of a filesystem,
  Modify a Filesystem (Quota, ACLs).

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Prashant Rakheja (@prashant-dell) <ansible.team@dell.com>
- Trisha Datta (@trisha-dell) <ansible.team@dell.com>
- Kritika Bhateja(@Kritika-Bhateja-03) <ansible.team.dell.com>)

options:
  path:
    description:
    - This is the directory path. It is the absolute path for System access zone
      and is relative if using a non-System access zone. For example, if your access
      zone is 'Ansible' and it has a base path '/ifs/ansible' and the path
      specified is '/user1', then the effective path would be
      '/ifs/ansible/user1'.
      If your access zone is System, and you have 'directory1' in the access
      zone, the path provided should be '/ifs/directory1'.
    required: true
    type: str
  access_zone:
    description:
    - The access zone. If no Access Zone is specified, the 'System' access
      zone would be taken by default.
    type: str
    default: 'System'
  owner:
    description:
    - The owner of the Filesystem.
    - This parameter is required when creating a Filesystem.
    - The following sub-options are supported for Owner.
      - I(name(str)),
      - I(provider_type(str)).
    - If you specify owner, then the corresponding name is mandatory.
    - The I(provider_type) is optional and it defaults to C(local).
    - The supported values for I(provider_type) are C(local), C(file),
      C(ldap) and C(ads).
    type: dict
  group:
    description:
    - The group of the Filesystem.
    - The following sub-options are supported for Group.
      - I(name(str)),
      - I(provider_type(str)).
    - If you specify  a group, then the corresponding name is mandatory.
    - The I(provider_type) is optional, it defaults to C(local).
    - The supported values for I(provider_type) are C(local), C(file),
      C(ldap) and C(ads).
    type: dict
  access_control:
    description:
    - The ACL value for the directory.
    - At the time of creation, users can either provide input
      such as C(private_read) , C(private) , C(public_read), C(public_read_write),
      C(public) or in C(POSIX) format (eg 0700).
    - Modification of ACL is only supported from C(POSIX) to C(POSIX) mode.
    - This field is mutually exclusive with I(access_control_rights).
    type: str
  access_control_rights:
    description:
    - Manage user rights and set ACL permissions for files and directories.
    - Accepts a single ACE dict (backward compatible) or a list of ACE dicts
      for multi-ACE operations.
    - When a single dict is provided, it is automatically wrapped into a
      single-element list internally.
    - "B(API Limitation): The OneFS REST API consolidates multiple ACEs for
      the same trustee with the same C(access_type) into a single ACE by
      unioning C(access_rights) and C(inherit_flags). This means you cannot
      maintain separate ACEs for the same trustee with the same access_type
      but different inheritance flags. To maintain separate ACEs, use
      different C(access_type) values (one C(allow) and one C(deny)) or
      different trustees."
    - Multiple ACEs across B(different) trustees are fully supported. A
      single C(allow) ACE and a single C(deny) ACE for the B(same) trustee
      are also supported as separate entries.
    - When managing multiple ACEs, use C(replace) as the
      I(access_control_rights_state) to perform a declarative whole-ACL
      replacement. The C(add) and C(remove) states operate on individual
      ACEs and may produce ambiguous results with multi-ACE configurations.
    type: raw
    suboptions:
      access_rights:
        description:
        - Provides the list of access rights that are defined for the directory.
        type: list
        elements: str
      access_type:
        description:
        - Allows or denies access to the directory based on the access rights set for
          the trustee.
        type: str
        required: true
        choices: ['allow', 'deny']
      inherit_flags:
        description:
        - Provides the inherit flags set for the directory.
        - C(object_inherit) - permissions propagate to files within the directory.
        - C(container_inherit) - permissions propagate to subdirectories.
        - C(inherit_only) - permissions apply only to child objects, not to the
          directory itself. Must be combined with C(object_inherit) or
          C(container_inherit).
        - C(no_prop_inherit) - permissions propagate only to immediate children,
          not to deeper descendants.
        - C(inherited_ace) - indicates the ACE was inherited from a parent directory
          (read-only; set by the system).
        type: list
        elements: str
        choices: ['object_inherit', 'container_inherit', 'inherit_only',
                  'no_prop_inherit', 'inherited_ace']
      trustee:
        description:
        - Provides the trustee (user or group) name and trustee I(provider_type).
        type: dict
        required: true
        suboptions:
          name:
            description:
            - Provides the trustee (user or group) name.
            type: str
            required: true
          type:
            description:
            - Provides the trustee type.
            type: str
            choices: ['user', 'group', 'wellknown']
            default: user
          provider_type:
            description:
            - The I(provider_type) is optional and it defaults to C(local).
            - The supported values for I(provider_type) are C(local), C(file), C(ldap) and C(ads).
            type: str
            default: local
  access_control_rights_state:
    description:
    - Specifies if the access rights are to be added, deleted, or replaced for the trustee.
    - It is required together with I(access_control_rights).
    - When set to C(replace), the module performs a whole-ACL replacement using the
      complete list of ACEs provided. This is the recommended mode for managing
      ACLs with multiple trustees or allow+deny ACEs for the same trustee.
    - The module performs post-write verification to confirm the API stored the
      desired state, ensuring accurate C(changed) reporting even when the API
      consolidates ACEs.
    type: str
    choices: ['add', 'remove', 'replace']
  recursive:
    description:
    - Creates intermediate folders recursively when set to C(true).
    type: bool
    default: true

  recursive_force_delete:
    description:
    - Deletes sub files and folders recursively when set to C(true) even if the filesystem is not empty.
    type: bool
    default: false

  quota:
    description:
    - The Smart Quota for the filesystem. Only directory Quotas are supported.
    - The following sub-options are supported for Quota.
    type: dict
    suboptions:
      include_snap_data:
        description:
        - Whether to include the snapshots in the quota or not.
        type: bool
        default: false
      include_data_protection_overhead:
        description:
        - Whether to include the data protection overheads
          in the quota or not.
        - If not passed during quota creation then quota will be created
          excluding the overheads.
        - This parameter is supported for SDK 8.1.1
        type: bool
      thresholds_on:
        description:
        - For SDK 9.1.0 the parameter I(include_overheads) is deprecated and
          I(thresholds_on) is used.
        type: str
        choices: [ 'app_logical_size', 'fs_logical_size', 'physical_size']
      advisory_limit_size:
        description:
        - The threshold value after which the advisory notification
          will be sent.
        type: int
      soft_limit_size:
        description:
        - Threshold value after which the soft limit exceeded notification
          will be sent and the I(soft_grace) period will start.
        - Write access will be restricted after the grace period expires.
        - Both I(soft_grace_period) and I(soft_limit_size) are required to modify
          soft threshold for the quota.
        type: int
      hard_limit_size:
        description:
        - Threshold value after which a hard limit exceeded
          notification will be sent.
        - Write access will be restricted after the hard limit is exceeded.
        type: int
      cap_unit:
        description:
        - Unit of storage for the hard, soft and advisory limits.
        - This parameter is required if any of the hard, soft or advisory
          limits is specified.
        type: str
        choices: ['GB', 'TB']
      container:
         description: If C(true), SMB shares using the quota directory see the quota thresholds as share size.
         type: bool
         default: false
      quota_state:
         description: Defines whether the quota should exist or not
         choices: [absent, present]
         type: str

  state:
    description:
    -  Defines whether the Filesystem should exist or not.
    -  A filesystem with NFS exports or SMB shares cannot be deleted.
    -  Any Quotas on the Filesystem need to be removed before deleting the
       filesystem.
    required: true
    choices: [absent, present]
    type: str

  list_snapshots:
    description:
    - If set to C(true), the filesystem's snapshots are returned.
    type: bool
    default: false

notes:
- While deleting a filesystem when recursive_force_delete is set as C(true) it
  deletes all sub files and folders recursively. This is C(true)
  even if the filesystem is not empty.
- Modification of I(inherit_flags) of filesystem ACL is
  successful only if I(access_rights) is also specified in
  the I(access_control_rights) dictionary.
- When configuring multiple ACEs for the same trustee, always use
  C(replace) as the I(access_control_rights_state). The C(add) and
  C(remove) states may fail with an ambiguous-match error when the
  existing ACL already contains multiple ACEs for the same trustee
  and access type.
- "Troubleshooting - Non-existent trustee: If the module fails with
  a trustee resolution error, verify that the trustee name exists in
  the specified provider (local, LDAP, or AD). Check the provider_type
  setting in the trustee dict matches the actual identity source."
- "Troubleshooting - ACL reset with empty list: Using C(replace) with
  an empty I(access_control_rights) list removes all custom ACEs from
  the directory. The directory retains its inherited ACEs and default
  owner/group permissions. This is the expected OneFS behavior."
- "Troubleshooting - Ambiguous ACE matching: When using the legacy
  C(add) or C(remove) states on a directory that already has multiple
  ACEs for the same trustee and access type, the module raises an error
  because it cannot determine which ACE to modify. Switch to C(replace)
  state with a complete list of desired ACEs to resolve this."
- "Migration from single-ACE to multi-ACE: Existing playbooks using
  I(access_control_rights) as a single dict continue to work unchanged.
  To adopt multi-ACE, change the parameter value from a dict to a list
  of dicts, and change I(access_control_rights_state) from C(add) to
  C(replace) for declarative whole-ACL management. See the migration
  example in the EXAMPLES section for a before/after comparison."
attributes:
  check_mode:
    description: Runs task to validate without performing action on the target machine.
    support: full
  diff_mode:
    description: Runs the task to report the changes made or to be made.
    support: full
'''

EXAMPLES = r'''
- name: Create Filesystem with Quota in given access zone
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    access_zone: "{{access_zone}}"
    owner:
      name: 'ansible_user'
      provider_type: 'ldap'
    group:
      name: 'ansible_group'
      provider_type: 'ldap'
      access_control: "{{access_control}}"
    quota:
      include_snap_data: false
      include_data_protection_overhead: false
      advisory_limit_size: 2
      soft_limit_size: 5
      hard_limit_size: 10
      cap_unit: "GB"
      quota_state: "present"
      container: true
      recursive: "{{recursive}}"
    state: "{{state_present}}"

- name: Create Filesystem in default (system) access zone, without Quota
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    owner:
    name: 'ansible_user'
    provider_type: 'ldap'
    state: "{{state_present}}"

- name: Get filesystem details
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    access_zone: "{{access_zone}}"
    path: "<path>"
    state: "{{state_present}}"

- name: Get filesystem details with snapshots
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    access_zone: "{{access_zone}}"
    path: "<path>"
    list_snapshots: "{{list_snapshots_true}}"
    state: "{{state_present}}"

- name: Modify Filesystem Hard Quota
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    access_zone: "{{access_zone}}"
    quota:
    hard_limit_size: 15
    cap_unit: "GB"
    quota_state: "present"
    container: true
    state: "{{state_present}}"

- name: Modify Filesystem Owner, Group and ACL
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    access_zone: "{{access_zone}}"
    owner:
      name: 'ansible_user'
      provider_type: 'ldap'
    group:
      name: 'ansible_group'
      provider_type: 'ldap'
      access_control: "{{new_access_control}}"
    state: "{{state_present}}"

- name: Modify Filesystem to add access control rights
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "/ifs/test"
    access_zone: "{{access_zone}}"
    access_control_rights:
    access_type: "allow"
    access_rights:
      - dir_gen_all
    inherit_flags:
      - container_inherit
    trustee:
      name: test_user
      provider_type: "ldap"
    access_control_rights_state: "add"
    state: "present"

- name: Modify Filesystem to remove access control rights
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "/ifs/test"
    access_zone: "{{access_zone}}"
    access_control_rights:
    access_type: "allow"
    access_rights:
      - dir_gen_all
    inherit_flags:
      - container_inherit
    trustee:
      name: test_user
      provider_type: "ldap"
    access_control_rights_state: "remove"
    state: "present"

- name: Remove Quota from FS
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "<path>"
    access_zone: "{{access_zone}}"
    quota:
      quota_state: "absent"
    state: "{{state_present}}"

- name: Create Filesystem with access control rights for everyone
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "/ifs/test"
    access_zone: "{{access_zone}}"
    access_control_rights:
    access_type: "allow"
    access_rights:
      - dir_gen_all
    inherit_flags:
      - container_inherit
    trustee:
      name: "everyone"
      type: "wellknown"
    access_control_rights_state: "add"
    state: "present"

- name: Set multiple ACEs for different trustees with inheritance flags
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "/ifs/test"
    access_zone: "{{access_zone}}"
    access_control_rights:
      - access_type: "allow"
        access_rights:
          - dir_gen_all
        inherit_flags:
          - object_inherit
          - container_inherit
        trustee:
          name: admin_user
          provider_type: "ldap"
      - access_type: "allow"
        access_rights:
          - dir_gen_read
        inherit_flags:
          - container_inherit
        trustee:
          name: read_user
          provider_type: "ldap"
    access_control_rights_state: "replace"
    state: "present"

- name: Set allow and deny ACEs for the same trustee (supported pattern)
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "/ifs/test"
    access_zone: "{{access_zone}}"
    access_control_rights:
      # Deny delete rights (evaluated first in canonical order)
      - access_type: "deny"
        access_rights:
          - std_delete
        inherit_flags:
          - object_inherit
          - container_inherit
        trustee:
          name: test_user
          provider_type: "ldap"
      # Allow read/traverse rights
      - access_type: "allow"
        access_rights:
          - dir_gen_read
        inherit_flags:
          - object_inherit
          - container_inherit
        trustee:
          name: test_user
          provider_type: "ldap"
    access_control_rights_state: "replace"
    state: "present"

- name: Replace ACL with single trustee and full inheritance
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "/ifs/test"
    access_zone: "{{access_zone}}"
    access_control_rights:
      - access_type: "allow"
        access_rights:
          - dir_gen_all
        inherit_flags:
          - object_inherit
          - container_inherit
        trustee:
          name: test_user
          provider_type: "ldap"
    access_control_rights_state: "replace"
    state: "present"

- name: Replace ACL with container_inherit and inherit_only (subfolders only)
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "/ifs/test"
    access_zone: "{{access_zone}}"
    access_control_rights:
      - access_type: "allow"
        access_rights:
          - dir_gen_all
        inherit_flags:
          - container_inherit
          - inherit_only
        trustee:
          name: test_user
          provider_type: "ldap"
    access_control_rights_state: "replace"
    state: "present"

- name: Multi-trustee ACL with mixed inheritance patterns
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "/ifs/test"
    access_zone: "{{access_zone}}"
    access_control_rights:
      - access_type: "allow"
        access_rights:
          - dir_gen_all
        inherit_flags:
          - object_inherit
          - container_inherit
        trustee:
          name: admin_user
          provider_type: "ldap"
      - access_type: "allow"
        access_rights:
          - dir_gen_read
        inherit_flags:
          - container_inherit
          - inherit_only
        trustee:
          name: read_user
          provider_type: "ldap"
      - access_type: "allow"
        access_rights:
          - dir_gen_read
        inherit_flags:
          - object_inherit
          - no_prop_inherit
        trustee:
          name: file_reader
          provider_type: "ldap"
    access_control_rights_state: "replace"
    state: "present"

- name: Remove a trustee ACE using remove state
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "/ifs/test"
    access_zone: "{{access_zone}}"
    access_control_rights:
      access_type: "allow"
      trustee:
        name: read_user
        provider_type: "ldap"
    access_control_rights_state: "remove"
    state: "present"

- name: Migration example - single dict to list format
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    path: "/ifs/test"
    access_zone: "{{access_zone}}"
    # Before (still supported): access_control_rights as a single dict
    # access_control_rights:
    #   access_type: "allow"
    #   access_rights:
    #     - dir_gen_all
    #   inherit_flags:
    #     - container_inherit
    #   trustee:
    #     name: test_user
    #     provider_type: "ldap"
    # access_control_rights_state: "add"
    # After: access_control_rights as a list with replace for declarative ACL
    access_control_rights:
      - access_type: "allow"
        access_rights:
          - dir_gen_all
        inherit_flags:
          - container_inherit
        trustee:
          name: test_user
          provider_type: "ldap"
    access_control_rights_state: "replace"
    state: "present"

- name: Delete filesystem
  dellemc.powerscale.filesystem:
    onefs_host: "{{onefs_host}}"
    port_no: "{{powerscaleport}}"
    verify_ssl: "{{verify_ssl}}"
    api_user: "{{user}}"
    api_password: "{{api_password}}"
    access_zone: "{{access_zone}}"
    path: "<path>"
    recursive_force_delete: "{{recursive_force_delete}}"
    state: "{{state_absent}}"
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool
    sample: "true"

diff:
    description:
    - The before/after state of the parameters that changed when running in
      diff mode.
    - Covers ACL changes (the original scope of this field), and, since
      Story-74631-part1 Phase 5, also owner, group, access_control (mode),
      quota threshold/enforcement changes, and filesystem create/delete.
    - Secret (C(no_log)) parameters, and any other sensitive values
      documented as excluded for this module, are never included.
    returned: When I(diff=true) and a change is detected.
    type: complex
    contains:
        before:
            description: The state before the change.
            type: dict
            contains:
                acl:
                    description: The list of ACEs before the change.
                    type: list
                    elements: dict
        after:
            description: The ACL after the change.
            type: dict
            contains:
                acl:
                    description: The list of ACEs after the change.
                    type: list
                    elements: dict
    sample: {
        "before": {
            "acl": [
                {
                    "trustee": {"id": "UID:2000", "name": "user", "type": "user"},
                    "access_type": "allow",
                    "access_rights": ["dir_gen_read"],
                    "inherit_flags": []
                }
            ]
        },
        "after": {
            "acl": [
                {
                    "trustee": {"id": "UID:2000", "name": "user", "type": "user"},
                    "access_type": "allow",
                    "access_rights": ["dir_gen_all"],
                    "inherit_flags": ["container_inherit"]
                }
            ]
        }
    }

filesystem_details:
    description: The filesystem details.
    type: complex
    returned: When Filesystem exists.
    contains:
        attrs:
            description: The attributes of the filesystem.
            type: dict
    sample: {
        "attrs": [
            {
                "name": "owner",
                "namespace": null,
                "value": "user"
            },
            {
                "name": "group",
                "namespace": null,
                "value": "group"
            },
            {
                "name": "mode",
                "namespace": null,
                "value": "0750"
            }
        ],
        "namespace_acl": {
            "acl": [
                {
                    "accessrights": [
                        "dir_gen_all"
                    ],
                    "accesstype": "allow",
                    "inherit_flags": [
                        "container_inherit"
                    ],
                    "op": "add",
                    "trustee": {
                        "id": "id:2001",
                        "name": "user",
                        "type": "user"
                    }
                }
            ],
            "action": "replace",
            "authoritative": "acl",
            "group": {
                "id": "123",
                "name": "group",
                "type": "group"
            },
            "mode": "0750",
            "owner": {
                "id": "123",
                "name": "user",
                "type": "user"
            }
        }
    }

quota_details:
    description: The quota details.
    type: complex
    returned: When Quota exists.
    contains:
        id:
            description: The ID of the Quota.
            type: str
            sample: "2nQKAAEAAAAAAAAAAAAAQIMCAAAAAAAA"
        enforced:
            description: Whether the Quota is enforced.
            type: bool
            sample: true
        container:
            description: If (true), SMB shares using the quota directory see the quota thresholds as share size.
            type: bool
            sample: true
        type:
            description: The type of Quota.
            type: str
            sample: "directory"
        usage:
            description: The Quota usage.
            type: dict
    sample: {
            "inodes": 1,
            "logical": 0,
            "physical": 2048
    }

filesystem_snapshots:
    description: The filesystem snapshot details.
    type: complex
    returned: When I(list_snapshots) is true.
    contains:
        created:
            description: The creation timestamp.
            type: int
            sample: 1581069354
        expires:
            description: The expiration timestamp.
            type: int
            sample: 2581069354
        name:
            description: The name of the snapshot.
            type: str
            sample: "ansible_snapshot"
        path:
            description: The path of the snapshot.
            type: str
            sample: "/ifs/ansible/ansible281825"
        id:
            description: The id of the snapshot.
            type: int
            sample: 1524
    sample: {
            "alias": null,
            "created": 1636393464,
            "expires": null,
            "has_locks": false,
            "id": 4,
            "name": "SIQ-latest",
            "path": "VALUE_SPECIFIED_IN_NO_LOG_PARAMETER",
            "pct_filesystem": 2.435778242215747e-06,
            "pct_reserve": 0.0,
            "schedule": null,
            "shadow_bytes": 0,
            "size": 4096,
            "state": "active",
            "target_id": null,
            "target_name": null
    }
'''

import re
import copy
from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell.shared_library.quota \
    import Quota
# Story-74631-part1 Phase 5: shared diff utility extends filesystem.py
# diff coverage beyond ACL-only to owner/group/mode/quota/create/delete.
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import check_diff_utils

LOG = utils.get_logger('filesystem')

# NT status code surfaced by PAPI when an export/share lookup target cannot be found.
# This is a deterministic "not found" condition, not a transient failure - retrying it
# with backoff does not change the outcome, it only adds latency. It is treated as
# "no exports/shares exist" so that deleting a filesystem with no exports/shares is not
# blocked by this lookup.
_EXPORT_LOOKUP_NOT_FOUND_MARKERS = ('STATUS_NOT_FOUND', '0xc0000225')


class FileSystem(object):
    """Class with Filesystem operations"""

    def __init__(self):
        """Define all the parameters required by this module"""

        self.module_params = utils \
            .get_powerscale_management_host_parameters()
        self.module_params.update(get_filesystem_parameters())

        mutually_exclusive = [['access_control', 'access_control_rights']]
        required_together = [['access_control_rights', 'access_control_rights_state']]
        # initialize the Ansible module
        self.module = AnsibleModule(argument_spec=self.module_params,
                                    supports_check_mode=True,
                                    mutually_exclusive=mutually_exclusive,
                                    required_together=required_together
                                    )
        # Backward compatibility: wrap single dict into single-element list
        acl_rights = self.module.params.get('access_control_rights')
        if isinstance(acl_rights, dict):
            self.module.params['access_control_rights'] = [acl_rights]

        self.result = dict(
            changed=False,
            create_filesystem='',
            delete_filesystem='',
            modify_filesystem='',
            add_quota='',
            delete_quota='',
            modify_quota='',
            modify_owner='',
            modify_group='',
            quota_details='',
            filesystem_snapshots='',
            filesystem_details='',
            diff={'before': {}, 'after': {}}
        )
        PREREQS_VALIDATE = utils.validate_module_pre_reqs(self.module.params)
        if PREREQS_VALIDATE \
                and not PREREQS_VALIDATE["all_packages_found"]:
            self.module.fail_json(
                msg=PREREQS_VALIDATE["error_message"])

        self.api_client = utils.get_powerscale_connection(self.module.params)
        self.isi_sdk = utils.get_powerscale_sdk()
        LOG.info('Got python SDK instance for provisioning on PowerScale ')
        check_mode_msg = f'Check mode flag is {self.module.check_mode}'
        LOG.info(check_mode_msg)

        self.namespace_api = self.isi_sdk.NamespaceApi(self.api_client)
        self.quota_api = self.isi_sdk.QuotaApi(self.api_client)
        self.protocol_api = self.isi_sdk.ProtocolsApi(self.api_client)
        self.zone_summary_api = self.isi_sdk.ZonesSummaryApi(self.api_client)
        self.snapshot_api = self.isi_sdk.SnapshotApi(self.api_client)
        self.auth_api = self.isi_sdk.AuthApi(self.api_client)

    def get_filesystem(self, path):
        """Gets a FileSystem on PowerScale."""
        try:
            resp = self.namespace_api.get_directory_metadata(
                directory_metadata_path=path,
                zone=self.module.params['access_zone'],
                metadata=True).to_dict()
            return resp
        except utils.ApiException as e:
            if str(e.status) == "404":
                log_msg = "Filesystem {0} status is " \
                          "{1}".format(path, e.status)
                LOG.info(log_msg)
                return None
            else:
                error_msg = self.determine_error(error_obj=e)
                error_message = "Failed to get details of Filesystem " \
                                "{0} with error {1} ".format(
                                    path,
                                    str(error_msg))
                LOG.error(error_message)
                self.module.fail_json(msg=error_message)

    def get_acl(self, effective_path):
        """Retrieves ACL rights of filesystem."""
        try:
            filesystem_acl = \
                (self.namespace_api.get_acl(
                    namespace_path=effective_path,
                    zone=self.module.params['access_zone'],
                    acl=True)).to_dict()
            return filesystem_acl
        except utils.ApiException as e:
            if str(e.status) == "404":
                log_msg = "ACL for Filesystem {0} not found (status 404)".format(
                    effective_path)
                LOG.info(log_msg)
                return None
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Error {0} while retrieving the access control list for ' \
                            'namespace object {1}'.format(error_msg, effective_path)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_filesystem_snapshots(self, effective_path):
        """Get snapshots for a given filesystem"""
        try:
            snapshot_list = \
                self.snapshot_api.list_snapshot_snapshots().to_dict()
            snapshots = []

            for snap in snapshot_list['snapshots']:
                if snap['path'] == '/' + effective_path:
                    snapshots.append(snap)
            return snapshots
        except Exception as e:
            error_msg = utils.determine_error(error_obj=e)
            error_message = 'Failed to get filesystem snapshots ' \
                            'due to error {0}'.format((str(error_msg)))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def determine_path(self):
        path = None
        if self.module.params['path']:
            path = self.module.params['path']
        access_zone = self.module.params['access_zone']
        if access_zone and access_zone.lower() != 'system' and path:
            path = self.get_zone_base_path(access_zone) + path

        # For Filesystem related APIs, the leading '/' is not expected.
        # Hence, we trim it. However, for all other APIs such as exports
        # this '/' is needed in the beginning of the path and we would
        # append it to the path wherever needed in this module.
        effective_path = path[1:]

        return effective_path

    def get_zone_base_path(self, access_zone):
        """Returns the base path of the Access Zone."""
        try:
            zone_path = (self.zone_summary_api.
                         get_zones_summary_zone(access_zone)).to_dict()
            return zone_path['summary']['path']
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Unable to fetch base path of Access Zone {0} ' \
                            'failed with error: {1}'.format(access_zone,
                                                            str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def validate_create(self, owner, group):
        if not owner:
            error_message = 'owner is required while creating Filesystem'
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

        if 'name' not in owner:
            error_message = 'Please specify a name for the owner.'
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

        if group and 'name' not in group:
            error_message = 'Please specify a name for the group.'
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_owner_info(self, owner):
        if 'provider_type' in owner:
            owner_provider = owner['provider_type']
        else:
            owner_provider = 'local'
        owner_id = self.get_owner_id(
            name=owner['name'],
            zone=self.module.params['access_zone'],
            provider=owner_provider)['users'][0]['on_disk_user_identity']['id']

        create_owner = {'type': 'user', 'id': owner_id,
                        'name': owner['name']}
        return create_owner

    def get_group_info(self, group):
        if 'provider_type' in group:
            group_provider = group['provider_type']
        else:
            group_provider = 'local'

        group_sid = \
            self.get_group_id(
                name=group['name'],
                zone=self.module.params['access_zone'],
                provider=group_provider)['groups'][0]['sid']['id']
        on_disk_id = self.get_identity_on_disk_id(sid=group_sid,
                                                  zone=self.module.params['access_zone'])
        group_id = on_disk_id if on_disk_id else group_sid

        create_group = {'type': 'group', 'id': group_id,
                        'name': group['name']}
        return create_group

    def _get_authoritative(self, owner_id):
        """Returns 'acl' if owner_id starts with 'SID', else 'mode'."""
        if owner_id and owner_id.upper().startswith('SID'):
            return 'acl'
        return 'mode'

    def create_filesystem(self, path, recursive, acl, acl_rights, quota, owner, group):
        """Creates a FileSystem on PowerScale."""
        try:
            self.validate_create(owner=owner,
                                 group=group)
            create_owner = self.get_owner_info(owner=owner)
            create_group = None
            if group:
                create_group = self.get_group_info(group=group)
            info_message = "Attempting to create new FS {0}".format(path)
            LOG.info(info_message)
            # Story-74631-part1 Phase 5: filesystem create diff
            # (before={}, after={desired fields}), computed before the
            # (possibly check-mode-skipped) create call.
            self._merge_diff_into_result(
                self._build_create_diff(path, acl, owner, group))
            if not self.module.check_mode:
                if acl is not None:
                    self.namespace_api.create_directory(
                        path,
                        x_isi_ifs_target_type='container',
                        recursive=recursive,
                        x_isi_ifs_access_control=acl,
                        overwrite=False)
                else:
                    self.namespace_api.create_directory(
                        path,
                        x_isi_ifs_target_type='container',
                        recursive=recursive,
                        overwrite=False)
                if quota is not None and quota['quota_state'] == 'present':
                    self.create_quota(quota, path)
                authoritative = self._get_authoritative(create_owner['id'])
                permissions = \
                    self.isi_sdk.NamespaceAcl(
                        authoritative=authoritative,
                        owner=create_owner,
                        group=create_group)
                self.namespace_api.set_acl(namespace_path=path,
                                           zone=self.module.params['access_zone'],
                                           acl=True,
                                           namespace_acl=permissions)

                if acl_rights:
                    self.set_access_control_rights(acl_rights, path)
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Creation of Filesystem {0} failed ' \
                            'with error: {1}'.format(path, str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def _verify_replace_acl(self, path, pre_write_acl):
        """Verify if a replace ACL write changed anything.

        Returns False if the write was a no-op, True otherwise.
        """
        if not pre_write_acl or not isinstance(pre_write_acl, dict):
            return True
        post_write_acl = self.get_acl(path)
        if not post_write_acl or not isinstance(post_write_acl, dict):
            return True
        self._update_diff_after_from_acl(post_write_acl)
        return not self._acls_equivalent(pre_write_acl, post_write_acl)

    def set_access_control_rights(self, acl_rights, path):
        """Sets the ACL permissions on specified filesystem.

        acl_rights is a list of ACE dicts.
        For 'replace' state, uses action='replace' for whole-ACL replacement.
        For 'add'/'remove' states, uses action='update' (legacy behavior).

        Returns True if a real state change occurred, False if the write
        was a no-op (post-write verification shows same state as before).
        """
        try:
            acl_state = self.module.params['access_control_rights_state']
            acl = self.get_acl_permissions(acl_rights)
            if self.module.check_mode:
                return True
            action = "replace" if acl_state == 'replace' else "update"
            pre_write_acl = self.get_acl(path) if acl_state == 'replace' else None

            permissions = self.isi_sdk.NamespaceAcl(
                authoritative='acl',
                action=action,
                acl=acl)
            self.namespace_api.set_acl(namespace_path=path,
                                       zone=self.module.params['access_zone'],
                                       acl=True,
                                       namespace_acl=permissions)

            if acl_state == 'replace':
                return self._verify_replace_acl(path, pre_write_acl)
            return True
        except Exception as e:
            error_message = 'Setting ACL rights of Filesystem %s failed ' \
                            'with error: %s' % (path, utils.determine_error(error_obj=e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def _update_diff_after_from_acl(self, stored_acl):
        """Updates diff.after to reflect what the API actually stored."""
        after_acl = []
        for acl in stored_acl.get('acl', []):
            if not acl.get('trustee', {}).get('id'):
                continue
            after_acl.append({
                'trustee': acl['trustee'],
                'access_type': acl['accesstype'],
                'access_rights': sorted(acl.get('accessrights', [])),
                'inherit_flags': sorted(acl.get('inherit_flags', [])),
            })
        self.result['diff']['after'] = {'acl': after_acl}

    def _acls_equivalent(self, acl1, acl2):
        """Compares two raw ACL responses for equivalence.

        Normalizes both ACLs and compares by trustee_id, access_type,
        sorted access_rights, and sorted inherit_flags.
        """
        norm1 = self._normalize_acl_for_compare(acl1.get('acl', []))
        norm2 = self._normalize_acl_for_compare(acl2.get('acl', []))
        if len(norm1) != len(norm2):
            return False
        for a, b in zip(norm1, norm2):
            if (a['trustee_id'] != b['trustee_id'] or
                    a['access_type'] != b['access_type'] or
                    a['access_rights'] != b['access_rights'] or
                    a['inherit_flags'] != b['inherit_flags']):
                return False
        return True

    def _check_nfs_exports(self, path, access_zone):
        """Fail if the filesystem has NFS exports."""
        try:
            nfs_exports = self.protocol_api.list_nfs_exports(
                path='/' + path, zone=access_zone).to_dict()
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            if any(marker in str(error_msg) for marker in _EXPORT_LOOKUP_NOT_FOUND_MARKERS):
                LOG.warning("NFS export lookup reported not-found for path %s; "
                            "assuming no NFS exports exist: %s", path, error_msg)
                return
            raise
        if nfs_exports and nfs_exports.get('exports'):
            error_message = 'The Filesystem path {0} has NFS ' \
                            'exports. Hence, deleting this directory ' \
                            'is not safe'.format(path)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def _check_smb_shares(self, path, access_zone):
        """Fail if the filesystem has SMB shares."""
        try:
            smb_shares = self.protocol_api.list_smb_shares(zone=access_zone).to_dict()
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            if any(marker in str(error_msg) for marker in _EXPORT_LOOKUP_NOT_FOUND_MARKERS):
                LOG.warning("SMB share lookup reported not-found for zone %s; "
                            "assuming no SMB shares exist: %s", access_zone, error_msg)
                return
            raise
        if smb_shares and smb_shares.get('shares'):
            for share in smb_shares['shares']:
                if share['path'] == '/' + path:
                    error_message = 'The Filesystem path {0} has SMB ' \
                                    'Shares. Hence, deleting this directory ' \
                                    'is not safe'.format(path)
                    LOG.error(error_message)
                    self.module.fail_json(msg=error_message)

    def delete_filesystem(self, path, access_zone=None, recursive_force_delete=False):
        """Deletes a FileSystem on PowerScale.
           When recursive_force_delete is true it deletes all sub files and folders recursively.
        """
        try:
            self._check_nfs_exports(path, access_zone)
            self._check_smb_shares(path, access_zone)
            # Story-74631-part1 Phase 5: filesystem delete diff
            # (before={path}, after={}), computed before the (possibly
            # check-mode-skipped) delete call.
            self._merge_diff_into_result(self._build_delete_diff(path))
            if not self.module.check_mode:
                self.namespace_api.delete_directory(directory_path=path, recursive=recursive_force_delete)
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Deletion of Filesystem {0} failed ' \
                            'with error: {1}'.format(path, str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def modify_acl(self, path, mode):
        """Modifies Filesystem ACL on PowerScale.

        Returns True if a real change occurred, False if the API stored the
        same state as before (post-write verification determined no-op).
        """
        try:
            if not self.module.check_mode:
                if mode == 'posix':
                    acl = self.module.params['access_control']
                    new_mode = self.isi_sdk.NamespaceAcl(
                        authoritative='mode',
                        mode=acl)
                    self.namespace_api.set_acl(namespace_path=path,
                                               zone=self.module.params['access_zone'],
                                               acl=True,
                                               namespace_acl=new_mode)
                else:
                    acl_rights = self.module.params['access_control_rights']
                    if acl_rights:
                        return self.set_access_control_rights(acl_rights, path)

            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Modification of ACL on path {0} failed ' \
                            'with error: {1}'.format(path, str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_container_param(self, quota):
        if 'container' in quota and quota['container'] is not None:
            container = quota['container']
        else:
            container = False
        return container

    def check_quota_params(self, quota):
        if 'cap_unit' in quota and quota['cap_unit'] is not None:
            cap_unit = quota['cap_unit']
        else:
            cap_unit = 'GB'

        enforced = False
        if 'advisory_limit_size' in quota and \
                quota['advisory_limit_size'] is not None:
            advisory_limit = utils.get_size_bytes(
                quota['advisory_limit_size'], cap_unit)
        else:
            advisory_limit = None

        if 'hard_limit_size' in quota and \
                quota['hard_limit_size'] is not None:
            hard_limit = utils.get_size_bytes(quota['hard_limit_size'],
                                              cap_unit)
            enforced = True
        else:
            hard_limit = None

        if 'soft_limit_size' in quota and \
                quota['soft_limit_size'] is not None:
            soft_limit = utils.get_size_bytes(quota['soft_limit_size'],
                                              cap_unit)
            enforced = True
            soft_grace = 604800
        else:
            soft_limit = None
            soft_grace = None

        return advisory_limit, hard_limit, enforced, soft_limit, soft_grace

    def get_quota_update_param(self, quota):
        """Returns the update params for Quota"""
        try:
            if quota is not None and quota['quota_state'] == 'present':
                advisory_limit, hard_limit, enforced, soft_limit, soft_grace = \
                    self.check_quota_params(quota=quota)

                container = self.get_container_param(quota)

                if THRESHOLD_PARAM in quota and \
                        quota[THRESHOLD_PARAM] is not None:
                    include_dp_overhead = \
                        quota[THRESHOLD_PARAM]
                else:
                    include_dp_overhead = None

                threshold = self.isi_sdk.QuotaQuotaThresholds(
                    advisory=advisory_limit,
                    hard=hard_limit,
                    soft=soft_limit,
                    soft_grace=soft_grace
                )

                quota_params = {'enforced': enforced,
                                'container': container,
                                'thresholds_on':
                                    include_dp_overhead,
                                'thresholds': threshold}
                quota_update_param = self.isi_sdk.QuotaQuota(**quota_params)

            return quota_update_param
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Creation of Quota update param failed ' \
                            'with error: {0}'.format(str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def modify_quota(self, quota, path):
        """Modifies Filesystem Quota on PowerScale"""
        try:
            LOG.info('Modifying Quota..')
            get_quotas = self.quota_api.list_quota_quotas(path='/' + path,
                                                          type='directory')
            # Story-74631-part1 Phase 5: quota threshold/enforcement diff,
            # computed before the (possibly check-mode-skipped) update.
            self._merge_diff_into_result(
                self._build_quota_diff(get_quotas.to_dict(), quota))
            if not self.module.check_mode:
                quota_id = get_quotas.quotas[0].id
                updated_quota = self.get_quota_update_param(quota)
                self.quota_api.update_quota_quota(
                    quota_quota=updated_quota,
                    quota_quota_id=quota_id)
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Modification of Quota on path {0} failed ' \
                            'with error: {1}'.format(path, str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def delete_quota(self, path):
        """Deletes Filesystem Quota on PowerScale"""
        try:
            # Story-74631-part1 Phase 5: quota delete diff, computed
            # before the (possibly check-mode-skipped) delete call. Only
            # fetched when diff mode is active, to avoid an extra GET on
            # the common (non-diff) path.
            if getattr(self.module, '_diff', False):
                get_quotas = self.quota_api.list_quota_quotas(
                    path='/' + path, type='directory')
                self._merge_diff_into_result(
                    self._build_quota_delete_diff(get_quotas.to_dict()))
            if not self.module.check_mode:
                self.quota_api.delete_quota_quotas(
                    path='/' + path,
                    type='directory')
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Deletion of Quota on path {0} failed ' \
                            'with error: {1}'.format(path, str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_quota_param(self, quota, path):
        """Returns the object needed to create Quota"""
        try:
            if quota is not None and quota['quota_state'] == 'present':
                advisory_limit, hard_limit, enforced, soft_limit, soft_grace = \
                    self.check_quota_params(quota=quota)

                if 'include_snap_data' in quota and \
                        quota['include_snap_data'] is not None:
                    include_snap_data = quota['include_snap_data']
                else:
                    include_snap_data = False

                container = self.get_container_param(quota)
                threshold = self.isi_sdk.QuotaQuotaThresholds(
                    advisory=advisory_limit,
                    hard=hard_limit,
                    soft=soft_limit,
                    soft_grace=soft_grace
                )

                quota_create_params = {
                    'enforced': enforced,
                    'include_snapshots': include_snap_data,
                    'path': path,
                    'thresholds': threshold,
                    'container': container, 'type': 'directory'
                }

                if THRESHOLD_PARAM in quota and \
                        quota[THRESHOLD_PARAM]:
                    quota_create_params[
                        'thresholds_on'] = \
                        quota[THRESHOLD_PARAM]

                quota_param = self.isi_sdk.QuotaQuotaCreateParams(
                    **quota_create_params)

            return quota_param
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Creation of Quota param failed ' \
                            'with error: {0}'.format(str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def create_quota(self, quota, path):
        """Creates a Quota"""
        try:
            # Story-74631-part1 Phase 5: quota create diff (before={},
            # after={desired thresholds}), computed before the (possibly
            # check-mode-skipped) create call.
            self._merge_diff_into_result(
                self._build_quota_diff(None, quota))
            if not self.module.check_mode:
                quota_param = self.get_quota_param(quota, '/' + path)
                self.quota_api.create_quota_quota(
                    quota_quota=quota_param)
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Creation of Quota {0} failed ' \
                            'with error: {1}'.format(path, str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_acl_posix(self, access_control):
        if access_control == 'private_read':
            acl_posix = '0550'
            new_authoritative = 'acl'
        elif access_control == 'private':
            acl_posix = '0770'
            new_authoritative = 'acl'
        elif access_control == 'public_read':
            acl_posix = '0775'
            new_authoritative = 'acl'
        elif access_control == \
                'public_read_write' or self.module.params['access_control'] == 'public':
            acl_posix = '0777'
            new_authoritative = 'acl'
        else:
            acl_posix = access_control
            new_authoritative = 'mode'

        return acl_posix, new_authoritative

    def _check_posix_acl_modification(self, filesystem_acl):
        """Check if POSIX ACL mode needs modification. Returns (modified, type)."""
        access_control = self.module.params['access_control']
        if not access_control:
            return False, None
        acl_posix, new_authoritative = self.get_acl_posix(
            access_control=access_control)
        LOG.info('ACL provided in the playbook is %s', acl_posix)

        filesystem_acl_error_message = ('Modification of ACL from Ansible '
                                        'modules is only supported from '
                                        'POSIX to POSIX mode bits.')
        cur_auth = filesystem_acl['authoritative']
        if ((cur_auth == 'acl' and new_authoritative == 'mode') or
                (cur_auth == 'mode' and new_authoritative == 'acl') or
                (cur_auth == 'acl' and new_authoritative == 'acl'
                 and filesystem_acl['mode'] != acl_posix)):
            LOG.error(filesystem_acl_error_message)
            self.module.fail_json(msg=filesystem_acl_error_message)

        if acl_posix != filesystem_acl['mode']:
            # Story-74631-part1 Phase 5: surface the mode (access_control)
            # change in the diff, merged alongside any ACL-rights diff.
            self._merge_diff_into_result(
                self._build_mode_diff(filesystem_acl['mode'], acl_posix))
            return True, "posix"
        return False, None

    def _check_acl_rights_modification(self, filesystem_acl):
        """Check if ACL rights need modification. Returns (modified, type)."""
        acl_rights = self.module.params['access_control_rights']
        if not acl_rights:
            return False, None
        acl_rights_state = self.module.params['access_control_rights_state']
        desired_aces = self._resolve_desired_acl(acl_rights)
        if acl_rights_state == 'replace':
            self._warn_if_api_consolidation(desired_aces)
        modified = self.is_acl_rights_modified(
            filesystem_acl, acl_rights, acl_rights_state,
            desired_aces=desired_aces)
        # Always compute the diff so idempotent tasks show the
        # current vs projected ACL state instead of empty JSON.
        self._compute_acl_diff(
            filesystem_acl, acl_rights, acl_rights_state,
            desired_aces=desired_aces)
        if modified:
            return True, "acl"
        return False, None

    def is_acl_modified(self, effective_path):
        """Determines if ACLs are modified."""
        try:
            LOG.info('Determining if the ACLs are modified..')
            filesystem_acl = self.get_acl(effective_path)
            if not isinstance(filesystem_acl, dict):
                return True, None

            LOG.info('ACL of the filesystem on the array is %s',
                     filesystem_acl['acl'])

            modified, acl_type = self._check_posix_acl_modification(
                filesystem_acl)
            if modified:
                return True, acl_type

            modified, acl_type = self._check_acl_rights_modification(
                filesystem_acl)
            if modified:
                return True, acl_type

            return False, None

        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Error {0} while determining if ' \
                            'ACLs are modified'.format(str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def _resolve_desired_ace(self, ace):
        """Resolves a desired ACE to trustee id and normalized structure."""
        trustee_type = ace['trustee'].get('type') or 'user'
        trustee_id = self.get_trustee_id(
            ace['trustee']['name'], trustee_type,
            self.module.params['access_zone'],
            ace['trustee'].get('provider_type') or 'local')
        return {
            'trustee_id': trustee_id,
            'trustee_name': ace['trustee']['name'],
            'trustee_type': trustee_type,
            'access_type': ace['access_type'],
            'access_rights': ace.get('access_rights') or [],
            'inherit_flags': ace.get('inherit_flags') or [],
        }

    def _resolve_desired_acl(self, acl_rights_list):
        """Resolves desired ACE list once for reuse across compare and diff."""
        return [self._resolve_desired_ace(ace) for ace in acl_rights_list]

    def _warn_if_api_consolidation(self, desired_aces):
        """Emits a warning if the OneFS API will consolidate desired ACEs.

        The OneFS REST API merges multiple ACEs sharing the same
        (trustee_id, accesstype) into a single ACE. If the playbook
        specifies multiple such ACEs, warn the user that the API will
        consolidate them.
        """
        seen = {}
        consolidated_names = []
        for ace in desired_aces:
            key = (ace['trustee_id'], ace['access_type'])
            if key in seen:
                name = ace.get('trustee_name') or str(ace.get('trustee_id', ''))
                if key not in [c[0] for c in consolidated_names]:
                    consolidated_names.append((key, name))
            else:
                seen[key] = True
        if consolidated_names:
            names = [str(c[1]) for c in consolidated_names]
            self.module.warn(
                "The OneFS REST API consolidates multiple ACEs for the same "
                "trustee with the same access_type into a single ACE by "
                "unioning access_rights and inherit_flags. The following "
                "trustee(s) have multiple ACEs with the same access_type that "
                "will be consolidated: {0}. Use different access_type values "
                "(allow + deny) or different trustees to maintain separate "
                "ACEs.".format(', '.join(names)))

    def _merge_aces_by_key(self, aces):
        """Merges ACEs with the same composite key by unioning access_rights.

        Composite key is (trustee_id, access_type, frozenset(inherit_flags)).
        Preserves order of first occurrence and trustee metadata.
        """
        merged = {}
        for ace in aces:
            rights = set(ace.get('access_rights', []))
            flags = sorted(ace.get('inherit_flags', []))
            key = (ace['trustee_id'], ace['access_type'], frozenset(flags))
            if key in merged:
                merged[key]['access_rights'] = \
                    sorted(set(merged[key]['access_rights']) | rights)
            else:
                merged[key] = {
                    'trustee_id': ace['trustee_id'],
                    'trustee_name': ace.get('trustee_name'),
                    'trustee_type': ace.get('trustee_type'),
                    'access_type': ace['access_type'],
                    'access_rights': sorted(rights),
                    'inherit_flags': flags,
                }
        return list(merged.values())

    def _merge_aces_by_api_key(self, aces):
        """Merges ACEs using the OneFS API's consolidation key (trustee_id, accesstype).

        The OneFS REST API silently consolidates multiple ACEs for the same
        trustee with the same accesstype into a single ACE by unioning
        access_rights and inherit_flags. This method replicates that behavior
        client-side for accurate idempotency comparison and diff output.

        Preserves order of first occurrence.
        """
        merged = {}
        order = []
        for ace in aces:
            rights = set(ace.get('access_rights') or [])
            flags = set(ace.get('inherit_flags') or [])
            key = (ace['trustee_id'], ace['access_type'])
            if key in merged:
                merged[key]['access_rights'] = sorted(
                    set(merged[key]['access_rights']) | rights)
                merged[key]['inherit_flags'] = sorted(
                    set(merged[key]['inherit_flags']) | flags)
            else:
                entry = {
                    'trustee_id': ace['trustee_id'],
                    'trustee_name': ace.get('trustee_name'),
                    'trustee_type': ace.get('trustee_type'),
                    'access_type': ace['access_type'],
                    'access_rights': sorted(rights),
                    'inherit_flags': sorted(flags),
                }
                merged[key] = entry
                order.append(key)
        return [merged[k] for k in order]

    def _normalize_before_acl(self, filesystem_acl):
        """Extract before ACL display and normalized forms from filesystem ACL."""
        before_acl = []
        before_normalized = []
        for acl in filesystem_acl.get('acl', []):
            if not acl.get('trustee', {}).get('id'):
                continue
            before_acl.append({
                'trustee': acl['trustee'],
                'access_type': acl['accesstype'],
                'access_rights': sorted(acl.get('accessrights', [])),
                'inherit_flags': sorted(acl.get('inherit_flags', [])),
            })
            before_normalized.append({
                'trustee_id': acl['trustee']['id'],
                'trustee_name': acl['trustee']['name'],
                'trustee_type': acl['trustee']['type'],
                'access_type': acl['accesstype'],
                'access_rights': sorted(acl.get('accessrights', [])),
                'inherit_flags': sorted(acl.get('inherit_flags', [])),
            })
        return before_acl, before_normalized

    def _compute_after_normalized(self, before_normalized, desired_aces,
                                  acl_rights_state):
        """Compute the after-state normalized ACE list based on state."""
        if acl_rights_state == 'replace':
            return self._merge_aces_by_api_key(desired_aces)
        if acl_rights_state == 'add':
            return self._merge_aces_by_api_key(
                before_normalized + desired_aces)
        if acl_rights_state == 'remove':
            desired_keys = {(d['trustee_id'], d['access_type'])
                            for d in desired_aces}
            return self._merge_aces_by_api_key(
                [a for a in before_normalized
                 if (a['trustee_id'], a['access_type']) not in desired_keys])
        return before_normalized

    @staticmethod
    def _normalized_to_display(normalized_list):
        """Convert normalized ACE list to display format."""
        return [{
            'trustee': {'name': ace['trustee_name'],
                        'id': ace['trustee_id'],
                        'type': ace['trustee_type']},
            'access_type': ace['access_type'],
            'access_rights': ace['access_rights'],
            'inherit_flags': ace['inherit_flags'],
        } for ace in normalized_list]

    def _merge_diff_into_result(self, partial_diff):
        """Merge a partial before/after diff dict into self.result['diff'].

        Story-74631-part1 Phase 5: the pre-existing ``_compute_acl_diff()``
        overwrites ``result['diff']`` directly (kept as-is for
        regression); every new diff builder added in this phase instead
        merges additively so multiple sub-sections (owner, group, mode,
        quota, create/delete) can coexist in a single invocation.
        """
        if not partial_diff:
            return
        if not (partial_diff.get('before') or partial_diff.get('after')):
            return
        existing = self.result.get('diff') or {'before': {}, 'after': {}}
        before = dict(existing.get('before') or {})
        after = dict(existing.get('after') or {})
        before.update(partial_diff.get('before') or {})
        after.update(partial_diff.get('after') or {})
        self.result['diff'] = {'before': before, 'after': after}

    def _build_owner_diff(self, current_owner_name, desired_owner_name):
        """Build a before/after diff for an owner change."""
        if not getattr(self.module, '_diff', False):
            return None
        return check_diff_utils.compute_diff(
            {'owner': current_owner_name}, {'owner': desired_owner_name})

    def _build_group_diff(self, current_group_name, desired_group_name):
        """Build a before/after diff for a group change."""
        if not getattr(self.module, '_diff', False):
            return None
        return check_diff_utils.compute_diff(
            {'group': current_group_name}, {'group': desired_group_name})

    def _build_mode_diff(self, current_mode, desired_mode):
        """Build a before/after diff for an access_control (mode) change."""
        if not getattr(self.module, '_diff', False):
            return None
        return check_diff_utils.compute_diff(
            {'access_control': current_mode}, {'access_control': desired_mode})

    def _build_quota_diff(self, filesystem_quota, quota):
        """Build a before/after diff for quota thresholds/enforcement.

        Compares byte values on both sides: ``check_quota_params()``
        already converts the desired quota to bytes, and the API
        response's ``thresholds`` are reported in bytes, so the two sides
        are directly comparable regardless of the playbook's ``cap_unit``.
        """
        if not getattr(self.module, '_diff', False) or quota is None \
                or quota.get('quota_state') != 'present':
            return None
        advisory_limit, hard_limit, enforced, soft_limit, _unused = \
            self.check_quota_params(quota=quota)
        after = {
            'advisory_limit_bytes': advisory_limit,
            'hard_limit_bytes': hard_limit,
            'soft_limit_bytes': soft_limit,
            'enforced': enforced,
        }
        before = {}
        if filesystem_quota and filesystem_quota.get('quotas'):
            current = filesystem_quota['quotas'][0]
            thresholds = current.get('thresholds') or {}
            before = {
                'advisory_limit_bytes': thresholds.get('advisory'),
                'hard_limit_bytes': thresholds.get('hard'),
                'soft_limit_bytes': thresholds.get('soft'),
                'enforced': current.get('enforced'),
            }
        return check_diff_utils.compute_diff(before, after)

    def _build_quota_delete_diff(self, filesystem_quota):
        """Build a before/after diff for a quota deletion."""
        if not getattr(self.module, '_diff', False):
            return None
        before = {}
        if filesystem_quota and filesystem_quota.get('quotas'):
            current = filesystem_quota['quotas'][0]
            thresholds = current.get('thresholds') or {}
            before = {
                'advisory_limit_bytes': thresholds.get('advisory'),
                'hard_limit_bytes': thresholds.get('hard'),
                'soft_limit_bytes': thresholds.get('soft'),
                'enforced': current.get('enforced'),
            }
        return check_diff_utils.compute_diff(before, {})

    def _build_create_diff(self, path, acl, owner, group):
        """Build the create diff: before={}, after={desired fields}."""
        if not getattr(self.module, '_diff', False):
            return None
        after = {'path': path}
        if acl is not None:
            after['access_control'] = acl
        if owner:
            after['owner'] = owner.get('name')
        if group:
            after['group'] = group.get('name')
        return check_diff_utils.compute_diff({}, after)

    def _build_delete_diff(self, path):
        """Build the delete diff: before={path}, after={}."""
        if not getattr(self.module, '_diff', False):
            return None
        return check_diff_utils.compute_diff({'path': path}, {})

    def _compute_acl_diff(self, filesystem_acl, acl_rights_list, acl_rights_state,
                          desired_aces=None):
        """Computes before/after diff for ACL changes and stores in result."""
        if desired_aces is None:
            desired_aces = self._resolve_desired_acl(acl_rights_list)

        before_acl, before_normalized = self._normalize_before_acl(
            filesystem_acl)
        after_normalized = self._compute_after_normalized(
            before_normalized, desired_aces, acl_rights_state)

        self.result['diff'] = {
            'before': {'acl': before_acl},
            'after': {'acl': self._normalized_to_display(after_normalized)}
        }

    def _get_ace_composite_key(self, trustee_id, access_type, inherit_flags):
        """Build composite key for ACE identification.

        Returns (trustee_id, access_type, frozenset(sorted(inherit_flags or []))).
        """
        return (trustee_id, access_type, frozenset(sorted(inherit_flags or [])))

    def _normalize_acl_for_compare(self, acl_list):
        """Normalize a current ACL list into a list of comparable dicts.

        Each dict contains: trustee_id, access_type, access_rights (sorted),
        inherit_flags (sorted).
        """
        normalized = []
        for acl in acl_list:
            if not acl.get('trustee', {}).get('id'):
                continue
            normalized.append({
                'trustee_id': acl['trustee']['id'],
                'access_type': acl['accesstype'],
                'access_rights': sorted(acl.get('accessrights') or []),
                'inherit_flags': sorted(acl.get('inherit_flags') or []),
            })
        return normalized

    def _is_single_ace_modified(self, acl_rights, trustee_id,
                                filesystem_acl, acl_rights_state):
        """Check if a single ACE indicates a modification is needed."""
        matched_acls = [
            acl for acl in filesystem_acl['acl']
            if acl.get('trustee', {}).get('id')
            and acl['trustee']['id'] + ":" + acl['accesstype']
            == trustee_id + ":" + acl_rights['access_type']]
        if len(matched_acls) > 1:
            error_message = (
                "Multiple existing ACEs match trustee '{0}' with "
                "access_type '{1}'. Use access_control_rights as a list "
                "with access_control_rights_state='replace' to "
                "declaratively manage the full ACL.").format(
                    acl_rights['trustee']['name'],
                    acl_rights['access_type'])
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)
        if not matched_acls:
            return acl_rights_state == 'add'
        if acl_rights_state == 'remove':
            return True
        return (acl_rights_state == 'add'
                and self.is_access_or_inherit_modified(
                    acl_rights, matched_acls[0]))

    def is_acl_rights_modified(self, filesystem_acl, acl_rights_list,
                               acl_rights_state=None, desired_aces=None):
        """Determines if acl rights of filesystem are modified."""
        if acl_rights_state is None:
            acl_rights_state = self.module.params.get(
                'access_control_rights_state', 'add')

        if desired_aces is None:
            desired_aces = self._resolve_desired_acl(acl_rights_list)

        if acl_rights_state == 'replace':
            return self._is_replace_acl_modified(filesystem_acl,
                                                 desired_aces=desired_aces)

        for idx, acl_rights in enumerate(acl_rights_list):
            if self._is_single_ace_modified(
                    acl_rights, desired_aces[idx]['trustee_id'],
                    filesystem_acl, acl_rights_state):
                return True
        return False

    def _is_replace_acl_modified(self, filesystem_acl, acl_rights_list=None,
                                 desired_aces=None):
        """Compares desired ACL list against current ACL for replace mode.

        Uses ordered comparison with API-level merging. The OneFS REST API
        consolidates ACEs sharing the same (trustee_id, accesstype) into a
        single ACE. This method pre-merges the desired ACEs using that same
        key to compare against what the API actually stores.
        """
        if desired_aces is None:
            desired_aces = self._resolve_desired_acl(acl_rights_list)

        current_merged = self._merge_aces_by_api_key(
            self._normalize_acl_for_compare(filesystem_acl.get('acl', [])))
        desired_merged = self._merge_aces_by_api_key(desired_aces)

        # Compare identity and permissions only; trustee display metadata
        # (name/type) may differ between API and playbook input.
        compare_keys = ('trustee_id', 'access_type', 'access_rights',
                        'inherit_flags')
        current_cmp = [{k: a[k] for k in compare_keys} for a in current_merged]
        desired_cmp = [{k: a[k] for k in compare_keys} for a in desired_merged]

        return current_cmp != desired_cmp

    def is_access_or_inherit_modified(self, acl_rights, acl):
        """Determines if access rights or inherit flags of ACL are modified"""
        return (acl_rights['access_rights'] and
                (list(set(acl_rights['access_rights']) - set(acl['accessrights']))) or
                (acl_rights['inherit_flags'] and (set(acl_rights['inherit_flags']) - set(acl['inherit_flags']))) or
                acl_rights['access_type'] != acl['accesstype'])

    def check_quota_param_modification(self, quota, filesystem_quota):
        if 'cap_unit' in quota and quota['cap_unit'] is not None:
            cap_unit = quota['cap_unit']
        else:
            cap_unit = 'GB'
        if 'advisory_limit_size' in quota and \
                quota['advisory_limit_size'] is not None:
            advisory_limit_size = utils.get_size_bytes(
                quota['advisory_limit_size'], cap_unit)
            if advisory_limit_size != \
                    filesystem_quota['quotas'][0]['thresholds'][
                        'advisory']:
                return True
        if 'soft_limit_size' in quota and \
                quota['soft_limit_size'] is not None:
            soft_limit_size = utils.get_size_bytes(
                quota['soft_limit_size'], cap_unit)
            if soft_limit_size != \
                    filesystem_quota['quotas'][0]['thresholds'][
                        'soft']:
                return True
        if 'hard_limit_size' in quota and \
                quota['hard_limit_size'] is not None:
            hard_limit_size = utils.get_size_bytes(
                quota['hard_limit_size'], cap_unit)
            if hard_limit_size != filesystem_quota['quotas'][0]['thresholds']['hard']:
                return True

    def is_quota_modified(self, filesystem_quota):
        """Determines if Quota is modified"""
        LOG.info('Determining if Quota is modified...')
        if self.module.params['quota'] is not None \
                and filesystem_quota is not None and filesystem_quota[
            'quotas'] and \
                self.module.params['quota']['quota_state'] == 'present':
            quota = self.module.params['quota']
            if 'include_snap_data' in quota and \
                    quota['include_snap_data'] is not None:
                include_snap_data = quota['include_snap_data']
                if include_snap_data != \
                        filesystem_quota['quotas'][0]['include_snapshots']:
                    error_message = 'The value of include_snap_data does ' \
                                    'not match the state on the array. ' \
                                    'Modifying include_snap_data is ' \
                                    'not supported.'
                    LOG.error(error_message)
                    self.module.fail_json(msg=error_message)
            if THRESHOLD_PARAM in quota and \
                    quota[THRESHOLD_PARAM] is not None:
                include_data_protection_overhead = \
                    quota[THRESHOLD_PARAM]
                if include_data_protection_overhead != \
                        filesystem_quota['quotas'][0][
                            'thresholds_on']:
                    return True
            return self.check_quota_param_modification(quota=quota, filesystem_quota=filesystem_quota)

    def validate_input(self, quota):
        """Valid input parameters"""
        global THRESHOLD_PARAM

        # Normalize access_control_rights: wrap single dict into list
        acl_rights = self.module.params.get('access_control_rights')
        if isinstance(acl_rights, dict):
            self.module.params['access_control_rights'] = [acl_rights]

        if 'quota' in self.module.params \
                and self.module.params['quota'] is not None:
            if self.module.params['quota']['quota_state'] is None:
                self.module.fail_json(msg='quota_state is required while '
                                          'creating, deleting or modifying '
                                          'a quota')
            if 'cap_unit' in self.module.params['quota'] \
                    and self.module.params['quota']['cap_unit'] is not None and \
                    self.module.params['quota']['cap_unit'] not in ('MB', 'mb', 'GB', 'gb', 'TB', 'tb'):
                self.module.fail_json(msg='Invalid cap_unit provided, '
                                          'only MB, GB and TB are '
                                          'supported.')

            VALIDATE_THRESHOLD = utils.validate_threshold_overhead_parameter(quota)
            if VALIDATE_THRESHOLD and not \
                    VALIDATE_THRESHOLD["param_is_valid"]:
                self.module.fail_json(msg=VALIDATE_THRESHOLD["error_message"])
            THRESHOLD_PARAM = "thresholds_on"

        if self.module.params['path'] and not self.module.params['path'].startswith('/'):
            self.module.fail_json(msg='Invalid path. '
                                      'The path provided must '
                                      'start with /')

        self.validate_access_control_rights(self.module.params['access_control_rights'],
                                            self.module.params['access_control_rights_state'])

    _ALLOWED_ACCESS_TYPES = ('allow', 'deny')
    _ALLOWED_INHERIT_FLAGS = ('object_inherit', 'container_inherit',
                              'inherit_only', 'no_prop_inherit',
                              'inherited_ace')
    _ALLOWED_TRUSTEE_TYPES = ('user', 'group', 'wellknown')

    def _validate_ace_access_type(self, ace):
        """Validate access_type on a single ACE dict."""
        access_type = ace.get('access_type')
        if access_type is None:
            self.module.fail_json(msg='access_type is required for each '
                                      'access_control_rights entry')
        if access_type not in self._ALLOWED_ACCESS_TYPES:
            self.module.fail_json(
                msg='Invalid access_type "{0}". Allowed '
                    'values are: {1}'.format(
                        access_type,
                        ', '.join(self._ALLOWED_ACCESS_TYPES)))

    def _validate_ace_inherit_flags(self, ace):
        """Validate and normalize inherit_flags on a single ACE dict."""
        inherit_flags = ace.get('inherit_flags')
        if isinstance(inherit_flags, str):
            inherit_flags = [inherit_flags]
            ace['inherit_flags'] = inherit_flags
        if inherit_flags is not None and not isinstance(inherit_flags, list):
            self.module.fail_json(msg='inherit_flags must be a list')
        if not inherit_flags:
            return
        invalid_flags = [f for f in inherit_flags
                         if f not in self._ALLOWED_INHERIT_FLAGS]
        if invalid_flags:
            self.module.fail_json(
                msg='Invalid inherit_flags: {0}. Allowed '
                    'values are: {1}'.format(
                        ', '.join(invalid_flags),
                        ', '.join(self._ALLOWED_INHERIT_FLAGS)))

    def _validate_ace_trustee(self, ace):
        """Validate and set defaults for trustee on a single ACE dict."""
        trustee = ace.get('trustee')
        if not trustee:
            self.module.fail_json(msg='trustee is required for each '
                                      'access_control_rights entry')
        if not isinstance(trustee, dict):
            self.module.fail_json(msg='trustee must be a dictionary')
        if 'name' not in trustee:
            self.module.fail_json(msg='trustee name is required')
        trustee.setdefault('type', 'user')
        trustee.setdefault('provider_type', 'local')
        if trustee['type'] not in self._ALLOWED_TRUSTEE_TYPES:
            self.module.fail_json(
                msg='Invalid trustee type "{0}". Allowed '
                    'values are: {1}'.format(
                        trustee['type'],
                        ', '.join(self._ALLOWED_TRUSTEE_TYPES)))

    def _validate_ace_rights_and_flags(self, ace, acl_rights_state):
        """Validate access_rights / inherit_flags list types and presence."""
        access_rights = ace.get('access_rights')
        if isinstance(access_rights, str):
            access_rights = [access_rights]
            ace['access_rights'] = access_rights
        inherit_flags = ace.get('inherit_flags')
        if isinstance(inherit_flags, str):
            inherit_flags = [inherit_flags]
            ace['inherit_flags'] = inherit_flags
        if acl_rights_state in ('add', 'replace') \
                and access_rights is None and inherit_flags is None:
            self.module.fail_json(msg='Please specify access_rights or '
                                      'inherit_flags to set ACL')
        if access_rights is not None and not isinstance(access_rights, list):
            self.module.fail_json(msg='access_rights must be a list')
        if inherit_flags is not None and not isinstance(inherit_flags, list):
            self.module.fail_json(msg='inherit_flags must be a list')

    def validate_access_control_rights(self, acl_rights, acl_rights_state):
        """Validates access control rights input object."""
        if not acl_rights:
            return
        if not isinstance(acl_rights, list):
            self.module.fail_json(msg='access_control_rights must be a list of '
                                      'ACE dictionaries or a single ACE dictionary')
        for ace in acl_rights:
            if not isinstance(ace, dict):
                self.module.fail_json(msg='Each entry in access_control_rights '
                                          'must be a dictionary')
            self._validate_ace_access_type(ace)
            self._validate_ace_inherit_flags(ace)
            self._validate_ace_trustee(ace)
            self._validate_ace_rights_and_flags(ace, acl_rights_state)

    def get_trustee_id(self, trustee_name, type, access_zone, provider):
        if type == 'user':
            return self.get_owner_id(name=trustee_name,
                                     zone=access_zone,
                                     provider=provider)['users'][0]['on_disk_user_identity']['id']
        elif type == 'group':
            group_sid = self.get_group_id(name=trustee_name,
                                          zone=access_zone,
                                          provider=provider)['groups'][0]['sid']['id']
            on_disk_id = self.get_identity_on_disk_id(sid=group_sid, zone=access_zone)
            return on_disk_id if on_disk_id else group_sid
        else:
            return self.get_wellknown_id(name=trustee_name)['wellknowns'][0]['id']

    def get_duplicated_trustee_id(self, trustee, access_zone, provider):
        """Returns duplicated trustee id for user or group"""
        if trustee['type'] == 'user':
            user = self.get_owner_id(name=trustee['name'],
                                     zone=access_zone,
                                     provider=provider)['users'][0]
            return user['uid']['id'] if user['uid']['id'] != trustee['id'] else user['sid']['id']
        else:
            group = self.get_group_id(name=trustee['name'],
                                      zone=access_zone,
                                      provider=provider)['groups'][0]
            return group['gid']['id'] if group['gid']['id'] != trustee['id'] else group['sid']['id']

    def _build_acl_permission(self, acl_rights, op):
        """Build an ACL permission object from an ACE dict."""
        acl_obj = utils.get_acl_object()
        acl_obj.op = op
        trustee_type = acl_rights['trustee'].get('type') or 'user'
        trustee_provider = acl_rights['trustee'].get('provider_type') or 'local'
        trustee_id = self.get_trustee_id(
            acl_rights['trustee']['name'], trustee_type,
            self.module.params['access_zone'], trustee_provider)
        trustee = {"name": acl_rights['trustee']['name'],
                   "id": trustee_id, "type": trustee_type}
        acl_obj.trustee = trustee
        acl_obj.accesstype = acl_rights['access_type']
        acl_obj.accessrights = acl_rights.get('access_rights') or []
        acl_obj.inherit_flags = acl_rights.get('inherit_flags') or []
        return acl_obj, trustee_type, trustee_provider

    def _build_duplicated_trustee_permission(self, acl_rights, trustee,
                                             trustee_type, trustee_provider):
        """Build a delete permission for a duplicated trustee."""
        trustee_id_duplicated = self.get_duplicated_trustee_id(
            trustee, self.module.params['access_zone'], trustee_provider)
        acl_obj = utils.get_acl_object()
        acl_obj.op = "delete"
        acl_obj.trustee = {"name": acl_rights['trustee']['name'],
                           "id": trustee_id_duplicated, "type": trustee_type}
        acl_obj.accesstype = acl_rights['access_type']
        acl_obj.accessrights = acl_rights.get('access_rights') or []
        acl_obj.inherit_flags = acl_rights.get('inherit_flags') or []
        return acl_obj

    def get_acl_permissions(self, acl_rights_list):
        """Returns ACL permissions from a list of ACE dicts."""
        try:
            permissions = []
            acl_state = self.module.params['access_control_rights_state']
            op = "delete" if acl_state == 'remove' else "add"

            for acl_rights in acl_rights_list:
                acl_obj, trustee_type, trustee_provider = \
                    self._build_acl_permission(acl_rights, op)
                permissions.append(acl_obj)

                if op == "delete" and trustee_type in ['user', 'group']:
                    dup_obj = self._build_duplicated_trustee_permission(
                        acl_rights, acl_obj.trustee,
                        trustee_type, trustee_provider)
                    permissions.append(dup_obj)

            return permissions
        except Exception as e:
            error_message = 'Error %s while retrieving ACL object instance ' % \
                            utils.determine_error(error_obj=e)
            self.module.fail_json(msg=error_message)

    def determine_error(self, error_obj):
        """Determine the error message to return"""
        if isinstance(error_obj, utils.ApiException):
            error = re.sub("[\n \"]+", ' ', str(error_obj.body))
        else:
            error = str(error_obj)
        return error

    def get_identity_on_disk_id(self, sid, zone):
        """Get the Identity Details in PowerScale"""
        try:
            resp = self.auth_api.get_mapping_identity(
                mapping_identity_id=sid,
                zone=zone).to_dict()
            for identity in resp['identities'][0]['targets']:
                if identity['on_disk']:
                    return identity['target']['id']
            return None
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = f'Failed to get the identity id for {sid} '\
                            f'in zone {zone} due to error {error_msg}'
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_owner_id(self, name, zone, provider):
        """Get the User Account Details in PowerScale"""
        try:
            resp = self.auth_api.get_auth_user(
                auth_user_id='USER:' + name,
                zone=zone, provider=provider).to_dict()
            return resp
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to get the owner id for ' \
                            '%s in zone %s and ' \
                            'provider %s due ' \
                            'to error %s' % (name, zone, provider,
                                             error_msg)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_group_id(self, name, zone, provider):
        """Get the group account details in PowerScale"""
        try:
            resp = self.auth_api.get_auth_group(
                auth_group_id='GROUP:' + name,
                zone=zone, provider=provider).to_dict()

            return resp
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to get the group id for group ' \
                            '{0} in zone {1} and ' \
                            'provider {2} due ' \
                            'to error {3}'.format(name, zone, provider,
                                                  str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_wellknown_id(self, name):
        """Get the wellknown account details in PowerScale"""
        try:
            resp = self.auth_api.get_auth_wellknowns().to_dict()
            for wellknown in resp['wellknowns']:
                if wellknown['name'].lower() == name.lower():
                    return self.auth_api.get_auth_wellknown(
                        auth_wellknown_id=wellknown['id']).to_dict()
            error_message = (f'Wellknown {name} does not exist. '
                             f'Provide valid wellknown.')
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = (f'Failed to get the wellknown id for wellknown '
                             f'{name} due to error {str(error_msg)}.')
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def is_owner_modified(self, effective_path, owner):
        """Determines if the Owner for the FS is modified"""
        try:
            if not owner:
                return False
            LOG.info('Determining if owner is modified..')
            if 'name' not in owner:
                error_message = 'Please specify a name for the owner.'
                LOG.error(error_message)
                self.module.fail_json(msg=error_message)
            owner_provider = owner.get('provider_type', 'local')

            owner_id = self.get_owner_id(
                name=owner['name'],
                zone=self.module.params['access_zone'],
                provider=owner_provider)['users'][0]['on_disk_user_identity']['id']

            acl = self.get_acl(effective_path)
            if not isinstance(acl, dict) or owner_id == acl['owner']['id']:
                return False

            LOG.info('The user ID fetched from playbook is %s and the '
                     'user ID on the file is %s', owner_id, acl['owner']['id'])
            LOG.info('Modifying owner..')
            # Story-74631-part1 Phase 5: owner change diff, computed from
            # the current ACL state before the (possibly check-mode-
            # skipped) modify_owner() call runs.
            self._merge_diff_into_result(self._build_owner_diff(
                acl['owner'].get('name'), owner['name']))
            owner_obj = {'type': 'user', 'id': owner_id, 'name': owner['name']}
            self.modify_owner(owner_obj, effective_path)
            return True

        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to determine if owner ' \
                            'is modified due to ' \
                            'error {0}'.format(str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def is_group_modified(self, effective_path, group):
        """Determines if the Group for the FS is modified"""
        try:
            if not group:
                return False
            LOG.info('Determining if group is modified..')
            if 'name' not in group:
                error_message = 'Please specify a name for the group.'
                LOG.error(error_message)
                self.module.fail_json(msg=error_message)
            group_provider = group.get('provider_type', 'local')

            group_sid = self.get_group_id(
                name=group['name'],
                zone=self.module.params['access_zone'],
                provider=group_provider)['groups'][0]['sid']['id']
            on_disk_id = self.get_identity_on_disk_id(
                sid=group_sid,
                zone=self.module.params['access_zone'])
            group_id = on_disk_id if on_disk_id else group_sid

            acl = self.get_acl(effective_path)
            if not isinstance(acl, dict) or group_id == acl['group']['id']:
                return False

            LOG.info('The group ID fetched from playbook is %s and the '
                     'group ID on the file is %s', group_id, acl['group']['id'])
            LOG.info('Modifying group..')
            # Story-74631-part1 Phase 5: group change diff, computed from
            # the current ACL state before the (possibly check-mode-
            # skipped) modify_group() call runs.
            self._merge_diff_into_result(self._build_group_diff(
                acl['group'].get('name'), group['name']))
            group_obj = {'type': 'group', 'id': group_id, 'name': group['name']}
            self.modify_group(group_obj, effective_path)
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to determine if group ' \
                            'is modified due to ' \
                            'error {0}'.format(str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def modify_owner(self, owner, effective_path):
        """Modifies the FS owner"""
        try:
            if not self.module.check_mode:
                authoritative = self._get_authoritative(owner['id'])
                permissions = self.isi_sdk.NamespaceAcl(
                    authoritative=authoritative,
                    owner=owner)
                self.namespace_api.set_acl(namespace_path=effective_path,
                                           zone=self.module.params['access_zone'],
                                           acl=True,
                                           namespace_acl=permissions)
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to modify owner ' \
                            'due to error {0}'.format(str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def modify_group(self, group, effective_path):
        """Modifies the FS group"""
        try:
            if not self.module.check_mode:
                acl = self.get_acl(effective_path)
                owner_id = acl['owner']['id'] if isinstance(acl, dict) else None
                authoritative = self._get_authoritative(owner_id)
                permissions = self.isi_sdk.NamespaceAcl(
                    authoritative=authoritative,
                    group=group)
                self.namespace_api.set_acl(namespace_path=effective_path,
                                           zone=self.module.params['access_zone'],
                                           acl=True,
                                           namespace_acl=permissions)
            return True
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to modify group ' \
                            'due to error {0}'.format(str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_quota(self, effective_path):
        """Returns the quota object"""
        try:
            quota = Quota(self.quota_api,
                          self.module).get_quota(effective_path)
            return quota
        except Exception as e:
            error_msg = self.determine_error(error_obj=e)
            error_message = 'Failed to get quota ' \
                            'due to error {0}'.format(str(error_msg))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)


def get_filesystem_parameters():
    return {
        'path': {'required': True, 'type': 'str'},
        'access_zone': {'required': False, 'type': 'str',
                        'default': 'System'},
        'owner': {'required': False, 'type': 'dict'},
        'group': {'required': False, 'type': 'dict'},
        'access_control': {'required': False, 'type': 'str'},
        'access_control_rights': {'type': 'raw'},
        'access_control_rights_state': {'required': False, 'type': 'str',
                                        'choices': ['add', 'remove', 'replace']},
        'recursive': {'required': False, 'type': 'bool',
                      'default': True},
        'recursive_force_delete': {'required': False, 'type': 'bool',
                                   'default': False},
        'quota': {'type': 'dict',
                  'options': {
                      'include_snap_data': {'type': 'bool', 'default': False},
                      'container': {'type': 'bool', 'default': False},
                      'include_data_protection_overhead': {'type': 'bool'},
                      'thresholds_on': {'type': 'str',
                                        'choices': ['app_logical_size',
                                                    'fs_logical_size',
                                                    'physical_size']},
                      'advisory_limit_size': {'type': 'int'},
                      'soft_limit_size': {'type': 'int'},
                      'hard_limit_size': {'type': 'int'},
                      'quota_state': {'type': 'str', 'choices': ['present', 'absent']},
                      'cap_unit': {'type': 'str', 'choices': ['GB', 'TB']}}},
        'state': {'required': True, 'type': 'str',
                  'choices': ['present', 'absent']},
        'list_snapshots': {'required': False, 'type': 'bool',
                           'default': False},
    }


class FilesystemExitHandler():
    def handle(self, filesystem_obj):
        if filesystem_obj.result['create_filesystem'] or filesystem_obj.result['delete_filesystem'] or \
                filesystem_obj.result['modify_filesystem'] or filesystem_obj.result['add_quota'] \
                or filesystem_obj.result['delete_quota'] or filesystem_obj.result['modify_quota'] or \
                filesystem_obj.result['modify_owner'] or filesystem_obj.result['modify_group']:
            filesystem_obj.result['changed'] = True

        # Finally update the module result!
        filesystem_obj.module.exit_json(**filesystem_obj.result)


class FilesystemDetailsHandler():
    def handle(self, filesystem_obj, filesystem_params, effective_path):
        if filesystem_params['state'] == 'present':
            filesystem_obj.result['filesystem_details'] = filesystem_obj.get_filesystem(path=effective_path)
            if filesystem_obj.result.get('filesystem_details') is None:
                filesystem_obj.result['filesystem_details'] = {}
            filesystem_obj.result['filesystem_details'].update(
                namespace_acl=filesystem_obj.get_acl(effective_path))
            filesystem_obj.result['quota_details'] = Quota(filesystem_obj.quota_api,
                                                           filesystem_obj.module).get_quota(effective_path)
            if filesystem_obj.module.params['list_snapshots']:
                filesystem_obj.result['filesystem_snapshots'] = \
                    filesystem_obj.get_filesystem_snapshots(effective_path)

        FilesystemExitHandler().handle(filesystem_obj)


class FilesystemDeleteHandler():
    def handle(self, filesystem_obj, filesystem_params, filesystem_details, effective_path):
        if filesystem_params['state'] == 'absent' and filesystem_details:
            filesystem_obj.result['delete_filesystem'] = filesystem_obj.delete_filesystem(
                effective_path,
                filesystem_params['access_zone'],
                filesystem_params['recursive_force_delete'])
        FilesystemDetailsHandler().handle(filesystem_obj, filesystem_params, effective_path)


class FilesystemDeleteQuotaHandler():
    def handle(self, filesystem_obj, filesystem_params, filesystem_details, effective_path,
               filesystem_quota, quota):
        # There is a Quota on the filesystem.
        # The user specified a Quota in the playbook to be removed.
        if filesystem_quota is not None and 'quotas' in filesystem_quota and \
                filesystem_quota['quotas'] and quota is not None and \
                filesystem_params['quota']['quota_state'] == 'absent':
            filesystem_obj.result['delete_quota'] = filesystem_obj.delete_quota(effective_path)
        FilesystemDeleteHandler().handle(
            filesystem_obj=filesystem_obj, filesystem_params=filesystem_params,
            filesystem_details=filesystem_details, effective_path=effective_path)


class FilesystemCreateQuotaHandler():
    def handle(self, filesystem_obj, filesystem_params, filesystem_details, effective_path,
               filesystem_quota, quota):
        # There is no Quota on the filesystem.
        # The user specified a Quota in the playbook to be created.
        if filesystem_quota is not None and 'quotas' in filesystem_quota \
                and not filesystem_quota['quotas'] and filesystem_details is not \
                None and quota is not None and \
                filesystem_params['quota']['quota_state'] == 'present':
            filesystem_obj.result['add_quota'] = filesystem_obj.create_quota(quota, effective_path)
        FilesystemDeleteQuotaHandler().handle(
            filesystem_obj=filesystem_obj, filesystem_params=filesystem_params,
            filesystem_details=filesystem_details, effective_path=effective_path,
            filesystem_quota=filesystem_quota, quota=quota)


class FilesystemModifyQuotaHandler():
    def handle(self, filesystem_obj, filesystem_params, filesystem_details, effective_path,
               filesystem_quota, is_quota_modified, quota):
        if filesystem_params["state"] == "present" and is_quota_modified:
            filesystem_obj.result['modify_quota'] = filesystem_obj.modify_quota(quota,
                                                                                effective_path)
        FilesystemCreateQuotaHandler().handle(
            filesystem_obj=filesystem_obj, filesystem_params=filesystem_params,
            filesystem_details=filesystem_details, effective_path=effective_path,
            filesystem_quota=filesystem_quota, quota=quota)


class FilesystemModifyACLHandler():
    def handle(self, filesystem_obj, filesystem_params, filesystem_details, effective_path,
               filesystem_quota, is_acl_modified, is_quota_modified, mode, quota):
        if filesystem_params["state"] == "present" and is_acl_modified:
            LOG.info('Modifying ACL..')
            filesystem_obj.result['modify_filesystem'] = filesystem_obj.modify_acl(effective_path, mode)
        FilesystemModifyQuotaHandler().handle(
            filesystem_obj=filesystem_obj, filesystem_params=filesystem_params,
            filesystem_details=filesystem_details, effective_path=effective_path,
            filesystem_quota=filesystem_quota,
            is_quota_modified=is_quota_modified, quota=quota)


class FilesystemCreateHandler():
    def handle(self, filesystem_obj, filesystem_params, filesystem_details, effective_path,
               filesystem_quota, is_acl_modified, is_quota_modified, mode, quota):
        if filesystem_params["state"] == "present" and not filesystem_details:
            LOG.info('Creating Filesystem...')
            filesystem_obj.result['create_filesystem'] = filesystem_obj.create_filesystem(
                path=effective_path,
                recursive=filesystem_params['recursive'],
                acl=filesystem_params['access_control'],
                acl_rights=filesystem_params['access_control_rights'],
                quota=quota,
                owner=filesystem_params['owner'],
                group=filesystem_params['group'])
        FilesystemModifyACLHandler().handle(
            filesystem_obj=filesystem_obj, filesystem_params=filesystem_params,
            filesystem_details=filesystem_details, effective_path=effective_path,
            filesystem_quota=filesystem_quota, is_acl_modified=is_acl_modified,
            is_quota_modified=is_quota_modified, mode=mode, quota=quota)


class FilesystemHandler():
    def handle(self, filesystem_obj, filesystem_params):
        quota = copy.deepcopy(filesystem_params['quota'])
        filesystem_obj.validate_input(quota)
        effective_path = filesystem_obj.determine_path()
        filesystem_details = filesystem_obj.get_filesystem(path=effective_path)
        filesystem_quota = filesystem_obj.get_quota(effective_path)

        is_acl_modified = False
        is_quota_modified = False
        mode = None
        if filesystem_details:
            is_acl_modified, mode = filesystem_obj.is_acl_modified(effective_path)
            is_quota_modified = filesystem_obj.is_quota_modified(filesystem_quota)
            filesystem_obj.result['modify_owner'] = \
                filesystem_obj.is_owner_modified(effective_path, filesystem_params['owner'])
            filesystem_obj.result['modify_group'] = \
                filesystem_obj.is_group_modified(effective_path, filesystem_params['group'])
        FilesystemCreateHandler().handle(
            filesystem_obj=filesystem_obj, filesystem_params=filesystem_params,
            filesystem_details=filesystem_details, effective_path=effective_path,
            filesystem_quota=filesystem_quota, is_acl_modified=is_acl_modified,
            is_quota_modified=is_quota_modified, mode=mode, quota=quota)


def main():
    """ Create PowerScale Filesystem object and perform action on it
        based on user input from playbook."""
    obj = FileSystem()
    FilesystemHandler().handle(obj, obj.module.params)


if __name__ == '__main__':
    main()
