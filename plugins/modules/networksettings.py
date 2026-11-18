#!/usr/bin/python
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2022-2024, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

""" Ansible module for managing network settings on PowerScale"""
from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

DOCUMENTATION = r'''
---
module: networksettings

version_added: "1.5.0"

short_description: Manages Network Settings on PowerScale Storage System
description:
- Managing Network Settings on the PowerScale Storage System includes
  modifying and retrieving details of network settings.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Meenakshi Dembi (@dembim) <ansible.team@dell.com>

options:
  enable_source_routing:
    description:
    - The value for enabling or disabling source based routing.
    type: bool
  state:
    description:
    - State of network settings.
    type: str
    required: true
    choices: ["present"]
attributes:
  check_mode:
    description: Runs task to validate without performing action on the target machine.
    support: full
  diff_mode:
    description: Runs the task to report the changes made or to be made.
    support: full
'''

EXAMPLES = r'''
- name: Get Network settings
  dellemc.powerscale.networksettings:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    state: "{{state_present}}"

- name: Enable source based routing
  dellemc.powerscale.networksettings:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    enable_source_routing: true
    state: "{{state_present}}"

- name: Disable source based routing
  dellemc.powerscale.networksettings:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    enable_source_routing: false
    state: "{{state_present}}"
'''

RETURN = r'''
changed:
    description: Whether or not the resource has changed.
    returned: always
    type: bool
    sample: "false"
network_settings:
    description: Details of the network settings.
    returned: always
    type: complex
    contains:
        default_groupnet:
            description: Default client-side DNS settings for non-multitenancy aware programs.
            type: str
        sbr:
            description: Enable or disable source based routing.
            type: str
        sc_rebalance_delay:
            description: Delay in seconds for IP rebalance.
            type: int
        tcp_ports:
            description: List of client TCP ports.
            type: list
    sample: {
        "settings": {
            "default_groupnet": "groupnet0",
            "sbr": "false",
            "sc_rebalance_delay": "0",
            "tcp_ports": [
                "2049",
                "445"
            ]
        }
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
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import check_diff_utils

# initialize the logger
LOG = utils.get_logger('networksettings')


class NetworkSettings(object):
    """Class with  Network Settings operations"""

    def __init__(self):
        """ Define all parameters required by this module"""

        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_network_settings_parameters())

        # initialize the ansible module
        # Story-74631-part1 Phase 3 (ER FR-3.3): check mode enabled so
        # --check validates compliance without mutating the cluster.
        self.module = AnsibleModule(
            argument_spec=self.module_params, supports_check_mode=True)

        PREREQS_VALIDATE = utils.validate_module_pre_reqs(self.module.params)
        if PREREQS_VALIDATE \
                and not PREREQS_VALIDATE["all_packages_found"]:
            self.module.fail_json(
                msg=PREREQS_VALIDATE["error_message"])

        self.api_client = utils.get_powerscale_connection(self.module.params)
        self.isi_sdk = utils.get_powerscale_sdk()
        LOG.info('Got python SDK instance for provisioning on PowerScale')
        check_mode_msg = f'Check mode flag is {self.module.check_mode}'
        LOG.info(check_mode_msg)
        self.network_api = self.isi_sdk.NetworkApi(self.api_client)

    def get_network_settings(self):
        """
        Get network settings details
        :return: If exists returns the details of the network settings
        """
        try:
            network_settings = self.network_api.get_network_external()
            return network_settings.to_dict()
        except Exception as e:
            error_message = 'Retrieving details of network settings failed ' \
                            'with error: %s ' % (e)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def modify_network_settings(self, settings):
        """
        Modify network settings.
        :param settings: Value of network settings which need to be updated
        :return: True if modify is successful

        Story-74631-part1 Phase 3 (ER FR-3.3): the write call is skipped in
        check mode so that --check never mutates the cluster.
        """
        try:
            if not self.module.check_mode:
                self.network_api.update_network_external(settings)
        except Exception as e:
            error_message = 'Modifying network settings failed with ' \
                            'error: %s' % (e)
            LOG.error(error_message)
            self.module.fail_json(msg=error_message)

    def get_network_setting_parameters(self, enable_source_routing):
        """
        Construct dictionary of parameters for updating network settings
        :param enable_source_routing: Value of source based routing parameter
        :return: Dictionary of parameters for updating network settings
        """
        network_settings_params = {}
        network_settings_params['sbr'] = enable_source_routing
        return network_settings_params

    def perform_module_operation(self):
        """
        Perform different actions based on parameters chosen in playbook
        """
        result = dict(
            changed=False,
            network_settings=[]
        )
        enable_source_routing = self.module.params['enable_source_routing']

        existing_network_settings = self.get_network_settings()

        if enable_source_routing is not None and (existing_network_settings['settings']['sbr'] != enable_source_routing):
            network_setting_params = self.get_network_setting_parameters(enable_source_routing)
            # Story-74631-part1 Phase 6 (ER FR-6, FR-7): diff is only
            # populated when diff mode is requested, and contains only the
            # keys that actually differ.
            if self.module._diff:
                before = {'sbr': existing_network_settings['settings']['sbr']}
                diff = check_diff_utils.compute_diff(
                    before, network_setting_params,
                    exclude_keys=check_diff_utils.no_log_keys(self.module_params))
                result['diff'] = diff
            self.modify_network_settings(network_setting_params)
            result['changed'] = True

        if not self.module.check_mode and result['changed']:
            result['network_settings'] = self.get_network_settings()
        else:
            result['network_settings'] = existing_network_settings

        self.module.exit_json(**result)


def get_network_settings_parameters():
    """This method provide parameter required for the ansible Network Settings
    module on PowerScale"""
    return dict(
        enable_source_routing=dict(type='bool'),
        state=dict(required=True, type='str', choices=['present']))


def main():
    """ Create PowerScale network settings object and perform actions on it
        based on user input from playbook"""
    obj = NetworkSettings()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
