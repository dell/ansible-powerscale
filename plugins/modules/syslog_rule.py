#!/usr/bin/python
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for managing syslog routing rules on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
---
module: syslog_rule
version_added: '3.12.0'
short_description: Manage syslog routing rules on a PowerScale Storage System
description:
- Managing syslog routing rules on a PowerScale system includes creating a
  rule, replacing a differing rule, removing a rule, and retrieving the
  current configuration via check mode and diff mode.
- Requires OneFS 9.15 or later.
- The platform has no in-place update for rules (HTTP 405); a rule that
  differs from the request is replaced as one change -- the original is
  deleted and the new definition is created. If the create fails, the
  original is restored; if the restore also fails, the task fails with the
  original rule definition in the message for manual recovery.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
    - Devin AI (@devin-ai-integration)

options:
    name:
        description:
        - The unique name of the syslog routing rule.
        - Must be 1-255 characters matching C(^[A-Za-z0-9_]+$).
        required: true
        type: str
    selectors:
        description:
        - The list of facility/severity selectors that determine which
          messages this rule routes.
        - Required when I(state=present); 1-1024 entries.
        type: list
        elements: dict
        suboptions:
            facility:
                description:
                - The syslog facility to match, or C(*) for all facilities.
                - The allowed values are the facilities the OneFS API accepts,
                  C(*), C(kern), C(user), C(mail), C(daemon), C(auth),
                  C(syslog), C(lpr), C(news), C(uucp), C(cron), C(authpriv),
                  C(ftp), C(ntp), C(security), C(console), C(local0) to
                  C(local7), C(audit), C(cevents), C(cifs), C(ifs),
                  C(ifsaccess), C(ifsidi), C(ifsmaster), C(ifssnap),
                  C(ifssstore), C(istat), C(lbfo), C(mark) and C(nfs).
                type: str
                required: true
            severity:
                description:
                - The minimum/exact severity to match (see I(qualifier)),
                  or C(*) for all severities.
                - The allowed values are C(*), C(emerg), C(alert), C(crit),
                  C(err), C(error), C(warning), C(warn), C(notice), C(info),
                  C(debug) and C(none).
                type: str
                required: true
            qualifier:
                description:
                - How I(severity) is compared against incoming messages.
                - When omitted, this module always sends C(equal_to)
                  explicitly rather than relying on undocumented platform
                  default behavior.
                type: str
                choices: ['equal_to', 'greater_than', 'greater_than_equal_to',
                         'less_than', 'less_than_equal_to']
    tag:
        description:
        - An optional tag applied to messages routed by this rule.
        - 1-255 characters with no whitespace.
        type: str
    destination:
        description:
        - Where this rule routes matching messages.
        - Either the name of a configured syslog remote server (no C(/)),
          or a C(/var/log/...) file path.
        - Required when I(state=present).
        type: str
    state:
        description:
        - The desired state of the syslog routing rule.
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
      between the PowerScale cluster and the rule's destination server;
      that connection is plain UDP/TCP as configured on the cluster, and
      the customer is responsible for trusting the network path. A
      file-path destination is local to the cluster and is not affected by
      this limitation.
    - Requires an API account with the C(ISI_PRIV_LOGIN_PAPI) and
      C(ISI_PRIV_SYSLOG) (write) privileges. The built-in C(SystemAdmin)
      and C(SecurityAdmin) roles have write access; C(AuditAdmin) has
      read-only access (sufficient for I(syslog_rule_info) but not for
      this module). Root access is not required.
    - Creating, replacing and deleting syslog servers and rules is not gated by
      Multi-Party Authorization (MPA). On a cluster with MPA enabled these
      calls complete immediately and no approval request is created, so this
      module has no MPA wait or request-ID behavior. Checked on OneFS 9.15
      and 9.16 clusters with MPA enabled.
    - A rule whose I(selectors), I(tag), or I(destination) differs from an
      existing rule of the same name is replaced as a single change
      (delete the original, create the new definition), because the
      platform has no in-place update for rules. This is the opposite of
      I(syslog_server), which fails rather than replacing on difference.
      During a replace there is a brief window, between the delete and the
      create, in which messages matching the old selectors are not routed
      by this rule.
    - When I(qualifier) is omitted on a selector, the platform does not
      record an explicit comparison mode (confirmed live -- the field is
      simply absent from the stored rule). To make results predictable and
      idempotent regardless of the platform's internal default matching
      behavior, this module always sends an explicit C(equal_to) when a
      selector omits I(qualifier).
    - I(tag) and a non-path I(destination) must not contain whitespace;
      this mirrors the platform's own restriction on these fields and
      catches invalid input before any call is made.
    - A file I(destination) must be a canonical path under C(/var/log/)
      with no C(..) traversal segment and must name a file, not a
      directory -- C(/var/log) and C(/var/log/) are both rejected. Note
      that the platform does not currently reject every unsafe variant of
      this on its own (for example, directory-destination requests), so
      this module's own validation is the enforcement point.
    - A rule with roughly 128-255 or more selectors can become impossible
      to delete due to a known platform defect; this module does not work
      around it and surfaces the platform's error as-is if it occurs.
    - A rule created against a brand-new C(/var/log/...) file that has never
      been written to on a given cluster node silently loses the matching
      messages on that node. The platform pushes the rule to every node, but
      only the node that served the create-rule call creates the file, and no
      error is reported. Confirmed live on OneFS 9.15.0.2 and 9.16.0.0
      clusters. This is a platform-level limitation -- the PAPI has no
      per-node file-creation call for this module to make. It does not affect
      a destination file that already exists on every node.
    - To recover a node that is not logging, create the file on that node and
      send its C(syslogd) a SIGHUP (for example, create the file with
      C(touch) and then reload C(syslogd)). Creating the file alone is not
      enough. This needs root shell access on each node and is not done
      through the API.
    - A non-path I(destination) is matched against configured server names
      with an exact, case-sensitive comparison (for example C(Splunk) and
      C(splunk) are treated as different servers).
    - This module manages syslog routing rules only. It is unrelated to
      OneFS audit syslog forwarding (C(isi audit settings)), which is a
      separate feature with its own configuration surface.
    - Rules configured by any means other than this module's API calls
      (for example, directly through the OneFS CLI or WebUI in a way that
      bypasses the PAPI endpoint) are not guaranteed to be visible to or
      manageable by this module.
    - The modules present in this collection named as 'dellemc.powerscale'
      are built to support the Dell PowerScale storage platform.
