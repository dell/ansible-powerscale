#!/usr/bin/python
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for retrieving syslog routing rule information on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: syslog_rule_info
version_added: '3.12.0'
short_description: Get syslog routing rule information on a PowerScale Storage System
description:
- Retrieving information about the syslog routing rules configured on a
  PowerScale system, including selectors, tag, and destination of each
  rule, optionally scoped to the rules targeting one syslog remote server.
- This is a read-only module and never modifies the cluster.
- Requires OneFS 9.15 or later.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
    - Devin AI (@devin-ai-integration)

options:
    name:
        description:
        - The name of a specific syslog routing rule to retrieve.
        - Mutually exclusive with I(server_name).
        required: false
        type: str
    server_name:
        description:
        - List only the rules that route to this syslog remote server.
        - Mutually exclusive with I(name).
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
    - This module reports syslog routing rules only. It is unrelated to
      OneFS audit syslog forwarding (C(isi audit settings)), which is a
      separate feature with its own configuration surface.
    - Rules configured by any means other than this module's sibling
      I(syslog_rule) module (for example, directly through the OneFS CLI
      or WebUI in a way that bypasses the PAPI endpoint) are not
      guaranteed to be visible to this module.
    - The modules present in this collection named as 'dellemc.powerscale'
      are built to support the Dell PowerScale storage platform.
"""

EXAMPLES = r"""
- name: Get all configured syslog routing rules
  dellemc.powerscale.syslog_rule_info:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"

- name: Get a specific syslog routing rule by name
  dellemc.powerscale.syslog_rule_info:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"
    name: "rule1"

- name: Get the rules routing to one syslog server
  dellemc.powerscale.syslog_rule_info:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"
    server_name: "splunk"
"""

RETURN = r"""
changed:
    description: Whether or not the resource has changed. Always C(false)
                 for this read-only module.
    returned: always
    type: bool
    sample: false
syslog_rule_details:
    description: The list of configured syslog routing rules. Empty when
                 none are configured, or when a specific I(name) or
                 I(server_name) is not found.
    type: list
    returned: always
    contains:
        name:
            description: The rule name.
            type: str
        selectors:
            description: The facility/severity/qualifier selectors.
            type: list
        tag:
            description: The tag applied to routed messages, when set.
            type: str
        destination:
            description: The server name or file path this rule routes to.
            type: str
    sample: [
        {
            "name": "rule1",
            "selectors": [{"facility": "*", "severity": "error"}],
            "tag": null,
            "destination": "splunk"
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
    SyslogVersionError,
    validate_name,
)

LOG = utils.get_logger("syslog_rule_info")


def _rule_snapshot(rule):
    """Build the user-facing details dict from a raw rule API object.

    The platform's wire format nests selectors/tag under `rule_definition`
    and uses `rule_name` rather than `name` -- confirmed against a live
    OneFS 9.15.0.0 cluster.
    """
    definition = rule.get("rule_definition") or {}
    return {
        "name": rule.get("rule_name"),
        "selectors": list(definition.get("selector", [])),
        "tag": definition.get("tag"),
        "destination": rule.get("destination"),
    }


class SyslogRuleInfo(object):
    """Class with syslog routing rule info operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(self.get_syslog_rule_info_parameters())

        self.module = AnsibleModule(
            argument_spec=self.module_params,
            supports_check_mode=True,
            mutually_exclusive=[("name", "server_name")],
        )

        prereqs_validate = utils.validate_module_pre_reqs(self.module.params)
        if prereqs_validate and not prereqs_validate["all_packages_found"]:
            self.module.fail_json(msg=prereqs_validate["error_message"])

        self.syslog_api = SyslogApi(self.module)
        LOG.info("Got syslog API instance for PowerScale")

    @staticmethod
    def get_syslog_rule_info_parameters():
        """Get module-specific parameters."""
        return {
            "name": {"type": "str", "required": False},
            "server_name": {"type": "str", "required": False},
        }


class SyslogRuleInfoHandler:
    """Handle the syslog_rule_info module's read-only listing/lookup."""

    def get_all_rules(self, info_obj):
        """List all rules with full details (per ER Q17: GET /rules then
        GET /rules/{name} per rule). `list_rules()` returns plain rule-name
        strings -- confirmed against a live OneFS 9.15.0.0 cluster -- so
        each name is fetched individually for its full definition."""
        names = info_obj.syslog_api.list_rules()
        details = []
        for name in names:
            full = info_obj.syslog_api.get_rule(name)
            if full is not None:
                details.append(_rule_snapshot(full))
        return details

    def get_one_rule(self, info_obj, name):
        rule = info_obj.syslog_api.get_rule(name)
        if rule is None:
            return [], f"Syslog rule '{name}' was not found."
        return [_rule_snapshot(rule)], None

    def get_rules_for_server(self, info_obj, server_name):
        """List the rules of one server via that server's `rules[]` (the
        direct GET /servers/{name}/rules path returns 405 per live
        validation, ER Q21)."""
        server = info_obj.syslog_api.get_server(server_name)
        if server is None:
            return [], f"Syslog server '{server_name}' was not found."
        details = []
        for rule_name in server.get("rules", []):
            rule = info_obj.syslog_api.get_rule(rule_name)
            if rule is not None:
                details.append(_rule_snapshot(rule))
        return details, None

    def handle(self, info_obj):
        params = info_obj.module.params
        if params.get("name"):
            try:
                validate_name(params["name"], "name")
            except SyslogValidationError as exc:
                info_obj.module.fail_json(msg="; ".join(exc.errors))
                return
        if params.get("server_name"):
            try:
                validate_name(params["server_name"], "server_name")
            except SyslogValidationError as exc:
                info_obj.module.fail_json(msg="; ".join(exc.errors))
                return

        params = info_obj.module.params
        not_found_msg = None
        try:
            info_obj.syslog_api.assert_onefs_915_or_later()
            if params.get("name"):
                details, not_found_msg = self.get_one_rule(
                    info_obj, params["name"])
            elif params.get("server_name"):
                details, not_found_msg = self.get_rules_for_server(
                    info_obj, params["server_name"])
            else:
                details = self.get_all_rules(info_obj)
        except (SyslogVersionError, SyslogConnectivityError,
                SyslogApiError) as exc:
            LOG.error(str(exc))
            info_obj.module.fail_json(msg=str(exc))
            return

        result = {"changed": False, "syslog_rule_details": details}
        if not_found_msg:
            result["msg"] = not_found_msg
        info_obj.module.exit_json(**result)


def main():
    """Create PowerScale SyslogRuleInfo object and perform action on it
    based on user input from playbook."""
    obj = SyslogRuleInfo()
    SyslogRuleInfoHandler().handle(obj)


if __name__ == "__main__":
    main()
