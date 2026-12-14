#!/usr/bin/python
# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or
# https://www.gnu.org/licenses/gpl-3.0.txt)

"""Ansible module for uploading Dell approval artifacts for MPA on PowerScale"""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r'''
---
module: mpa_dell_approval

version_added: '3.12.0'

short_description: Upload Dell approval artifacts for Multi-Party Authorization on PowerScale
description:
- Upload a Dell-issued trust anchor certificate to a PowerScale cluster.
- Upload a Dell-signed approval for a pending Multi-Party Authorization (MPA)
  request.
- The files are read on the Ansible controller. Their content and paths are
  never logged or returned.
- This module requires OneFS 9.14 or later.

extends_documentation_fragment:
  - dellemc.powerscale.powerscale

author:
- Sankaranarayanan RM (@sankaranarayanan-rm)

options:
  trust_anchor_path:
    description:
    - Path on the Ansible controller to the Dell root CA certificate file.
    - The file is sent Base64 encoded as a C(Digital_Sign) trust anchor and
      must be at most 8192 characters once encoded.
    type: path
  trust_anchor_name:
    description:
    - Name of the trust anchor on the cluster.
    - When a trust anchor with this name is already uploaded, the module does
      not upload it again unless I(force) is C(true).
    - Without a name, the module cannot detect a repeat upload.
    type: str
  force:
    description:
    - Upload the trust anchor even if one with the same name exists.
    type: bool
    default: false
  signed_approval_path:
    description:
    - Path on the Ansible controller to the Dell-signed approval file.
    - The file must be JSON with C(signed_payload) and C(signature), where
      C(signature) holds C(digest) and C(cert_chain).
    - Requires I(request_id).
    type: path
  request_id:
    description:
    - ID of the pending MPA request the signed approval is for.
    - Required with I(signed_approval_path).
    type: str
  mpa_wait_for_approval:
    description:
    - With MPA enabled, uploading a trust anchor is itself a privileged
      action. When C(true), wait until its MPA request is approved and then
      retry the upload once.
    - When C(false), the module fails with the MPA request ID.
    type: bool
    default: false
  mpa_wait_timeout:
    description:
    - Seconds to wait for MPA approval of the trust-anchor upload.
    type: int
    default: 600

notes:
- The I(check_mode) is supported. Check mode reads the files and the
  cluster state but uploads nothing.
- Uploading a trust anchor needs the C(ISI_PRIV_MPA_SETTINGS_GLOBAL)
  privilege, and uploading a signed approval needs
  C(ISI_PRIV_SIGNED_APPROVAL_UPLOAD).
- A signed approval is uploaded only for a pending request. For an approved
  or completed request the module reports C(changed=false).
- An approval that fails signature verification leaves the request pending.
- This module does not approve or reject on-premises MPA requests and takes
  no one-time codes.
'''

EXAMPLES = r'''
- name: Upload the Dell root CA as an MPA trust anchor
  dellemc.powerscale.mpa_dell_approval:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    trust_anchor_path: "/secure/dell_root_ca.pem"
    trust_anchor_name: "dell-root-ca"

- name: Upload the Dell-signed approval for a pending MPA request
  dellemc.powerscale.mpa_dell_approval:
    onefs_host: "{{onefs_host}}"
    api_user: "{{api_user}}"
    api_password: "{{api_password}}"
    verify_ssl: "{{verify_ssl}}"
    signed_approval_path: "/secure/signed_approval.json"
    request_id: "{{request_id}}"
'''

RETURN = r'''
changed:
    description: Whether anything was uploaded, or would be in check mode.
    returned: always
    type: bool

trust_anchor:
    description: The result of the trust-anchor upload.
    returned: when I(trust_anchor_path) is set
    type: dict
    contains:
        name:
            description: The trust anchor name, if given.
            type: str
        uploaded:
            description: Whether the trust anchor was uploaded, or would be
              in check mode.
            type: bool
        serial_number:
            description: The serial number on the cluster, when known.
            type: str
    sample: {"name": "dell-root-ca", "uploaded": true,
             "serial_number": "1A2B3C"}

signed_approval:
    description: The result of the signed-approval upload.
    returned: when I(signed_approval_path) is set
    type: dict
    contains:
        request_id:
            description: The MPA request ID.
            type: str
        uploaded:
            description: Whether the signed approval was uploaded, or would
              be in check mode.
            type: bool
        status:
            description: The request status after the upload.
            type: str
    sample: {"request_id": "paareq0123456789abcdef", "uploaded": true,
             "status": "approved"}
'''