"""

EXAMPLES = r"""
- name: Create a rule routing all errors to a server
  dellemc.powerscale.syslog_rule:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"
    name: "rule1"
    selectors:
      - facility: "*"
        severity: "error"
    destination: "splunk"
    state: "present"

- name: Create a rule routing auth warnings to a file, with a tag
  dellemc.powerscale.syslog_rule:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"
    name: "rule2"
    selectors:
      - facility: "auth"
        severity: "warning"
        qualifier: "equal_to"
    tag: "auth-events"
    destination: "/var/log/auth_events.log"
    state: "present"

- name: Remove a rule
  dellemc.powerscale.syslog_rule:
    onefs_host: "{{ onefs_host }}"
    port_no: "{{ port_no }}"
    api_user: "{{ api_user }}"
    api_password: "{{ api_password }}"
    verify_ssl: "{{ verify_ssl }}"
    name: "rule1"
    state: "absent"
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
            description: The rule configuration before changes.
            type: dict
        after:
            description: The rule configuration after changes.
            type: dict
syslog_rule_details:
    description: The current syslog routing rule configuration after module
                 execution. Empty when the rule does not exist (e.g. after
                 a successful removal).
    type: dict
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
    sample: {
        "name": "rule1",
        "selectors": [{"facility": "*", "severity": "error"}],
        "tag": null,
        "destination": "splunk"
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
    DEFAULT_QUALIFIER,
    is_path_destination,
    selectors_equal,
    validate_destination,
    validate_fields,
    validate_name,
    validate_selectors,
    validate_tag_or_non_path_destination,
)

LOG = utils.get_logger("syslog_rule")


def _rule_snapshot(rule):
    """Build the user-facing details dict from a raw rule API object.

    The platform's wire format nests selectors/tag under `rule_definition`
    and uses `rule_name` rather than `name` -- confirmed against a live
    OneFS 9.15.0.0 cluster (``GET /platform/25/syslog/rules/{name}``
    returns ``{"rule_name": ..., "destination": ..., "rule_definition":
    {"selector": [...], "tag": ...}}``). This module presents a flat
    `name`/`selectors`/`tag`/`destination` shape to the playbook author.
    """
    if not rule:
        return {}
    definition = rule.get("rule_definition") or {}
    return {
        "name": rule.get("rule_name"),
        "selectors": list(definition.get("selector", [])),
        "tag": definition.get("tag"),
        "destination": rule.get("destination"),
    }


