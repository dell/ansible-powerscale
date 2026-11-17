# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Mock Api response for Unit tests of cluster services module on PowerScale"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type


class MockClusterServicesApi:
    """MockClusterServicesApi definition."""
    MODULE_UTILS_PATH = 'ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell.utils'

    CLUSTER_SERVICES_COMMON_ARGS = {
        "onefs_host": "**.***.**.***",
        "nfs_service": None,
        "smb_service": None,
        "s3_service": None,
        "hdfs_service": None,
        "antivirus_service": None,
        "ndmpd_service": None,
        "snmp_service": None,
        "vsftpd_service": None,
        "isi_migrate_service": None,
        "apache2_service": None,
        "isi_esrs_d_service": None,
        "isi_ph_rpcd_service": None,
        "isi_slow_op_monitor_d_service": None,
        "isi_supportassist_service": None,
        "auditd_service": None,
    }

    CLI_ONLY_SERVICES = ["isi_esrs_d", "isi_ph_rpcd", "isi_slow_op_monitor_d", "isi_supportassist"]
    AUDITD_MESSAGE = ("Service 'auditd' cannot be managed as a daemon through the API. "
                      "The API toggles auditing configuration, not the daemon.")

    @staticmethod
    def cli_only_message(name):
        """Expected error for a CLI-only service."""
        return f"Service '{name}' cannot be managed through the PowerScale API. It is a CLI-only service."

    GET_SYNC_ON_RESPONSE = {"settings": {"service": "on"}}
    GET_SYNC_OFF_RESPONSE = {"settings": {"service": "off"}}
    GET_SYNC_PAUSED_RESPONSE = {"settings": {"service": "paused"}}
    GET_HTTP_ENABLED_RESPONSE = {"settings": {"service": "enabled"}}
    GET_HTTP_DISABLED_RESPONSE = {"settings": {"service": "disabled"}}

    GET_NDMP_ENABLED_RESPONSE = {"_global": {"service": True}}
    GET_NDMP_DISABLED_RESPONSE = {"_global": {"service": False}}
    GET_SNMP_ENABLED_RESPONSE = {"settings": {"service": True}}
    GET_SNMP_DISABLED_RESPONSE = {"settings": {"service": False}}
    GET_FTP_ENABLED_RESPONSE = {"settings": {"service": True}}
    GET_FTP_DISABLED_RESPONSE = {"settings": {"service": False}}

    BOOL_NEW_SERVICES = [
        ("ndmpd_service", "protocol_api", "get_ndmp_settings_global", "update_ndmp_settings_global",
         "ndmp_settings_global", "NDMP", GET_NDMP_ENABLED_RESPONSE, GET_NDMP_DISABLED_RESPONSE),
        ("snmp_service", "protocol_api", "get_snmp_settings", "update_snmp_settings",
         "snmp_settings", "SNMP", GET_SNMP_ENABLED_RESPONSE, GET_SNMP_DISABLED_RESPONSE),
        ("vsftpd_service", "protocol_api", "get_ftp_settings", "update_ftp_settings",
         "ftp_settings", "FTP", GET_FTP_ENABLED_RESPONSE, GET_FTP_DISABLED_RESPONSE),
    ]

    GET_NFS_RESPONSE = {"service": True}
    GET_SMB_RESPONSE = {"service": True}
    GET_S3_RESPONSE = {"service": False}
    GET_HDFS_RESPONSE = {"service": False}
    GET_ANTIVIRUS_RESPONSE = {"service": True}

    GET_NFS_DISABLED_RESPONSE = {"service": False}
    GET_SMB_DISABLED_RESPONSE = {"service": False}
    GET_S3_ENABLED_RESPONSE = {"service": True}
    GET_HDFS_ENABLED_RESPONSE = {"service": True}
    GET_ANTIVIRUS_DISABLED_RESPONSE = {"service": False}

    ENABLE_NFS_ARGS = {"nfs_service": True}
    DISABLE_NFS_ARGS = {"nfs_service": False}
    DISABLE_SMB_ARGS = {"smb_service": False}
    ENABLE_S3_ARGS = {"s3_service": True}
    ENABLE_HDFS_ARGS = {"hdfs_service": True}
    ENABLE_ANTIVIRUS_ARGS = {"antivirus_service": True}

    ENABLE_ALL_ARGS = {
        "nfs_service": True,
        "smb_service": True,
        "s3_service": True,
        "hdfs_service": True,
        "antivirus_service": True,
    }

    DISABLE_ALL_ARGS = {
        "nfs_service": False,
        "smb_service": False,
        "s3_service": False,
        "hdfs_service": False,
        "antivirus_service": False,
    }

    PARTIAL_ARGS = {
        "nfs_service": True,
        "s3_service": False,
    }

    PREREQS_VALIDATE_FAILURE = {
        "all_packages_found": False,
        "error_message": "Required SDK packages not found",
    }

    @staticmethod
    def get_cluster_services_exception_response(response_type):
        """Get cluster services exception response."""
        if response_type == 'get_nfs_exception':
            return "getting NFS service"
        elif response_type == 'get_smb_exception':
            return "getting SMB service"
        elif response_type == 'get_antivirus_exception':
            return "getting Antivirus service"
        elif response_type == 'modify_nfs_exception':
            return "Modify NFS service failed"
        elif response_type == 'modify_s3_exception':
            return "Modify S3 service failed"
        elif response_type == 'modify_antivirus_exception':
            return "Modify Antivirus service failed"
