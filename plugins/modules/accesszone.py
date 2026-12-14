#!/usr/bin/python
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2024, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing access zones on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: accesszone

version_added: '1.2.0'

short_description: Manages access zones on PowerScale

description:
- Managing access zones on the PowerScale storage system includes getting details of the
  access zone and modifying the smb and nfs settings.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Akash Shendge (@shenda1) <ansible.team@dell.com>
- Pavan Mudunuri (@Pavan-Mudunuri) <ansible.team@dell.com>
- Trisha Datta (@trisha-dell) <ansible.team@dell.com>

options:
  az_name:
    description:
    - The name of the access zone.
    type: str
    required: true
  path:
    description:
    - Specifies the access zone base directory path.
    type: str
  groupnet:
    description:
    - Name of the groupnet for create access zone.
    type: str
    default: groupnet0
  create_path:
    description:
    - Determines if a path is created when a path does not exist.
    type: bool
  smb:
    description:
    - Specifies the default SMB setting parameters of access zone.
    type: dict
    suboptions:
      create_permissions:
        description:
        - Sets the default source permissions to apply when a file or
          directory is created.
        type: str
        choices: [default acl, Inherit mode bits, Use create mask and mode]
        default: default acl
      directory_create_mask:
        description:
        - Specifies the C(UNIX) mask bits (octal) that are removed when a directory
          is created, restricting permissions.
        - Mask bits are applied before mode bits are applied.
        type: str
      directory_create_mode:
        description:
        - Specifies the C(UNIX) mode bits (octal) that are added when a directory is
          created, enabling permissions.
        type: str
      file_create_mask:
        description:
        - Specifies the C(UNIX) mask bits (octal) that are removed when a file is
          created, restricting permissions.
        type: str
      file_create_mode:
        description:
        - Specifies the C(UNIX) mode bits (octal) that are added when a file is
          created, enabling permissions.
        type: str
      access_based_enumeration:
        description:
        - Allows access based enumeration only on the files and folders that
          the requesting user can access.
        type: bool
      access_based_enumeration_root_only:
        description:
        - Access-based enumeration on only the root directory of the share.
        type: bool
      ntfs_acl_support:
        description:
        - Allows ACLs to be stored and edited from SMB clients.
        type: bool
      oplocks:
        description:
        - An oplock allows clients to provide performance improvements by
          using locally-cached information.
        type: bool

  nfs:
    description:
    - Specifies the default NFS setting parameters of access zone.
    type: dict
    suboptions:
      commit_asynchronous:
        description:
        - Set to C(true) if NFS commit requests execute asynchronously.
        type: bool
      nfsv4_domain:
        description:
        - Specifies the domain or realm through which users and groups are
          associated.
        type: str
      nfsv4_allow_numeric_ids:
        description:
        - If C(true), sends owners and groups as UIDs and GIDs when look up
          fails or if the I(nfsv4_no_name) property is set to 1.
        type: bool
      nfsv4_no_domain:
        description:
        - If C(true), sends owners and groups without a domain name.
        type: bool
      nfsv4_no_domain_uids:
        description:
        - If C(true), sends UIDs and GIDs without a domain name.
        type: bool
      nfsv4_no_names:
        description:
        - If C(true), sends owners and groups as UIDs and GIDs.
        type: bool
  provider_state:
    description:
    - Defines whether the auth providers should be added or removed from access zone.
    - If I(auth_providers) are given, then I(provider_state) should also be specified.
    - C(add) - indicates that the auth providers should be added to the access zone.
    - C(remove) - indicates that auth providers should be removed from the access zone.
    choices: [add, remove]
    type: str
    required: false
  auth_providers:
    description:
    - Specifies the auth providers which need to be added or removed from access zone.
    - If I(auth_providers) are given, then I(provider_state) should also be specified.
    type: list
    elements: dict
    suboptions:
      provider_name:
        description:
        - Specifies the auth provider name which needs to be added or removed from access zone.
        type: str
        required: true
      provider_type:
        description:
        - Specifies the auth provider type which needs to be added or removed from access zone.
        choices: ['local', 'file', 'ldap', 'ads', 'nis']
        type: str
        required: true
      priority:
        description:
        - Specifies the order of priority of the auth provider which needs to be added to access zone.
        - C(1) denotes the topmost priority.
        - If I(priority) is not provided, authentication provider will have lowest priority.
        type: int
  state:
    description:
    - Defines whether the access zone should exist or not.
    - C(present) - indicates that the access zone should exist on the system.
    - C(absent) - indicates that the access zone should not exist on the system.
    choices: ['present', 'absent']
    type: str
    required: true

notes:
- Built-in System zone cannot be deleted.
- When access zone is deleted, all associated authentication providers remain available to other zones,
  the IP addresses are not reassigned to other zones.
- When access zone is deleted, SMB shares, NFS exports, and HDFS data paths are deleted,
  the directories and data still exist, and  new shares, exports, or paths can be mapped in another access zone.
