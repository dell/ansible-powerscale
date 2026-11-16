#!/usr/bin/python
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing cluster services on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: cluster_services
version_added: '4.0.0'
short_description: Manage cluster services on a PowerScale Storage System
description:
- Managing cluster services on a PowerScale system includes enabling or disabling
  the NFS, SMB, S3, HDFS, Antivirus, NDMP, SNMP, FTP, SyncIQ and Apache2 (HTTP)
  services, and retrieving the current status of all 15 cluster services.
- When no service parameters are provided, the module retrieves the current state
  of all services (facts gathering).
- Five services (isi_esrs_d, isi_ph_rpcd, isi_slow_op_monitor_d, isi_supportassist
  and auditd) cannot be managed through the PowerScale API. Facts gathering reports
  them as C(not_manageable_via_api), and requesting a change to any of them fails.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Saksham Nautiyal (@Saksham-Nautiyal) <ansible.team@dell.com>

options:
  nfs_service:
    description:
    - Specifies if the NFS service should be enabled or disabled.
    - When set to C(true), the NFS service is enabled.
    - When set to C(false), the NFS service is disabled.
    type: bool
  smb_service:
    description:
    - Specifies if the SMB service should be enabled or disabled.
    - When set to C(true), the SMB service is enabled.
    - When set to C(false), the SMB service is disabled.
    type: bool
  s3_service:
    description:
    - Specifies if the S3 service should be enabled or disabled.
    - When set to C(true), the S3 service is enabled.
    - When set to C(false), the S3 service is disabled.
    type: bool
  hdfs_service:
    description:
    - Specifies if the HDFS service should be enabled or disabled.
    - When set to C(true), the HDFS service is enabled.
    - When set to C(false), the HDFS service is disabled.
    type: bool
  antivirus_service:
    description:
    - Specifies if the Antivirus service should be enabled or disabled.
    - When set to C(true), the Antivirus service is enabled.
    - When set to C(false), the Antivirus service is disabled.
    type: bool
  ndmpd_service:
    description:
    - Specifies if the NDMP service should be enabled or disabled.
    - When set to C(true), the NDMP service is enabled.
    - When set to C(false), the NDMP service is disabled.
    type: bool
  snmp_service:
    description:
    - Specifies if the SNMP service should be enabled or disabled.
    - When set to C(true), the SNMP service is enabled.
    - When set to C(false), the SNMP service is disabled.
    - Enabling SNMP requires at least one SNMP protocol version (v1/v2c or v3)
      to be enabled on the cluster; otherwise the PowerScale API rejects the request.
    type: bool
  vsftpd_service:
    description:
    - Specifies if the FTP service should be enabled or disabled.
    - When set to C(true), the FTP service is enabled.
    - When set to C(false), the FTP service is disabled.
    type: bool
  isi_migrate_service:
    description:
    - Specifies if the SyncIQ service should be enabled or disabled.
    - When set to C(true), the SyncIQ service is set to C(on).
    - When set to C(false), the SyncIQ service is set to C(off).
    - Only starts or stops the service; SyncIQ policies are not managed.
    - Changing the service requires a SyncIQ license on the cluster.
    - A C(paused) SyncIQ service is reported as C(false). Setting C(true) on a
      paused service resumes it.
    type: bool
  apache2_service:
    description:
    - Specifies if the Apache2 (HTTP) service should be enabled or disabled.
    - Controls HTTP and HTTPS file sharing on ports 80, 443, 8082 and 8443.
    - Disabling it does not affect the PowerScale API or web interface on port 8080,
      so the module can re-enable it with I(apache2_service=true).
    type: bool
  isi_esrs_d_service:
    description:
    - The isi_esrs_d service is CLI-only and cannot be managed through the PowerScale API.
    - Setting this option to any value makes the task fail with an error naming the service.
    type: bool
  isi_ph_rpcd_service:
    description:
    - The isi_ph_rpcd service is CLI-only and cannot be managed through the PowerScale API.
    - Setting this option to any value makes the task fail with an error naming the service.
    type: bool
  isi_slow_op_monitor_d_service:
    description:
    - The isi_slow_op_monitor_d service is CLI-only and cannot be managed through the PowerScale API.
    - Setting this option to any value makes the task fail with an error naming the service.
    type: bool
  isi_supportassist_service:
    description:
    - The isi_supportassist service is CLI-only and cannot be managed through the PowerScale API.
    - Setting this option to any value makes the task fail with an error naming the service.
    type: bool
  auditd_service:
    description:
    - The auditd daemon cannot be managed through the PowerScale API. The API toggles
      auditing configuration, not the daemon.
    - Setting this option to any value makes the task fail with an error naming the service.
    type: bool
