#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing syslog remote servers on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: syslog_server
version_added: '3.12.0'
short_description: Manage syslog remote servers on a PowerScale Storage System
description:
- Managing syslog remote servers on a PowerScale system includes creating a
  remote server, removing a remote server (optionally cascading to its
  attached routing rules), and retrieving the current configuration via
  check mode and diff mode.
- Requires OneFS 9.15 or later.
- An existing server cannot be modified in place; a server whose host or
  port differs from the request causes the task to fail without making any
  change (no replace-on-difference semantics for servers).

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
    - Devin AI (@devin-ai-integration)

options:
    name:
        description:
        - The unique name of the syslog remote server.
        - Must be 1-255 characters matching C(^[A-Za-z0-9_]+$).
        required: true
        type: str
    host:
        description:
        - The IPv4 address, IPv6 address, or fully-qualified domain name of
          the remote syslog server.
        - Required when I(state=present).
        type: str
    port:
        description:
        - The port on which the remote syslog server listens.
        - When omitted on create, the platform's default port is used.
        - A server created without I(port) differs from a request that
          supplies one, and vice versa.
        type: int
    remove_rules:
        description:
        - When I(state=absent) and the server has routing rules attached,
          whether to cascade-delete those rules before removing the server.
        - When C(false) (the default) and rules are attached, the task
          fails and lists the attached rule names without making any
          change.
        type: bool
        default: false
    state:
        description:
        - The desired state of the syslog remote server.
        type: str
        default: present
        choices: ['present', 'absent']
attributes:
    check_mode:
        description: Runs task to validate without performing action on the target
                     machine.
        support: full
    diff_mode:
        description: Runs the task to report the changes made or to be made.
        support: full
notes:
    - The I(check_mode) is supported.
    - The I(diff) mode is supported.
    - Requires OneFS 9.15 or later.
    - This module has no protocol or encryption option for the connection
      between the PowerScale cluster and the remote syslog server itself;
      that connection is plain UDP/TCP as configured on the cluster, and
      the customer is responsible for trusting the network path between
      them. This module only manages the cluster-side configuration.
    - Requires an API account with the C(ISI_PRIV_LOGIN_PAPI) and
      C(ISI_PRIV_SYSLOG) (write) privileges. The built-in C(SystemAdmin)
      and C(SecurityAdmin) roles have write access; C(AuditAdmin) has
      read-only access (sufficient for I(syslog_server_info) but not for
      this module). Root access is not required.
    - Creating and deleting syslog servers and rules is not gated by
      Multi-Party Authorization (MPA). On a cluster with MPA enabled these
      calls complete immediately and no approval request is created, so this
      module has no MPA wait or request-ID behavior. Checked on OneFS 9.15
      and 9.16 clusters with MPA enabled.
    - An existing server whose I(host) or I(port) differs from the request
      causes the task to fail without making any change -- servers are
      never replaced or updated in place, unlike I(syslog_rule), which
      replaces a differing rule.
    - Host comparison against an existing server is an exact, case-sensitive
      string match (for example C(SYSLOG.example.com) and
      C(syslog.example.com) are treated as different hosts).
    - There is no platform-stored default port; a server created without
      I(port) is distinct from one created with an explicit port, even if
      the explicit port happens to equal the platform's runtime default.
    - This module manages remote syslog server destinations only. It is
      unrelated to OneFS audit syslog forwarding (C(isi audit settings)),
      which is a separate feature with its own configuration surface.
    - Syslog servers configured by any means other than this module's API
      calls (for example, directly through the OneFS CLI or WebUI in a way
      that bypasses the PAPI endpoint) are not guaranteed to be visible to
      or manageable by this module.
    - The modules present in this collection named as 'dellemc.powerscale'
      are built to support the Dell PowerScale storage platform.
"""

EXAMPLES = r"""
- name: Create a syslog server with host and port
  dellemc.powerscale.syslog_server:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"
    name: "splunk"
    host: "192.0.2.1"
    port: 514
    state: "present"

- name: Create a syslog server by FQDN with no explicit port
  dellemc.powerscale.syslog_server:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"
    name: "fqdn_server"
    host: "syslog.example.com"
    state: "present"

- name: Remove a syslog server with no attached rules
  dellemc.powerscale.syslog_server:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"
    name: "splunk"
    state: "absent"

- name: Remove a syslog server and cascade-delete its rules
  dellemc.powerscale.syslog_server:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"
    name: "splunk"
    state: "absent"
    remove_rules: true

- name: Check what creating a server would change
  dellemc.powerscale.syslog_server:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"
    name: "splunk"
    host: "192.0.2.1"
    port: 514
    state: "present"
  check_mode: true
"""

RETURN = r"""
changed:
    description: A boolean indicating if the task had to make changes.
    returned: always
    type: bool
    sample: false
diff:
    description: The differences between the before and after states.
    returned: when diff mode is enabled
    type: dict
    contains:
        before:
            description: The server configuration before changes.
            type: dict
        after:
            description: The server configuration after changes.
            type: dict
syslog_server_details:
    description: The current syslog remote server configuration after
                 module execution. Empty when the server does not exist
                 (e.g. after a successful removal).
    type: dict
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
    sample: {
        "name": "splunk",
        "host": "192.0.2.1",
        "port": 514,
        "rules": []
    }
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
    hosts_equal,
    ports_equal,
    validate_fields,
    validate_host,
    validate_name,
    validate_port,
)

LOG = utils.get_logger("syslog_server")