import base64
import json

from ansible.module_utils.basic import AnsibleModule
from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils, mpa_utils, mpa_handler

LOG = utils.get_logger('mpa_dell_approval')

TRUST_ANCHORS_PATH = mpa_utils.MPA_API_PATH + '/trust-anchors'
SIGNED_APPROVAL_PATH = mpa_utils.MPA_API_PATH + '/signed-approval/%s'
REQUESTS_PATH = mpa_utils.MPA_API_PATH + '/requests/%s'
CERT_TYPE = 'Digital_Sign'
CERT_DATA_MAX = 8192
TRUST_ANCHOR_PRIVILEGE = 'ISI_PRIV_MPA_SETTINGS_GLOBAL'
SIGNED_APPROVAL_PRIVILEGE = 'ISI_PRIV_SIGNED_APPROVAL_UPLOAD'
FORMAT_ERROR = 'The signed approval file must be JSON with signed_payload ' \
               'and signature (digest, cert_chain)'


def error_text(error):
    """Return the cluster error messages, without the request body."""
    try:
        errors = json.loads(error.body).get('errors') or []
        messages = [e.get('message') for e in errors
                    if isinstance(e, dict) and e.get('message')]
        if messages:
            return '; '.join(messages)
    except (AttributeError, TypeError, ValueError):
        pass
    return utils.determine_error(error)