notes:
- The I(diff_mode) is supported.
- When a task requests both manageable and unsupported services, the changes to the
  manageable services are applied first, then the task fails with one message listing
  every unsupported service.
attributes:
  check_mode:
    description: Runs task to validate without performing action on the target machine.
    support: full
  diff_mode:
    description: Runs the task to report the changes made or to be made.
    support: full
'''

EXAMPLES = r'''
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
'''

RETURN = r'''
changed:
    description: A boolean indicating if the task had to make changes.
    returned: always
    type: bool
    sample: "false"
cluster_services_details:
    description:
    - The cluster services details.
    - When no manageable service is requested, all 15 services are returned. Otherwise
      only the requested manageable services are returned, with their state after the change.
    type: dict
    returned: always
    contains:
        nfs_service:
            description: Whether the NFS service is enabled.
            type: bool
        smb_service:
            description: Whether the SMB service is enabled.
            type: bool
        s3_service:
            description: Whether the S3 service is enabled.
            type: bool
        hdfs_service:
            description: Whether the HDFS service is enabled.
            type: bool
        antivirus_service:
            description: Whether the Antivirus service is enabled.
            type: bool
        ndmpd_service:
            description: Whether the NDMP service is enabled.
            type: bool
        snmp_service:
            description: Whether the SNMP service is enabled.
            type: bool
        vsftpd_service:
            description: Whether the FTP service is enabled.
            type: bool
        isi_migrate_service:
            description: Whether the SyncIQ service is on. A paused service is C(false).
            type: bool
        apache2_service:
            description: Whether the Apache2 (HTTP) service is enabled.
            type: bool
        isi_esrs_d_service:
            description: Always C(not_manageable_via_api); returned when no manageable service is requested.
            type: str
        isi_ph_rpcd_service:
            description: Always C(not_manageable_via_api); returned when no manageable service is requested.
            type: str
        isi_slow_op_monitor_d_service:
            description: Always C(not_manageable_via_api); returned when no manageable service is requested.
            type: str
        isi_supportassist_service:
            description: Always C(not_manageable_via_api); returned when no manageable service is requested.
            type: str
        auditd_service:
            description: Always C(not_manageable_via_api); returned when no manageable service is requested.
            type: str
    sample: {
        "nfs_service": true,
        "smb_service": true,
        "s3_service": false,
        "hdfs_service": false,
        "antivirus_service": true,
        "ndmpd_service": false,
        "snmp_service": false,
        "vsftpd_service": false,
        "isi_migrate_service": true,
        "apache2_service": true,
        "isi_esrs_d_service": "not_manageable_via_api",
        "isi_ph_rpcd_service": "not_manageable_via_api",
        "isi_slow_op_monitor_d_service": "not_manageable_via_api",
        "isi_supportassist_service": "not_manageable_via_api",
        "auditd_service": "not_manageable_via_api"
    }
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
# Story-74631-part1 Phase 5: shared diff utility replaces the ad-hoc
# before/after loop so every toggled service is covered consistently.
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import check_diff_utils

LOG = utils.get_logger('cluster_services')

SERVICE_KEYS = ['nfs_service', 'smb_service', 's3_service', 'hdfs_service', 'antivirus_service',
                'ndmpd_service', 'snmp_service', 'vsftpd_service', 'isi_migrate_service',
                'apache2_service']
NON_API_SERVICE_KEYS = ['isi_esrs_d_service', 'isi_ph_rpcd_service', 'isi_slow_op_monitor_d_service',
                        'isi_supportassist_service', 'auditd_service']
NOT_MANAGEABLE_VIA_API = "not_manageable_via_api"
CLI_ONLY_MESSAGE = "Service '{0}' cannot be managed through the PowerScale API. It is a CLI-only service."
UNSUPPORTED_SERVICES = {
    'isi_esrs_d_service': CLI_ONLY_MESSAGE.format('isi_esrs_d'),
    'isi_ph_rpcd_service': CLI_ONLY_MESSAGE.format('isi_ph_rpcd'),
    'isi_slow_op_monitor_d_service': CLI_ONLY_MESSAGE.format('isi_slow_op_monitor_d'),
    'isi_supportassist_service': CLI_ONLY_MESSAGE.format('isi_supportassist'),
    'auditd_service': "Service 'auditd' cannot be managed as a daemon through the API. "
                      "The API toggles auditing configuration, not the daemon.",
}