attributes:
  check_mode:
    description: Runs task to validate without performing action on the target machine.
    support: full
  diff_mode:
    description: Runs the task to report the changes made or to be made.
    support: full
'''

EXAMPLES = r'''
- name: Get details of access zone including smb and nfs settings
  dellemc.powerscale.accesszone:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    az_name: "{{access zone}}"
    state: "present"

- name: Modify smb settings of access zone
  dellemc.powerscale.accesszone:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    az_name: "{{access zone}}"
    state: "present"
    smb:
      create_permissions: 'default acl'
      directory_create_mask: '777'
      directory_create_mode: '700'
      file_create_mask: '700'
      file_create_mode: '100'
      access_based_enumeration: true
      access_based_enumeration_root_only: false
      ntfs_acl_support: true
      oplocks: true

- name: Modify nfs settings of access zone
  dellemc.powerscale.accesszone:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    az_name: "{{access zone}}"
    state: "present"
    nfs:
      commit_asynchronous: false
      nfsv4_allow_numeric_ids: false
      nfsv4_domain: 'localhost'
      nfsv4_no_domain: false
      nfsv4_no_domain_uids: false
      nfsv4_no_names: false

- name: Modify smb and nfs settings of access zone
  dellemc.powerscale.accesszone:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    az_name: "{{access zone}}"
    state: "present"
    smb:
      create_permissions: 'default acl'
      directory_create_mask: '777'
      directory_create_mode: '700'
      file_create_mask: '700'
      file_create_mode: '100'
      access_based_enumeration: true
      access_based_enumeration_root_only: false
      ntfs_acl_support: true
      oplocks: true
    nfs:
      commit_asynchronous: false
      nfsv4_allow_numeric_ids: false
      nfsv4_domain: 'localhost'
      nfsv4_no_domain: false
      nfsv4_no_domain_uids: false
      nfsv4_no_names: false

- name: Add Auth Providers to the access zone
  dellemc.powerscale.accesszone:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    az_name: "{{access zone}}"
    provider_state: "add"
    auth_providers:
      - provider_name: "System"
        provider_type: "file"
        priority: 3
      - provider_name: "ldap-prashant"
        provider_type: "ldap"
    state: "present"

- name: Remove Auth Providers from the  access zone
  dellemc.powerscale.accesszone:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    az_name: "{{access zone}}"
    provider_state: "remove"
    auth_providers:
      - provider_name: "System"
        provider_type: "file"
    state: "present"

- name: Create New Access Zone
  dellemc.powerscale.accesszone:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    az_name: "{{access zone}}"
    path: "/ifs/test_dir"
    groupnet: "groupnet1"
    create_path: true
    provider_state: "add"
    auth_providers:
      - provider_name: "System"
        provider_type: "file"
    state: "present"

- name: Delete Access Zone
  dellemc.powerscale.accesszone:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    az_name: "sample_name"
    state: "absent"
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool
    sample: "false"

smb_modify_flag:
    description: Whether or not the default SMB settings of access zone has
                 changed.
    returned: on success
    type: bool
    sample: "false"

nfs_modify_flag:
    description: Whether or not the default NFS settings of access zone has
                 changed.
    returned: on success
    type: bool
    sample: "false"

access_zone_modify_flag:
    description: Whether auth providers linked to access zone has changed.
    returned: on success
    type: bool
    sample: "false"