def _server_snapshot(server):
    """Build the user-facing details dict from a raw server API object."""
    if not server:
        return {}
    snapshot = {
        "name": server.get("name"),
        "host": server.get("host"),
        "rules": list(server.get("rules", [])),
    }
    if server.get("port") is not None:
        snapshot["port"] = server.get("port")
    return snapshot


class SyslogServer(object):
    """Class with syslog remote server management operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(self.get_syslog_server_parameters())

        self.module = AnsibleModule(
            argument_spec=self.module_params,
            supports_check_mode=True,
            required_if=[("state", "present", ["host"])],
        )

        self.result = {"changed": False, "syslog_server_details": {}}

        prereqs_validate = utils.validate_module_pre_reqs(self.module.params)
        if prereqs_validate and not prereqs_validate["all_packages_found"]:
            self.module.fail_json(msg=prereqs_validate["error_message"])

        self.syslog_api = SyslogApi(self.module)
        LOG.info("Got syslog API instance for PowerScale")

    @staticmethod
    def get_syslog_server_parameters():
        """Get module-specific parameters."""
        return {
            "name": {"type": "str", "required": True},
            "host": {"type": "str", "required": False},
            "port": {"type": "int", "required": False},
            "remove_rules": {"type": "bool", "default": False},
            "state": {
                "type": "str",
                "choices": ["present", "absent"],
                "default": "present",
            },
        }

    def fail_with_exception(self, exc, context):
        """Fail the module with a message derived from a syslog helper
        exception, without any partial change having occurred."""
        if isinstance(exc, SyslogValidationError):
            msg = f"{context}: " + "; ".join(exc.errors)
        else:
            msg = f"{context}: {str(exc)}"
        LOG.error(msg)
        self.module.fail_json(msg=msg)


class SyslogServerHandler:
    """Handle the syslog_server module's create/remove/no-op decision."""

    def validate_present(self, server_obj, params):
        validate_fields([
            lambda: validate_name(params["name"]),
            lambda: validate_host(params["host"]),
        ] + ([lambda: validate_port(params["port"])] if params.get("port") is not None else []))

    def validate_absent(self, server_obj, params):
        validate_fields([lambda: validate_name(params["name"])])

    def handle_present(self, server_obj, params, existing):
        """Create a server when none exists, report no-change when
        identical, or fail without any change when it differs."""
        if existing is None:
            if not server_obj.module.check_mode:
                body = {"name": params["name"], "host": params["host"]}
                if params.get("port") is not None:
                    body["port"] = params["port"]
                server_obj.syslog_api.create_server(body)
            server_obj.result["changed"] = True
            after = {
                "name": params["name"],
                "host": params["host"],
                "rules": [],
            }
            if params.get("port") is not None:
                after["port"] = params["port"]
            if server_obj.module._diff:
                server_obj.result["diff"] = {"before": {}, "after": after}
            return after

        if hosts_equal(params["host"], existing.get("host")) and \
                ports_equal(params.get("port"), existing.get("port")):
            return _server_snapshot(existing)

        msg = (
            f"Server '{params['name']}' already exists with a different "
            f"configuration. Current: host={existing.get('host')!r}, "
            f"port={existing.get('port')!r}. Requested: "
            f"host={params['host']!r}, port={params.get('port')!r}. "
            f"No change was made."
        )
        LOG.error(msg)
        server_obj.module.fail_json(msg=msg)

    def handle_absent(self, server_obj, params, existing):
        """Remove a server, cascading to its rules when requested."""
        if existing is None:
            return {}

        rules = list(existing.get("rules", []))
        before = _server_snapshot(existing)

        if rules and not params.get("remove_rules"):
            msg = (
                f"Server '{params['name']}' has rules attached "
                f"({', '.join(rules)}) and 'remove_rules' is not set. "
                f"No change was made."
            )
            LOG.error(msg)
            server_obj.module.fail_json(msg=msg)

        if not server_obj.module.check_mode:
            if rules and params.get("remove_rules"):
                try:
                    server_obj.syslog_api.delete_server_rules(params["name"])
                except SyslogApiError as e:
                    msg = (
                        f"Failed to remove rules attached to server "
                        f"'{params['name']}': 0 rules removed, all remain. "
                        f"Platform error: {e.message}"
                    )
                    LOG.error(msg)
                    server_obj.module.fail_json(msg=msg)
            server_obj.syslog_api.delete_server(params["name"])

        server_obj.result["changed"] = True
        if server_obj.module._diff:
            server_obj.result["diff"] = {"before": before, "after": {}}
        return {}

    def handle(self, server_obj):
        params = server_obj.module.params
        try:
            server_obj.syslog_api.assert_onefs_915_or_later()
            if params["state"] == "present":
                self.validate_present(server_obj, params)
            else:
                self.validate_absent(server_obj, params)

            existing = server_obj.syslog_api.get_server(params["name"])

            if params["state"] == "present":
                details = self.handle_present(server_obj, params, existing)
            else:
                details = self.handle_absent(server_obj, params, existing)
        except (SyslogValidationError, SyslogVersionError,
                SyslogConnectivityError, SyslogApiError) as exc:
            server_obj.fail_with_exception(exc, "syslog_server operation failed")
            return

        server_obj.result["syslog_server_details"] = details
        server_obj.module.exit_json(**server_obj.result)


def main():
    """Create PowerScale SyslogServer object and perform action on it
    based on user input from playbook."""
    obj = SyslogServer()
    SyslogServerHandler().handle(obj)


if __name__ == "__main__":
    main()