class ClusterServices:
    """Class with cluster services operations for PowerScale."""

    SERVICE_MAP = {
        'nfs_service': {
            'get': 'get_nfs_settings_global',
            'update': 'update_nfs_settings_global',
            'update_kwarg': 'nfs_settings_global',
            'api_attr': 'protocol_api',
            'label': 'NFS',
        },
        'smb_service': {
            'get': 'get_smb_settings_global',
            'update': 'update_smb_settings_global',
            'update_kwarg': 'smb_settings_global',
            'api_attr': 'protocol_api',
            'label': 'SMB',
        },
        's3_service': {
            'get': 'get_s3_settings_global',
            'update': 'update_s3_settings_global',
            'update_kwarg': 's3_settings_global',
            'api_attr': 'protocol_api',
            'label': 'S3',
        },
        'hdfs_service': {
            'get': 'get_hdfs_settings',
            'update': 'update_hdfs_settings',
            'update_kwarg': 'hdfs_settings',
            'api_attr': 'protocol_api',
            'label': 'HDFS',
        },
        'antivirus_service': {
            'get': 'get_antivirus_settings',
            'update': 'update_antivirus_settings',
            'update_kwarg': 'antivirus_settings',
            'api_attr': 'antivirus_api',
            'label': 'Antivirus',
        },
        # PAPI version comes from the SDK (isilon_sdk.v9_10_0 for OneFS >= 9.10):
        # NDMP v20, SNMP v16, FTP v16.
        'ndmpd_service': {
            'get': 'get_ndmp_settings_global',
            'update': 'update_ndmp_settings_global',
            'update_kwarg': 'ndmp_settings_global',
            'api_attr': 'protocol_api',
            'label': 'NDMP',
            'response_key': '_global',
        },
        'snmp_service': {
            'get': 'get_snmp_settings',
            'update': 'update_snmp_settings',
            'update_kwarg': 'snmp_settings',
            'api_attr': 'protocol_api',
            'label': 'SNMP',
        },
        'vsftpd_service': {
            'get': 'get_ftp_settings',
            'update': 'update_ftp_settings',
            'update_kwarg': 'ftp_settings',
            'api_attr': 'protocol_api',
            'label': 'FTP',
        },
        # SDK-selected PAPI versions: SyncIQ v18, HTTP v16. Both expose string states.
        'isi_migrate_service': {
            'get': 'get_sync_settings',
            'update': 'update_sync_settings',
            'update_kwarg': 'sync_settings',
            'api_attr': 'sync_api',
            'label': 'SyncIQ',
            'value_map': {
                'read': {'on': True, 'off': False, 'paused': False},
                'write': {True: 'on', False: 'off'},
            },
        },
        'apache2_service': {
            'get': 'get_http_settings',
            'update': 'update_http_settings',
            'update_kwarg': 'http_settings',
            'api_attr': 'protocol_api',
            'label': 'Apache2',
            'value_map': {
                'read': {'enabled': True, 'disabled': False},
                'write': {True: 'enabled', False: 'disabled'},
            },
        },
    }

    def __init__(self):
        """Define all parameters required by this module."""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(self.get_cluster_services_parameters())
        self.module = AnsibleModule(
            argument_spec=self.module_params,
            supports_check_mode=True
        )
        self.result = {
            "changed": False,
            "cluster_services_details": {}
        }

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

        self.protocol_api = self.isi_sdk.ProtocolsApi(self.api_client)
        self.antivirus_api = self.isi_sdk.AntivirusApi(self.api_client)
        self.sync_api = self.isi_sdk.SyncApi(self.api_client)

    def validate_input(self):
        """Return an error message for every requested service the API cannot manage."""
        params = self.module.params
        return [msg for key, msg in UNSUPPORTED_SERVICES.items() if params.get(key) is not None]

    def get_service_status(self, service_name):
        """Get single service enabled/disabled status using SERVICE_MAP."""
        svc = self.SERVICE_MAP[service_name]
        api_obj = getattr(self, svc['api_attr'])
        get_method = getattr(api_obj, svc['get'])
        label = svc['label']
        msg = f"Getting {label} service details"
        LOG.info(msg)
        try:
            response = get_method()
            if response:
                raw = response.to_dict() if hasattr(response, 'to_dict') else {}
                response_key = svc.get('response_key', 'settings')
                settings = raw.get(response_key, raw) if isinstance(raw, dict) else raw
                value = settings.get('service', None)
                read_map = svc.get('value_map', {}).get('read')
                return read_map.get(value, value) if read_map else value
        except Exception as e:
            error_msg = f"Got error {utils.determine_error(e)} while " \
                        f"getting {label} service details"
            LOG.error(error_msg)
            self.module.fail_json(msg=error_msg)

    def get_cluster_services_details(self):
        """Get all service statuses and return combined dict."""
        details = {}
        params = self.module.params
        facts_mode = all(params.get(k) is None for k in SERVICE_KEYS)
        for service_name in SERVICE_KEYS:
            if facts_mode or params.get(service_name) is not None:
                details[service_name] = self.get_service_status(service_name)
        if facts_mode:
            details.update(dict.fromkeys(NON_API_SERVICE_KEYS, NOT_MANAGEABLE_VIA_API))
        return details

    def modify_service(self, service_name, enabled):
        """Enable or disable a single service using SERVICE_MAP."""
        svc = self.SERVICE_MAP[service_name]
        api_obj = getattr(self, svc['api_attr'])
        update_method = getattr(api_obj, svc['update'])
        label = svc['label']
        try:
            msg = f"Modify {label} service with service={enabled}"
            LOG.info(msg)
            if not self.module.check_mode:
                write_map = svc.get('value_map', {}).get('write')
                value = write_map[enabled] if write_map else enabled
                kwargs = {svc['update_kwarg']: {'service': value}}
                update_method(**kwargs)
                LOG.info("Successfully modified the %s service.", label)
            return True
        except Exception as e:
            error_msg = f"Modify {label} service failed with " \
                        f"error: {utils.determine_error(e)}"
            LOG.error(error_msg)
            self.module.fail_json(msg=error_msg)

    def is_modify_required(self, params, current_details):
        """Compare current vs desired state and return dict of changes needed."""
        modify_dict = {}
        for key in SERVICE_KEYS:
            if key in params and params[key] is not None and \
                    current_details.get(key) != params[key]:
                modify_dict[key] = params[key]
        return modify_dict

    def get_cluster_services_parameters(self):
        """Return argument_spec for module-specific parameters."""
        return dict(
            nfs_service=dict(type='bool'),
            smb_service=dict(type='bool'),
            s3_service=dict(type='bool'),
            hdfs_service=dict(type='bool'),
            antivirus_service=dict(type='bool'),
            ndmpd_service=dict(type='bool'),
            snmp_service=dict(type='bool'),
            vsftpd_service=dict(type='bool'),
            isi_migrate_service=dict(type='bool'),
            apache2_service=dict(type='bool'),
            isi_esrs_d_service=dict(type='bool'),
            isi_ph_rpcd_service=dict(type='bool'),
            isi_slow_op_monitor_d_service=dict(type='bool'),
            isi_supportassist_service=dict(type='bool'),
            auditd_service=dict(type='bool')
        )