access_zone_details:
    description: The access zone details.
    returned: When access zone exists
    type: complex
    contains:
        Zones:
            description: Specifies the properties of Zone.
            type: list
            contains:
                name:
                    description: Specifies the access zone name.
                    type: str
                auth_providers:
                    description: Specifies the list of authentication providers available on this access zone.
                    type: list
                ifs_restricted:
                    description: Specifies a list of users and groups that have read and write access to /ifs.
                    type: list
                zone_id:
                    description: Specifies the access zone ID on the system.
                    type: int
                groupnet:
                    description: Groupnet identifier.
                    type: str
                user_mapping_rules:
                    description: Specifies the current ID mapping rules.
                    type: list
                system_provider:
                    description: Specifies the system provider for the access zone.
                    type: str
                alternate_system_provider:
                    description: Specifies an alternate system provider.
                    type: str
        nfs_settings:
            description: NFS settings of access zone
            type: complex
            contains:
                export_settings:
                    description: Default values for NFS exports
                    type: complex
                    contains:
                        commit_asynchronous:
                            description: Set to C(true) if NFS commit requests execute asynchronously
                            type: bool
                zone_settings:
                    description: NFS server settings for this zone
                    type: complex
                    contains:
                        nfsv4_domain:
                            description: Specifies the domain or realm through which
                                         users and groups are associated
                            type: str
                        nfsv4_allow_numeric_ids:
                            description: If C(true), sends owners and groups as UIDs and GIDs when
                                         look up fails or if the 'nfsv4_no_name' property
                                         is set to 1
                            type: bool
                        nfsv4_no_domain:
                            description: If C(true), sends owners and groups without a domain name
                            type: bool
                        nfsv4_no_domain_uids:
                            description: If C(true), sends UIDs and GIDs without a domain name
                            type: bool
                        nfsv4_no_names:
                            description: If C(true), sends owners and groups as UIDs and GIDs
                            type: bool
        smb_settings:
            description: SMB settings of access zone
            type: complex
            contains:
                directory_create_mask_octal:
                    description: UNIX mask bits for directory in octal format
                    type: str
                directory_create_mode_octal:
                     description: UNIX mode bits for directory in octal format
                     type: str
                file_create_mask_octal:
                    description: UNIX mask bits for file in octal format
                    type: str
                file_create_mode_octal:
                     description: UNIX mode bits for file in octal format
                     type: str
    sample:
        {"nfs_settings": {"export_settings": {
                "all_dirs": false,
                "block_size": 8192,
                "can_set_time": true,
                "case_insensitive": false,
                "case_preserving": true,
                "chown_restricted": false,
                "commit_asynchronous": false,
                "directory_transfer_size": 131072,
                "encoding": "DEFAULT",
                "link_max": 32767,
                "map_all": null,
                "map_failure": {
                    "enabled": false,
                    "primary_group": {
                        "id": null,
                        "name": null,
                        "type": null
                    },
                    "secondary_groups": [],
                    "user": {
                        "id": "USER:nobody",
                        "name": null,
                        "type": null
                    }
                },
                "map_full": true,
                "map_lookup_uid": false,
                "map_non_root": {
                    "enabled": false,
                    "primary_group": {
                        "id": null,
                        "name": null,
                        "type": null
                    },
                    "secondary_groups": [],
                    "user": {
                        "id": "USER:nobody",
                        "name": null,
                        "type": null
                    }
                },
                "map_retry": true,
                "map_root": {
                    "enabled": true,
                    "primary_group": {
                        "id": null,
                        "name": null,
                        "type": null
                    },
                    "secondary_groups": [],
                    "user": {
                        "id": "USER:nobody",
                        "name": null,
                        "type": null
                    }
                },
                "max_file_size": 9223372036854775807,
                "name_max_size": 255,
                "no_truncate": false,
                "read_only": false,
                "read_transfer_max_size": 1048576,
                "read_transfer_multiple": 512,
                "read_transfer_size": 131072,
                "readdirplus": true,
                "readdirplus_prefetch": 10,
                "return_32bit_file_ids": false,
                "security_flavors": ["unix"],
                "setattr_asynchronous": false,
                "snapshot": "-",
                "symlinks": true,
                "time_delta": 1e-09,
                "write_datasync_action": "DATASYNC",
                "write_datasync_reply": "DATASYNC",
                "write_filesync_action": "FILESYNC",
                "write_filesync_reply": "FILESYNC",
                "write_transfer_max_size": 1048576,
                "write_transfer_multiple": 512,
                "write_transfer_size": 524288,
                "write_unstable_action": "UNSTABLE",
                "write_unstable_reply": "UNSTABLE",
                "zone": "System"},
                "zone_settings": {
                    "nfsv4_allow_numeric_ids": true,
                    "nfsv4_domain": "localhost",
                    "nfsv4_no_domain": false,
                    "nfsv4_no_domain_uids": true,
                    "nfsv4_no_names": false,
                    "nfsv4_replace_domain": true,
                    "zone": null
                }},
            "smb_settings": {
                "access_based_enumeration": false,
                "access_based_enumeration_root_only": false,
                "allow_delete_readonly": false,
                "allow_execute_always": false,
                "ca_timeout": 120,
                "ca_write_integrity": "write-read-coherent",
                "change_notify": "norecurse",
                "continuously_available": null,
                "create_permissions": "default acl",
                "csc_policy": null,
                "directory_create_mask": 448,
                "directory_create_mask_octal": "700",
                "directory_create_mode": 0,
                "directory_create_mode_octal": "0",
                "file_create_mask": 448,
                "file_create_mask_octal": "700",
                "file_create_mode": 64,
                "file_create_mode_octal": "100",
                "file_filter_extensions": [],
                "file_filter_type": "deny",
                "file_filtering_enabled": false,
                "hide_dot_files": false,
                "host_acl": [],
                "impersonate_guest": "never",
                "impersonate_user": "",
                "ntfs_acl_support": true,
                "oplocks": true,
                "smb3_encryption_enabled": false,
                "sparse_file": false,
                "strict_ca_lockout": true,
                "strict_flush": true,
                "strict_locking": false,
                "zone": null
                },
            "zones": [{
                "alternate_system_provider": "lsa-file-provider:System",
                "auth_providers": ["lsa-ldap-provider:ansildap"],
                "cache_entry_expiry": 14400,
                "create_path": null,
                "force_overlap": null,
                "groupnet": "groupnet0",
                "home_directory_umask": 63,
                "id": "System",
                "ifs_restricted": [],
                "map_untrusted": "",
                "name": "System",
                "negative_cache_entry_expiry": 60,
                "netbios_name": "",
                "path": "/ifs",
                "skeleton_directory": "/usr/share",
                "system": true,
                "system_provider": "lsa-file-provider:System",
                "user_mapping_rules": [
                    "test_user_13 ++ test_user_15 [user]",
                    "test_user_14 => test_user []",
                    "test_user_13 ++ test_user_15 [user]",
                    "test_user_12 &= test_user_13 []"
                ],
                "zone_id": 1}]}