def _normalize_selectors_for_wire(selectors):
    """Strip Ansible's auto-filled ``qualifier: None`` from each selector
    and send an explicit ``equal_to`` instead (FR-1.5 / Q6).

    Ansible normalizes an unspecified suboption to ``None`` rather than
    omitting the key; sending that literal ``null`` to the platform is
    rejected -- confirmed live against OneFS 9.15.0.0 -- as an invalid
    enum value for ``qualifier`` instead of being treated as "not set"."""
    normalized = []
    for selector in selectors:
        selector = dict(selector)
        if selector.get("qualifier") is None:
            selector["qualifier"] = DEFAULT_QUALIFIER
        normalized.append(selector)
    return normalized


def _rule_body(params):
    """Build a create-rule PAPI body from module params (flat shape ->
    the platform's nested `rule_definition` wire format)."""
    definition = {"selector": _normalize_selectors_for_wire(params["selectors"])}
    if params.get("tag") is not None:
        definition["tag"] = params["tag"]
    return {
        "rule_name": params["name"],
        "destination": params["destination"],
        "rule_definition": definition,
    }


def _restore_body(existing_rule):
    """Build a create-rule body from an existing (raw, nested-shape) rule
    dict (for replace-with-restore), omitting a null `tag` rather than
    sending it."""
    definition = existing_rule.get("rule_definition") or {}
    restored = {"selector": definition.get("selector", [])}
    if definition.get("tag") is not None:
        restored["tag"] = definition.get("tag")
    return {
        "rule_name": existing_rule.get("rule_name"),
        "destination": existing_rule.get("destination"),
        "rule_definition": restored,
    }


def _rule_preview(params):
    """Build the user-facing details dict directly from flat module params
    (used for check-mode/diff previews of a rule that is not yet real).

    Selectors are normalized the same way `_rule_body()` normalizes them
    for the wire, so a diff/check-mode preview shows the same `qualifier`
    value (``equal_to`` rather than ``null``) that a real run would
    actually persist."""
    return {
        "name": params["name"],
        "selectors": _normalize_selectors_for_wire(params["selectors"]),
        "tag": params.get("tag"),
        "destination": params["destination"],
    }


def _rules_equal(desired_params, existing_rule):
    """Compare desired (flat) params against an existing (raw, nested-shape)
    rule."""
    definition = existing_rule.get("rule_definition") or {}
    if not selectors_equal(desired_params["selectors"], definition.get("selector")):
        return False
    if desired_params.get("tag") != definition.get("tag"):
        return False
    if desired_params["destination"] != existing_rule.get("destination"):
        return False
    return True