class ClusterServicesExitHandler:
    """ClusterServicesExitHandler definition."""
    def handle(self, cs_obj, cs_details):
        """Handle."""
        cs_obj.result["cluster_services_details"] = cs_details
        cs_obj.module.exit_json(**cs_obj.result)


class ClusterServicesModifyHandler:
    """ClusterServicesModifyHandler definition."""
    def handle(self, cs_obj, cs_params, cs_details, errors=None):
        """Apply valid changes, then fail once if any unsupported service was requested."""
        modify_params = cs_obj.is_modify_required(cs_params, cs_details)
        if modify_params:
            # Story-74631-part1 Phase 5: compute_diff() covers every
            # service key present in modify_params (ALL services being
            # toggled in this invocation), not just a hardcoded subset.
            if hasattr(cs_obj.module, '_diff') and cs_obj.module._diff:
                before = {key: cs_details.get(key) for key in modify_params}
                diff = check_diff_utils.compute_diff(before, modify_params)
                if diff['before'] or diff['after']:
                    cs_obj.result['diff'] = diff
            for service_name, enabled in modify_params.items():
                cs_obj.modify_service(service_name, enabled)
            cs_details = cs_obj.get_cluster_services_details()
            cs_obj.result["changed"] = True
            cs_obj.result["cluster_services_details"] = cs_details

        if errors:
            cs_obj.result["cluster_services_details"] = cs_details
            LOG.error(" ".join(errors))
            cs_obj.module.fail_json(msg=" ".join(errors), **cs_obj.result)
        ClusterServicesExitHandler().handle(cs_obj, cs_details)


class ClusterServicesHandler:
    """ClusterServicesHandler definition."""
    def handle(self, cs_obj, cs_params):
        """Handle."""
        errors = cs_obj.validate_input()
        cs_details = cs_obj.get_cluster_services_details()
        ClusterServicesModifyHandler().handle(
            cs_obj=cs_obj, cs_params=cs_params,
            cs_details=cs_details, errors=errors)


def main():
    """Perform action on PowerScale cluster services."""
    obj = ClusterServices()
    ClusterServicesHandler().handle(obj, obj.module.params)


if __name__ == '__main__':
    main()