diff:
    description: The before/after state of the parameters that changed,
        returned when diff mode is enabled (C(--diff)). Secret (C(no_log))
        parameters, and any other sensitive values documented as excluded
        for this module, are never included.
    returned: When diff mode is active and a change is detected.
    type: dict
    contains:
        before:
            description: The state of the changed parameters before the
                operation (empty for a create).
            type: dict
        after:
            description: The state of the changed parameters after the
                operation, or the desired values under check mode (empty
                for a delete).
            type: dict
    sample: {
        "before": {},
        "after": {}
    }
'''
from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import check_diff_utils
import copy
LOG = utils.get_logger('accesszone')
OCTAL_FORMAT = "{0:o}"
FIRST_KEY_MOD_MSG = "First Key Modification %s"


class AccessZone(object):
    """Class with access zone operations"""

    def __init__(self):
        """ Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_accesszone_parameters())

        required_together = [['auth_providers', 'provider_state']]

        # initialize the Ansible module
        # Story-74631-part1 Phase 3 (ER FR-3.3): check mode enabled so
        # --check validates compliance without mutating the cluster.
        self.module = AnsibleModule(
            argument_spec=self.module_params,
            supports_check_mode=True,
            required_together=required_together
        )

        PREREQS_VALIDATE = utils.validate_module_pre_reqs(self.module.params)
        if PREREQS_VALIDATE \
                and not PREREQS_VALIDATE["all_packages_found"]:
            self.module.fail_json(
                msg=PREREQS_VALIDATE["error_message"])

        self.api_client = utils.get_powerscale_connection(self.module.params)
        self.api_instance = utils.isi_sdk.ZonesApi(self.api_client)
        self.api_protocol = utils.isi_sdk.ProtocolsApi(self.api_client)
        self.api_auth = utils.isi_sdk.AuthApi(self.api_client)
        LOG.info('Got the isi_sdk instance for authorization on to PowerScale')
        check_mode_msg = f'Check mode flag is {self.module.check_mode}'
        LOG.info(check_mode_msg)

    def get_details(self, name):
        """ Get access zone details"""
        try:
            nfs_settings = {}
            api_response = self.api_instance.get_zone(name).to_dict()
            nfs_export_settings = self.api_protocol.get_nfs_settings_export(
                zone=name).to_dict()
            nfs_export_settings['export_settings'] = nfs_export_settings[
                'settings']
            del nfs_export_settings['settings']
            nfs_zone_settings = self.api_protocol.get_nfs_settings_zone(
                zone=name).to_dict()
            nfs_zone_settings['zone_settings'] = nfs_zone_settings['settings']
            del nfs_zone_settings['settings']

            nfs_settings['nfs_settings'] = nfs_export_settings
            nfs_settings['nfs_settings'].update(nfs_zone_settings)

            api_response.update(nfs_settings)
            smb_settings = self.api_protocol.get_smb_settings_share(
                zone=name).to_dict()
            smb_settings['settings']['directory_create_mask_octal'] = \
                OCTAL_FORMAT.format(smb_settings['settings']
                                    ['directory_create_mask'])
            smb_settings['settings']['directory_create_mode_octal'] = \
                OCTAL_FORMAT.format(smb_settings['settings']
                                    ['directory_create_mode'])
            smb_settings['settings']['file_create_mask_octal'] = \
                OCTAL_FORMAT.format(smb_settings['settings']
                                    ['file_create_mask'])
            smb_settings['settings']['file_create_mode_octal'] = \
                OCTAL_FORMAT.format(smb_settings['settings']
                                    ['file_create_mode'])
            smb_settings['smb_settings'] = smb_settings['settings']
            del smb_settings['settings']
            api_response.update(smb_settings)
            return api_response
        except utils.ApiException as e:
            if str(e.status) == '404':
                error_message = "Access zone {0} details are not found".\
                    format(name)
                LOG.info(error_message)
                return None
            else:
                error_msg = utils.determine_error(error_obj=e)
                error_message = 'Get details of access zone {0} failed with ' \
                                'error: {1}'.format(name, error_msg)
                LOG.error(error_message)
                self.module.fail_json(msg=error_message)
        except Exception as e:
            error_message = 'Get details of access zone {0} failed with ' \
                            'error: {1}'.format(name, str(e))
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def is_smb_modification_required(self, smb_playbook, access_zone_details):
        """ Check if default smb settings of access zone needs to be modified
        """
        # Convert octal parameters to decimal for comparison
        try:
            if 'directory_create_mask' in smb_playbook and \
                    smb_playbook['directory_create_mask'] is not None:
                smb_playbook['directory_create_mask'] = int(
                    smb_playbook['directory_create_mask'], 8)
            if 'directory_create_mode' in smb_playbook and \
                    smb_playbook['directory_create_mode'] is not None:
                smb_playbook['directory_create_mode'] = int(
                    smb_playbook['directory_create_mode'], 8)
            if 'file_create_mask' in smb_playbook and \
                    smb_playbook['file_create_mask'] is not None:
                smb_playbook['file_create_mask'] = int(
                    smb_playbook['file_create_mask'], 8)
            if 'file_create_mode' in smb_playbook and \
                    smb_playbook['file_create_mode'] is not None:
                smb_playbook['file_create_mode'] = int(
                    smb_playbook['file_create_mode'], 8)
        except Exception as e:
            error_msg = utils.determine_error(error_obj=e)
            error_message = 'Conversion from octal to decimal failed with ' \
                            'error: {0}'.format(error_msg)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

        for key in smb_playbook.keys():
            if smb_playbook[key] != access_zone_details['smb_settings'][key]:
                LOG.info(FIRST_KEY_MOD_MSG, key)
                return True
        return False

    def smb_modify(self, name, smb):
        """ Modify smb settings of access zone

        Story-74631-part1 Phase 3 (ER FR-3.3): the write call is skipped in
        check mode so that --check never mutates the cluster.
        """
        try:
            if not self.module.check_mode:
                self.api_protocol.update_smb_settings_share(smb, zone=name)
            LOG.info("Modification Successful")
            return True
        except Exception as e:
            error_msg = utils.determine_error(error_obj=e)
            error_message = 'Modify SMB share settings of access zone {0} ' \
                'failed with error: {1}'.format(name, error_msg)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def is_nfs_modification_required(self, nfs_playbook, access_zone_details):
        """ Check if default nfs settings of access zone needs to be modified
         """
        nfs_export_flag = False
        nfs_zone_flag = False

        for key in nfs_playbook.keys():
            if key in access_zone_details['nfs_settings']['export_settings'].\
                    keys():
                if nfs_playbook[key] != access_zone_details['nfs_settings'][
                        'export_settings'][key]:
                    LOG.info(FIRST_KEY_MOD_MSG, key)
                    nfs_export_flag = True

        for key in nfs_playbook.keys():
            if key in access_zone_details['nfs_settings']['zone_settings'].\
                    keys():
                if nfs_playbook[key] != access_zone_details['nfs_settings'][
                        'zone_settings'][key]:
                    LOG.info(FIRST_KEY_MOD_MSG, key)
                    nfs_zone_flag = True

        return nfs_export_flag, nfs_zone_flag

    def _build_nfs_zone_dict(self, nfs):
        """Build NFS zone settings dict from playbook params."""
        nfs_zone_dict = {}
        zone_keys = ['nfsv4_domain', 'nfsv4_allow_numeric_ids',
                     'nfsv4_no_domain', 'nfsv4_no_domain_uids',
                     'nfsv4_no_names']
        for key in zone_keys:
            if key in nfs:
                nfs_zone_dict[key] = nfs[key]
        return nfs_zone_dict

    def nfs_modify(self, name, nfs, nfs_export_flag, nfs_zone_flag):
        """ Modify nfs settings of access zone

        Story-74631-part1 Phase 3 (ER FR-3.3): both write calls are skipped
        in check mode so that --check never mutates the cluster.
        """
        nfs_export_dict = {}
        nfs_zone_dict = {}

        if nfs_export_flag and 'commit_asynchronous' in nfs:
            nfs_export_dict['commit_asynchronous'] = nfs[
                'commit_asynchronous']

        if nfs_zone_flag:
            nfs_zone_dict = self._build_nfs_zone_dict(nfs)

        try:
            if nfs_export_flag and not self.module.check_mode:
                self.api_protocol.update_nfs_settings_export(nfs_export_dict,
                                                             zone=name)

            if nfs_zone_flag and not self.module.check_mode:
                self.api_protocol.update_nfs_settings_zone(nfs_zone_dict,
                                                           zone=name)
            return True
        except Exception as e:
            error_msg = utils.determine_error(error_obj=e)
            error_message = 'Modify NFS export settings of access zone {0} ' \
                            'failed with error: {1}'.format(name, error_msg)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def unique_auth_providers(self, existing_items, new_items):
        final_list = copy.deepcopy(existing_items)
        for key in new_items:
            if new_items[key] not in existing_items:
                final_list.append(new_items[key])
        return final_list

    def reorder_auth_providers(self, updated_auth_providers_list, new_auth_providers, no_priority_list):
        final_auth_provider_list = []
        for key in new_auth_providers:
            if new_auth_providers[key] in updated_auth_providers_list and \
                    key <= len(self.unique_auth_providers(existing_items=updated_auth_providers_list,
                                                          new_items=new_auth_providers)) + len(no_priority_list):
                updated_auth_providers_list.remove(new_auth_providers[key])
        sorted_providers_by_priority = sorted(new_auth_providers.items(), key=lambda x: x[0])
        index = 0
        index1 = 0

        for provider in no_priority_list:
            if provider not in updated_auth_providers_list:
                updated_auth_providers_list.append(provider)

        for index in range(len(updated_auth_providers_list) + len(new_auth_providers)):
            if index + 1 in new_auth_providers:
                final_auth_provider_list.append(new_auth_providers[index + 1])
            elif index + 1 not in new_auth_providers and index1 < len(updated_auth_providers_list):
                final_auth_provider_list.append(updated_auth_providers_list[index1])
                index1 = index1 + 1

        for index in new_auth_providers:
            if new_auth_providers[index] not in final_auth_provider_list:
                final_auth_provider_list.append(new_auth_providers[index])
        return final_auth_provider_list

    def add_auth_providers_to_access_zone(self, name, auth_providers, existing_auth_providers, result=None):
        """ Add auth providers to access zone

        Story-74631-part1 Phase 3/6 (ER FR-3.3): the update_zone write call
        is skipped in check mode; when diff mode is enabled the before/after
        auth_providers list is merged into result['diff'].
        """
        try:
            updated_auth_providers_list = copy.deepcopy(existing_auth_providers)
            add_auth_providers_required = False
            provider_summary = self.api_auth.get_providers_summary()
            all_providers = provider_summary.provider_instances
            new_auth_providers = {}
            no_priority_list = []
            for i in range(len(auth_providers)):
                provider = [provider.id for provider in all_providers
                            if provider.name == auth_providers[i]['provider_name'] and
                            provider.type == auth_providers[i]['provider_type']]
                if not provider:
                    error_message = 'Provider: {0} of type: {1} does not exist'.format(
                        auth_providers[i]['provider_name'], auth_providers[i]['provider_type'])
                    LOG.error(error_message)
                    self.module.fail_json(msg=error_message)
                if auth_providers[i]['priority'] is None and provider[0] not in no_priority_list:
                    no_priority_list.append(provider[0])
                else:
                    new_auth_providers[auth_providers[i]['priority']] = provider[0]
            final_provider_list = self.reorder_auth_providers(new_auth_providers=new_auth_providers,
                                                              updated_auth_providers_list=existing_auth_providers,
                                                              no_priority_list=no_priority_list)
            if final_provider_list != updated_auth_providers_list:
                add_auth_providers_required = True
            if not add_auth_providers_required:
                return False
            if result is not None and self.module._diff:
                diff = check_diff_utils.compute_diff(
                    {'auth_providers': existing_auth_providers},
                    {'auth_providers': final_provider_list})
                result['diff']['before'].update(diff['before'])
                result['diff']['after'].update(diff['after'])
            if not self.module.check_mode:
                update_zone = utils.isi_sdk.Zone(auth_providers=final_provider_list)
                self.api_instance.update_zone(zone=update_zone, zone_id=name)
            return True
        except Exception as e:
            error_msg = utils.determine_error(error_obj=e)
            error_message = 'Add auth providers to access zone {0} ' \
                            'failed with error: {1}'.format(name, error_msg)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def remove_auth_providers_to_access_zone(self, name, auth_providers, existing_auth_providers, result=None):
        """ Remove auth providers from access zone

        Story-74631-part1 Phase 3/6 (ER FR-3.3): the update_zone write call
        is skipped in check mode; when diff mode is enabled the before/after
        auth_providers list is merged into result['diff'].
        """
        try:
            original_auth_providers_list = copy.deepcopy(existing_auth_providers)
            updated_auth_providers_list = existing_auth_providers
            remove_auth_providers_required = False
            provider_summary = self.api_auth.get_providers_summary()
            all_providers = provider_summary.provider_instances
            for i in range(len(auth_providers)):
                provider = [provider.id for provider in all_providers
                            if provider.name == auth_providers[i]['provider_name'] and
                            provider.type == auth_providers[i]['provider_type']]
                if not provider:
                    error_message = 'Provider: {0} of type: {1}' \
                                    ' does not exist'.format(auth_providers[i]['provider_name'], auth_providers[i]['provider_type'])
                    LOG.error(error_message)
                    self.module.fail_json(msg=error_message)
                if provider[0] in updated_auth_providers_list:
                    remove_auth_providers_required = True
                    updated_auth_providers_list.remove(provider[0])
            if not remove_auth_providers_required:
                return False
            if result is not None and self.module._diff:
                diff = check_diff_utils.compute_diff(
                    {'auth_providers': original_auth_providers_list},
                    {'auth_providers': updated_auth_providers_list})
                result['diff']['before'].update(diff['before'])
                result['diff']['after'].update(diff['after'])
            if not self.module.check_mode:
                update_zone = utils.isi_sdk.Zone(auth_providers=updated_auth_providers_list)
                self.api_instance.update_zone(zone=update_zone, zone_id=name)
            return True
        except Exception as e:
            error_msg = utils.determine_error(error_obj=e)
            error_message = 'Remove auth providers to access zone {0} ' \
                            'failed with error: {1}'.format(name, error_msg)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def construct_az_params(self, az_params):
        az_params_create = {}
        az_params_create['auth_providers'] = []

        az_params_create['name'] = az_params['az_name']
        az_params_create['groupnet'] = az_params['groupnet']

        # force_overlap flag is defaulted to true,
        # since this parameter is required to be true for access zone creation.
        az_params_create['force_overlap'] = True
        az_params_create['path'] = az_params['path']

        if az_params['auth_providers']:
            for providers in az_params['auth_providers']:
                if providers['provider_type']:
                    az_params_create['auth_providers'].append(providers['provider_type'] + ":" + providers['provider_name'])
        if az_params['create_path']:
            az_params_create['create_path'] = True
        return az_params_create

    def create_access_zone(self, access_zone_params):
        """Create access zone.

        Story-74631-part1 Phase 3 (ER FR-3.3): the create_zone write call is
        skipped in check mode so that --check never mutates the cluster.
        """
        try:
            if not self.module.check_mode:
                self.api_instance.create_zone(access_zone_params)
            return True
        except Exception as e:
            error_msg = utils.determine_error(error_obj=e)
            error_message = 'Creation of access zone %s ' \
                'failed with error: %s' % (access_zone_params['name'], error_msg)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def delete_access_zone(self, name=None):
        """Delete access zone.

        Story-74631-part1 Phase 3 (ER FR-3.3): the delete_zone write call is
        skipped in check mode so that --check never mutates the cluster.
        """
        try:
            if not self.module.check_mode:
                self.api_instance.delete_zone(zone_id=name)
            return True
        except Exception as e:
            error_msg = f'Failed to delete access zone: {utils.determine_error(e)}'
            LOG.error(error_msg)
            self.module.fail_json(msg=error_msg)

    def validate_input(self, az_params):
        if not az_params['path']:
            error_message = 'Provide a valid path to create an access zone'
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def _handle_provider_state(self, name, provider_state, auth_providers, access_zone_details, result=None):
        """Handle add/remove of auth providers and return modify flag."""
        existing_auth_providers = access_zone_details['zones'][0]['auth_providers']
        if provider_state == 'add':
            flag = self.add_auth_providers_to_access_zone(name, auth_providers, existing_auth_providers, result=result)
            LOG.info("added auth providers to access zone")
            return flag
        flag = self.remove_auth_providers_to_access_zone(name, auth_providers, existing_auth_providers, result=result)
        LOG.info("removed auth providers from access zone")
        return flag

    def _handle_smb_nfs(self, name, smb, nfs, access_zone_details, result):
        """Handle SMB and NFS modification checks and updates.

        Story-74631-part1 Phase 6 (ER FR-6, FR-7): when diff mode is
        enabled, the differing SMB/NFS keys are merged into result['diff'].
        """
        no_log_params = check_diff_utils.no_log_keys(self.module_params)

        if smb is not None:
            self._handle_smb(name, smb, access_zone_details, result, no_log_params)

        if nfs is not None:
            self._handle_nfs(name, nfs, access_zone_details, result, no_log_params)

    def _merge_diff(self, result, before, after, no_log_params):
        """Merge the keys that differ between before and after into result['diff']."""
        diff = check_diff_utils.compute_diff(before, after, exclude_keys=no_log_params)
        result['diff']['before'].update(diff['before'])
        result['diff']['after'].update(diff['after'])

    def _handle_smb(self, name, smb, access_zone_details, result, no_log_params):
        """Modify the SMB settings of the access zone when they differ."""
        smb_modify_flag = self.is_smb_modification_required(smb, access_zone_details)
        LOG.info("SMB modification flag %s", smb_modify_flag)
        if not smb_modify_flag:
            return
        if self.module._diff:
            before_smb = {k: access_zone_details['smb_settings'].get(k) for k in smb}
            self._merge_diff(result, before_smb, smb, no_log_params)
        result['smb_modify_flag'] = self.smb_modify(name, smb)

    def _handle_nfs(self, name, nfs, access_zone_details, result, no_log_params):
        """Modify the NFS export/zone settings of the access zone when they differ."""
        nfs_export_flag, nfs_zone_flag = self.is_nfs_modification_required(nfs, access_zone_details)
        LOG.info("NFS modification flag %s %s", nfs_export_flag, nfs_zone_flag)
        if not (nfs_export_flag or nfs_zone_flag):
            return
        if self.module._diff:
            before_nfs, after_nfs = self._nfs_diff_values(nfs, access_zone_details)
            self._merge_diff(result, before_nfs, after_nfs, no_log_params)
        result['nfs_modify_flag'] = self.nfs_modify(name, nfs, nfs_export_flag, nfs_zone_flag)

    @staticmethod
    def _nfs_diff_values(nfs, access_zone_details):
        """Return the current and desired values of the NFS keys known to the access zone."""
        export_settings = access_zone_details['nfs_settings']['export_settings']
        zone_settings = access_zone_details['nfs_settings']['zone_settings']
        before_nfs = {}
        after_nfs = {}
        for key in nfs:
            if key in export_settings:
                before_nfs[key] = export_settings[key]
                after_nfs[key] = nfs[key]
            elif key in zone_settings:
                before_nfs[key] = zone_settings[key]
                after_nfs[key] = nfs[key]
        return before_nfs, after_nfs

    def perform_module_operation(self):
        """
        Perform different actions on access zone module based on parameters
        chosen in playbook
        """
        name = self.module.params['az_name']
        state = self.module.params['state']
        smb = self.module.params['smb']
        nfs = self.module.params['nfs']
        provider_state = self.module.params['provider_state']
        auth_providers = self.module.params['auth_providers']
        az_params = self.module.params

        result = dict(
            changed=False,
            smb_modify_flag=False,
            nfs_modify_flag=False,
            access_zone_modify_flag=False,
            access_zone_details=''
        )

        # Story-74631-part1 Phase 6 (ER FR-6, FR-7): diff is only populated
        # when diff mode is requested, and only ever contains the keys that
        # actually differ between the current and desired state.
        if self.module._diff:
            result['diff'] = {'before': {}, 'after': {}}

        no_log_params = check_diff_utils.no_log_keys(self.module_params)

        access_zone_details = self.get_details(name)

        if state == 'present' and not access_zone_details:
            access_zone_details = self._create_zone(
                name, az_params, access_zone_details, result, no_log_params)

        if state == 'present' and provider_state in ('add', 'remove') and access_zone_details:
            access_zone_details = self._update_providers(
                name, provider_state, auth_providers, access_zone_details, result)

        if state == 'absent' and access_zone_details:
            self._delete_zone(name, access_zone_details, result, no_log_params)

        if state == 'present' and access_zone_details:
            self._handle_smb_nfs(name, smb, nfs, access_zone_details, result)

        result['access_zone_details'] = access_zone_details
        self._refresh_if_changed(name, result)
        self.module.exit_json(**result)

    def _update_providers(self, name, provider_state, auth_providers, access_zone_details, result):
        """Add or remove auth providers and return the (refreshed) access zone details."""
        result['access_zone_modify_flag'] = self._handle_provider_state(
            name, provider_state, auth_providers, access_zone_details, result=result)
        if not self.module.check_mode:
            return self.get_details(name)
        return access_zone_details

    def _delete_zone(self, name, access_zone_details, result, no_log_params):
        """Delete the access zone, recording the diff when diff mode is on."""
        if self.module._diff:
            self._merge_diff(result, access_zone_details, {}, no_log_params)
        result['changed'] = self.delete_access_zone(name)

    def _refresh_if_changed(self, name, result):
        """Re-read the access zone details and set changed when any change was made."""
        if result['smb_modify_flag'] or result['nfs_modify_flag'] or \
                result['access_zone_modify_flag'] or result['changed']:
            result['access_zone_details'] = self.get_details(name)
            result['changed'] = True

    def _create_zone(self, name, az_params, access_zone_details, result, no_log_params):
        """Create the access zone and return its details.

        In check mode the current (absent) details are returned unchanged.
        """
        self.validate_input(az_params)
        access_zone_params = self.construct_az_params(az_params)
        result['changed'] = self.create_access_zone(access_zone_params)
        if self.module._diff:
            self._merge_diff(result, {}, access_zone_params, no_log_params)
        # Story-74631-part1 Phase 3 (ER FR-3.3): in check mode the zone
        # was not actually created, so re-fetching would be a no-op GET
        # against a zone that still does not exist; skip it to avoid
        # masking the simulated state with a (still absent) real lookup.
        if not self.module.check_mode:
            return self.get_details(name)
        return access_zone_details


def get_accesszone_parameters():
    """This method provide parameter required for the ansible access zone
    modules on PowerScale"""
    return dict(
        az_name=dict(required=True, type='str'),
        path=dict(required=False, type='str'),
        groupnet=dict(required=False, type='str', default='groupnet0'),
        create_path=dict(required=False, type='bool'),
        smb=dict(required=False, type='dict'),
        nfs=dict(required=False, type='dict'),
        provider_state=dict(required=False, type='str', choices=['add', 'remove']),
        auth_providers=dict(required=False, type='list', elements='dict', options=dict(
            provider_name=dict(type='str', required=True),
            provider_type=dict(type='str', required=True, choices=['local', 'file', 'ldap', 'ads', 'nis']),
            priority=dict(type='int')
        )),
        state=dict(required=True, type='str', choices=['present', 'absent'])
    )


def main():
    """ Create PowerScale access zone object and perform action on it
        based on user input from playbook"""
    obj = AccessZone()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