class SyslogRule(object):
    """Class with syslog routing rule management operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(self.get_syslog_rule_parameters())

        self.module = AnsibleModule(
            argument_spec=self.module_params,
            supports_check_mode=True,
            required_if=[
                ("state", "present", ["selectors", "destination"]),
            ],
        )

        self.result = {"changed": False, "syslog_rule_details": {}}

        prereqs_validate = utils.validate_module_pre_reqs(self.module.params)
        if prereqs_validate and not prereqs_validate["all_packages_found"]:
            self.module.fail_json(msg=prereqs_validate["error_message"])

        self.syslog_api = SyslogApi(self.module)
        LOG.info("Got syslog API instance for PowerScale")

    @staticmethod
    def get_syslog_rule_parameters():
        """Get module-specific parameters."""
        return {
            "name": {"type": "str", "required": True},
            "selectors": {
                "type": "list",
                "elements": "dict",
                "required": False,
                "options": {
                    "facility": {"type": "str", "required": True},
                    "severity": {"type": "str", "required": True},
                    "qualifier": {
                        "type": "str",
                        "choices": [
                            "equal_to", "greater_than", "greater_than_equal_to",
                            "less_than", "less_than_equal_to",
                        ],
                    },
                },
            },
            "tag": {"type": "str", "required": False},
            "destination": {"type": "str", "required": False},
            "state": {
                "type": "str",
                "choices": ["present", "absent"],
                "default": "present",
            },
        }

    def fail_with_exception(self, exc, context):
        if isinstance(exc, SyslogValidationError):
            msg = f"{context}: " + "; ".join(exc.errors)
        else:
            msg = f"{context}: {str(exc)}"
        LOG.error(msg)
        self.module.fail_json(msg=msg)


class SyslogRuleHandler:
    """Handle the syslog_rule module's create/replace/remove decision."""

    def validate_present(self, params):
        validations = [
            lambda: validate_name(params["name"]),
            lambda: validate_selectors(params["selectors"]),
            lambda: validate_destination(params["destination"]),
        ]
        if params.get("tag") is not None:
            validations.append(
                lambda: validate_tag_or_non_path_destination(params["tag"], "tag"))
        validate_fields(validations)

    def validate_absent(self, params):
        validate_fields([lambda: validate_name(params["name"])])

    def assert_destination_server_exists(self, rule_obj, destination):
        """Confirm a non-path destination names a configured server,
        matching case-sensitively (ER Q21 / server-name exactness)."""
        if is_path_destination(destination):
            return
        names = set(rule_obj.syslog_api.list_servers())
        if destination not in names:
            msg = (
                f"destination '{destination}' does not name a configured "
                f"syslog server. No change was made."
            )
            LOG.error(msg)
            rule_obj.module.fail_json(msg=msg)

    def handle_present(self, rule_obj, params, existing):
        if existing is None:
            self.assert_destination_server_exists(rule_obj, params["destination"])
            after = _rule_preview(params)
            if not rule_obj.module.check_mode:
                rule_obj.syslog_api.create_rule(_rule_body(params))
            rule_obj.result["changed"] = True
            if rule_obj.module._diff:
                rule_obj.result["diff"] = {"before": {}, "after": after}
            return after

        if _rules_equal(params, existing):
            return _rule_snapshot(existing)

        # Replace-with-restore: validate the full request (including
        # destination existence), DELETE the original, POST the new rule.
        self.assert_destination_server_exists(rule_obj, params["destination"])
        before = _rule_snapshot(existing)
        after = _rule_preview(params)

        if rule_obj.module.check_mode:
            rule_obj.result["changed"] = True
            if rule_obj.module._diff:
                rule_obj.result["diff"] = {"before": before, "after": after}
            return after

        rule_obj.syslog_api.delete_rule(params["name"])
        try:
            rule_obj.syslog_api.create_rule(_rule_body(params))
        except SyslogApiError as create_error:
            try:
                rule_obj.syslog_api.create_rule(_restore_body(existing))
            except SyslogApiError:
                msg = (
                    f"Failed to replace rule '{params['name']}' "
                    f"({create_error.message}), and failed to restore the "
                    f"original rule. The original rule definition was: "
                    f"{before}. Manual recovery is required."
                )
                LOG.error(msg)
                rule_obj.module.fail_json(msg=msg)
                return None
            msg = (
                f"Failed to replace rule '{params['name']}': "
                f"{create_error.message}. The original rule was restored."
            )
            LOG.error(msg)
            rule_obj.module.fail_json(msg=msg)
            return None

        rule_obj.result["changed"] = True
        if rule_obj.module._diff:
            rule_obj.result["diff"] = {"before": before, "after": after}
        return after

    def handle_absent(self, rule_obj, params, existing):
        if existing is None:
            return {}
        before = _rule_snapshot(existing)
        if not rule_obj.module.check_mode:
            rule_obj.syslog_api.delete_rule(params["name"])
        rule_obj.result["changed"] = True
        if rule_obj.module._diff:
            rule_obj.result["diff"] = {"before": before, "after": {}}
        return {}

    def handle(self, rule_obj):
        params = rule_obj.module.params
        try:
            rule_obj.syslog_api.assert_onefs_915_or_later()
            if params["state"] == "present":
                self.validate_present(params)
            else:
                self.validate_absent(params)

            existing = rule_obj.syslog_api.get_rule(params["name"])

            if params["state"] == "present":
                details = self.handle_present(rule_obj, params, existing)
            else:
                details = self.handle_absent(rule_obj, params, existing)
        except (SyslogValidationError, SyslogVersionError,
                SyslogConnectivityError, SyslogApiError) as exc:
            rule_obj.fail_with_exception(exc, "syslog_rule operation failed")
            return

        rule_obj.result["syslog_rule_details"] = details
        rule_obj.module.exit_json(**rule_obj.result)


def main():
    """Create PowerScale SyslogRule object and perform action on it
    based on user input from playbook."""
    obj = SyslogRule()
    SyslogRuleHandler().handle(obj)


if __name__ == "__main__":
    main()