class MpaDellApproval(object):
    """Class with Dell approval upload operations"""

    def __init__(self):
        """Define all parameters required by this module"""
        self.module_params = utils.get_powerscale_management_host_parameters()
        self.module_params.update(get_mpa_dell_approval_parameters())

        self.module = AnsibleModule(
            argument_spec=self.module_params,
            required_one_of=[('trust_anchor_path', 'signed_approval_path')],
            required_by={'signed_approval_path': 'request_id'},
            supports_check_mode=True
        )

        PREREQS_VALIDATE = utils.validate_module_pre_reqs(self.module.params)
        if PREREQS_VALIDATE \
                and not PREREQS_VALIDATE["all_packages_found"]:
            self.module.fail_json(
                msg=PREREQS_VALIDATE["error_message"])

        self.api_client = utils.get_powerscale_connection(self.module.params)
        self.isi_sdk = utils.get_powerscale_sdk()
        LOG.info('Got the isi_sdk instance for authorization on to PowerScale')

    def fail(self, msg, **kwargs):
        LOG.error(msg)
        self.module.fail_json(msg=msg, **kwargs)

    def read_file(self, path, what):
        """Read a file without exposing its path or content on failure."""
        try:
            with open(path, 'rb') as handle:
                return handle.read()
        except (IOError, OSError):
            self.fail('Unable to read the %s file' % what)

    def fail_api(self, error, action, privilege, **kwargs):
        text = error_text(error)
        if getattr(error, 'status', None) == 403:
            self.fail('%s requires %s: %s' % (action, privilege, text),
                      **kwargs)
        self.fail('%s failed: %s' % (action, text), **kwargs)

    # Trust anchor

    def existing_anchor(self, name):
        """Return the uploaded trust anchor with this name, if any."""
        response = mpa_utils.mpa_get(self.module, self.api_client,
                                     TRUST_ANCHORS_PATH) or {}
        for cert in response.get('certificates') or []:
            if cert.get('cert_name') == name:
                return cert
        return None

    def upload_trust_anchor(self):
        params = self.module.params
        name = params['trust_anchor_name']
        cert_data = base64.b64encode(
            self.read_file(params['trust_anchor_path'], 'trust anchor')) \
            .decode('ascii')
        if len(cert_data) > CERT_DATA_MAX:
            self.fail('The trust anchor is larger than the %d characters the '
                      'cluster accepts once Base64 encoded' % CERT_DATA_MAX)
        result = {'name': name, 'uploaded': False, 'serial_number': None}
        if name and not params['force']:
            existing = self.existing_anchor(name)
            if existing:
                result['serial_number'] = existing.get('serial_number')
                return False, result
        result['uploaded'] = True
        if self.module.check_mode:
            return True, result
        body = {'cert_data': cert_data, 'cert_type': CERT_TYPE}
        if name:
            body['cert_name'] = name
        query = {'force': True} if params['force'] else {}
        try:
            response = mpa_handler.run_gated(
                self.module, self.api_client,
                lambda: mpa_utils.mpa_call(self.api_client, 'POST',
                                           TRUST_ANCHORS_PATH, body=body,
                                           query_params=query)) or {}
        except Exception as e:
            self.fail_api(e, 'Uploading the trust anchor',
                          TRUST_ANCHOR_PRIVILEGE)
        result['serial_number'] = response.get('serial_number')
        LOG.info('Uploaded MPA trust anchor %s', result['serial_number'])
        return True, result

    # Signed approval

    def read_signed_approval(self):
        try:
            data = json.loads(self.read_file(
                self.module.params['signed_approval_path'],
                'signed approval').decode('utf-8'))
            signature = data['signature']
            body = {'signed_payload': data['signed_payload'],
                    'signature': {'digest': signature['digest'],
                                  'cert_chain': signature['cert_chain']}}
        except (ValueError, TypeError, KeyError, AttributeError):
            self.fail(FORMAT_ERROR)
        if not all(isinstance(v, str) and v for v in (
                body['signed_payload'], body['signature']['digest'],
                body['signature']['cert_chain'])):
            self.fail(FORMAT_ERROR)
        return body

    def request_status(self, request_id):
        try:
            response = mpa_utils.mpa_call(self.api_client, 'GET',
                                          REQUESTS_PATH % request_id)
        except Exception as e:
            if getattr(e, 'status', None) == 404:
                self.fail("MPA request '%s' not found" % request_id)
            self.fail('Reading MPA request %s failed: %s'
                      % (request_id, error_text(e)))
        requests = (response or {}).get('requests') or []
        if not requests:
            self.fail("MPA request '%s' not found" % request_id)
        return requests[0].get('status')

    def upload_signed_approval(self):
        request_id = self.module.params['request_id']
        body = self.read_signed_approval()
        status = self.request_status(request_id)
        result = {'request_id': request_id, 'uploaded': False, 'status': status}
        if status in ('approved', 'completed'):
            return False, result
        if status != 'pending':
            self.fail('MPA request %s is %s; a signed approval can only be '
                      'uploaded for a pending request' % (request_id, status),
                      mpa_request_id=request_id, mpa_request_status=status)
        result['uploaded'] = True
        if self.module.check_mode:
            return True, result
        try:
            mpa_utils.mpa_call(self.api_client, 'PUT',
                               SIGNED_APPROVAL_PATH % request_id, body=body)
        except Exception as e:
            details = {'mpa_request_id': request_id,
                       'mpa_request_status': self.request_status(request_id)}
            if 'signature' in error_text(e).lower():
                self.fail('Signature verification failed for MPA request %s; '
                          'the request stays %s: %s'
                          % (request_id, details['mpa_request_status'],
                             error_text(e)), **details)
            self.fail_api(e, 'Uploading the signed approval',
                          SIGNED_APPROVAL_PRIVILEGE, **details)
        result['status'] = self.request_status(request_id)
        LOG.info('Uploaded the signed approval for MPA request %s', request_id)
        return True, result

    def perform_module_operation(self):
        """Perform the Dell approval upload operation"""
        mpa_utils.check_onefs_version(self.module, self.api_client,
                                      self.isi_sdk)
        params = self.module.params
        result = {'changed': False}
        if params['trust_anchor_path']:
            changed, result['trust_anchor'] = self.upload_trust_anchor()
            result['changed'] |= changed
        if params['signed_approval_path']:
            changed, result['signed_approval'] = self.upload_signed_approval()
            result['changed'] |= changed
        self.module.exit_json(**result)


def get_mpa_dell_approval_parameters():
    """Provide parameters required for the MPA Dell approval module"""
    return dict(
        trust_anchor_path={'type': 'path', 'no_log': True},
        trust_anchor_name={'type': 'str'},
        force={'type': 'bool', 'default': False},
        signed_approval_path={'type': 'path', 'no_log': True},
        request_id={'type': 'str'},
        **mpa_handler.mpa_parameters()
    )


def main():
    """Create the module object and perform the action"""
    obj = MpaDellApproval()
    obj.perform_module_operation()


if __name__ == '__main__':
    main()
