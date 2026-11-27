# -*- coding: utf-8 -*-
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2019-2024, Dell Technologies

from __future__ import absolute_import, division, print_function
__metaclass__ = type


class ModuleDocFragment(object):
    # Documentation fragment for PowerScale (powerscale)
    DOCUMENTATION = r'''
    options:
        onefs_host:
            description:
            - IP address or FQDN of the PowerScale cluster.
            type: str
            required: true
        port_no:
            description:
            - Port number of the PowerScale cluster.It defaults to 8080 if
              not specified.
            type: str
            required: false
            default: '8080'
        verify_ssl:
            description:
            - boolean variable to specify whether to validate SSL
              certificate or not.
            - C(true) - indicates that the SSL certificate should be
              verified.
            - C(false) - indicates that the SSL certificate should not be
              verified.
            type: bool
            required: true
            choices: [true, false]
        api_user:
            type: str
            description:
            - username of the PowerScale cluster.
            required: true
        api_password:
            type: str
            description:
            - the password of the PowerScale cluster.
            required: true
    requirements:
      - A Dell PowerScale Storage system running OneFS 9.12.x, 9.13.x, 9.15.x or 9.16.x.
      - Ansible-core 2.17 or later.
      - Python 3.11, 3.12 or 3.13.
    notes:
      - The modules present in this collection named as 'dellemc.powerscale'
        are built to support the Dell PowerScale storage platform.
    '''
