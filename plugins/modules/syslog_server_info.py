#!/usr/bin/python
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for retrieving syslog remote server information on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: syslog_server_info
version_added: '3.12.0'
short_description: Get syslog remote server information on a PowerScale Storage System
description:
- Retrieving information about the syslog remote servers configured on a
  PowerScale system, including the name, host, port, and attached routing
  rule names of each server.
- This is a read-only module and never modifies the cluster.
- Requires OneFS 9.15 or later.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
    - Devin AI (@devin-ai-integration)

options:
    name:
        description:
        - The name of a specific syslog remote server to retrieve.
        - When omitted, all configured servers are returned.
        required: false
        type: str
attributes:
    check_mode:
        description: Runs task to validate without performing action on the target
                     machine.
        support: full
notes:
    - The I(check_mode) is supported.
    - This module does not make any changes.
    - Requires OneFS 9.15 or later.
    - Requires an API account with the C(ISI_PRIV_LOGIN_PAPI) and
      C(ISI_PRIV_SYSLOG) (read) privileges. The built-in C(AuditAdmin),
      C(SystemAdmin), and C(SecurityAdmin) roles all have sufficient
      read access for this module. Root access is not required.
    - Syslog servers and rules are not gated by Multi-Party Authorization
      (MPA), so MPA state does not affect this module.
    - This module reports remote syslog server destinations only. It is
      unrelated to OneFS audit syslog forwarding (C(isi audit settings)),
      which is a separate feature with its own configuration surface.
    - Syslog servers configured by any means other than this module's
      sibling I(syslog_server) module (for example, directly through the
      OneFS CLI or WebUI in a way that bypasses the PAPI endpoint) are not
      guaranteed to be visible to this module.
    - The modules present in this collection named as 'dellemc.powerscale'
      are built to support the Dell PowerScale storage platform.
"""

EXAMPLES = r"""
- name: Get all configured syslog remote servers
  dellemc.powerscale.syslog_server_info:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"

- name: Get a specific syslog remote server by name
  dellemc.powerscale.syslog_server_info:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"
    name: "splunk"
"""

RETURN = r"""
changed:
    description: Whether or not the resource has changed. Always C(false)
                 for this read-only module.
    returned: always
    type: bool
    sample: false
syslog_server_details:
    description: The list of configured syslog remote servers. Empty when
                 none are configured, or when a specific I(name) is not
                 found.
    type: list
    returned: always
    contains:
        name:
            description: The server name.
            type: str
        host:
            description: The remote syslog server host.
            type: str
        port:
            description: The remote syslog server port, when set.
            type: int
        rules:
            description: The names of routing rules attached to this server.
            type: list
    sample: [
        {
            "name": "splunk",
            "host": "192.0.2.1",
            "port": 514,
            "rules": ["rule1"]
        }
    ]
"""

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell import (
    utils,
)
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell.shared_library.syslog import (
    SyslogApi,
    SyslogApiError,
    SyslogConnectivityError,
    SyslogValidationError,
    SyslogVersionError,
    validate_fields,
    validate_name,
)

LOG = utils.get_logger("syslog_server_info")


def _server_snapshot(server):
    snapshot = {
        "name": server.get("name"),
        "host": server.get("host"),
        "rules": list(server.get("rules", [])),
    }
    if server.get("port") is not None:
        snapshot["port"] = server.get("port")
    return snapshot


class SyslogServerInfo(object):
    """Class with syslog remote server info operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(self.get_syslog_server_info_parameters())

        self.module = AnsibleModule(
            argument_spec=self.module_params,
            supports_check_mode=True,
        )

        prereqs_validate = utils.validate_module_pre_reqs(self.module.params)
        if prereqs_validate and not prereqs_validate["all_packages_found"]:
            self.module.fail_json(msg=prereqs_validate["error_message"])

        self.syslog_api = SyslogApi(self.module)
        LOG.info("Got syslog API instance for PowerScale")

    @staticmethod
    def get_syslog_server_info_parameters():
        """Get module-specific parameters."""
        return {
            "name": {"type": "str", "required": False},
        }


class SyslogServerInfoHandler:
    """Handle the syslog_server_info module's read-only listing/lookup."""

    def get_all_servers(self, info_obj):
        """List all servers with their attached rule names (per ER Q17:
        GET /servers then GET /servers/{name} per server). `list_servers()`
        returns plain server-name strings -- confirmed against a live
        OneFS 9.15.0.0 cluster -- so each name is fetched individually for
        its full definition."""
        names = info_obj.syslog_api.list_servers()
        details = []
        for name in names:
            full = info_obj.syslog_api.get_server(name)
            if full is not None:
                details.append(_server_snapshot(full))
        return details

    def get_one_server(self, info_obj, name):
        """Returns a ``(details, not_found_msg)`` tuple: `details` is an
        empty list and `not_found_msg` is set when the server is missing."""
        server = info_obj.syslog_api.get_server(name)
        if server is None:
            return [], f"Syslog server '{name}' was not found."
        return [_server_snapshot(server)], None

    def handle(self, info_obj):
        params = info_obj.module.params
        if params.get("name"):
            try:
                validate_fields([lambda: validate_name(params["name"], "name")])
            except SyslogValidationError as exc:
                LOG.error(str(exc))
                info_obj.module.fail_json(msg="; ".join(exc.errors))
                return
        not_found_msg = None
        try:
            info_obj.syslog_api.assert_onefs_915_or_later()
            if params.get("name"):
                details, not_found_msg = self.get_one_server(
                    info_obj, params["name"])
            else:
                details = self.get_all_servers(info_obj)
        except (SyslogVersionError, SyslogConnectivityError,
                SyslogApiError) as exc:
            LOG.error(str(exc))
            info_obj.module.fail_json(msg=str(exc))
            return

        result = {"changed": False, "syslog_server_details": details}
        if not_found_msg:
            result["msg"] = not_found_msg
        info_obj.module.exit_json(**result)


def main():
    """Create PowerScale SyslogServerInfo object and perform action on it
    based on user input from playbook."""
    obj = SyslogServerInfo()
    SyslogServerInfoHandler().handle(obj)


if __name__ == "__main__":
    main()
