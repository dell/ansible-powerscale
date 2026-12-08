# Copyright (c) Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.
# Copyright: (c) 2026, Dell Technologies

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

"""Helper module for syslog remote-server and routing-rule operations on PowerScale.

This module talks directly to the OneFS PAPI `/platform/25/syslog/*` endpoints (no
`isilon-sdk` bindings exist for syslog). It provides:

- PAPI access for the nine syslog operations (list/get/create/delete servers;
  list/get/create/delete rules; cascade rule delete).
- A OneFS >= 9.15 minimum-version gate.
- Full pre-mutation input validation, including Safe Path Validation for
  `/var/log/...` file destinations.
- Comparison helpers used by the `syslog_server`/`syslog_rule` modules to
  determine idempotency.

No Ansible module parameter spec or CRUD orchestration lives here -- only the
helper layer consumed by the `syslog_server`, `syslog_server_info`,
`syslog_rule`, and `syslog_rule_info` modules.
"""

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

import ipaddress
import json
import re

from ansible.module_utils.urls import open_url
from ansible.module_utils.six.moves.urllib.error import URLError, HTTPError
from ansible.module_utils.six.moves.urllib.parse import quote

from ansible_collections.dellemc.powerscale.plugins.module_utils.storage.dell \
    import utils

try:
    from packaging.version import parse as parse_version
    HAS_PACKAGING = True
except ImportError:  # pragma: no cover - exercised only without packaging installed
    HAS_PACKAGING = False

LOG = utils.get_logger('syslog_helper')

SYSLOG_SERVERS_URI = "/platform/25/syslog/servers"
SYSLOG_RULES_URI = "/platform/25/syslog/rules"
CLUSTER_CONFIG_URI = "/platform/1/cluster/config"
SESSION_URI = "/session/1/session"
SESSION_COOKIE_NAMES = ('isisessid', 'isicsrf')
CONTENT_TYPE_JSON = 'application/json'

MIN_ONEFS_VERSION = "9.15"
MIN_VERSION_MESSAGE = (
    "This module requires OneFS 9.15 or later. The connected cluster does "
    "not meet the minimum supported version for syslog management."
)
PATH_NOT_FOUND_MESSAGE = "Path not found."

NAME_MIN_LEN = 1
NAME_MAX_LEN = 255
NAME_PATTERN = re.compile(r'^\w+$', re.ASCII)

HOST_MIN_LEN = 4
HOST_MAX_LEN = 255
# FQDN with a TLD (at least two alphabetic characters), each label 1-63 chars.
FQDN_PATTERN = re.compile(
    r'^(?=.{1,255}$)(?:[A-Za-z0-9]([A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+'
    r'[A-Za-z]{2,63}$'
)

PORT_MIN = 0
PORT_MAX = 65535

TAG_DESTINATION_MIN_LEN = 1
TAG_DESTINATION_MAX_LEN = 255

SELECTORS_MIN_COUNT = 1
SELECTORS_MAX_COUNT = 1024

FACILITY_VALUES = frozenset((
    "*", "kern", "user", "mail", "daemon", "auth", "syslog", "lpr", "news",
    "uucp", "cron", "authpriv", "ftp", "ntp", "security", "console",
    "local0", "local1", "local2", "local3", "local4", "local5", "local6",
    "local7",
    "audit", "cevents", "cifs", "ifs", "ifsaccess", "ifsidi",
    "ifsmaster", "ifssnap", "ifssstore", "istat", "lbfo", "mark", "nfs",
))

SEVERITY_VALUES = frozenset((
    "*", "emerg", "alert", "crit", "err", "error", "warning", "warn",
    "notice", "info", "debug", "none",
))

QUALIFIER_VALUES = frozenset((
    "equal_to", "greater_than", "greater_than_equal_to",
    "less_than", "less_than_equal_to",
))
DEFAULT_QUALIFIER = "equal_to"

# Severity aliases collapse platform synonyms to a canonical form for
# idempotency comparisons while preserving the user's original spelling on
# write (FR-1.5 / Q6).
SEVERITY_ALIASES = {
    "err": "error",
    "error": "error",
    "warn": "warning",
    "warning": "warning",
}

SAFE_LOG_PREFIX = "/var/log/"

# Reject NUL and other C0/C1 control characters (Req-SEC-I-7).
CONTROL_CHAR_PATTERN = re.compile(r'[\x00-\x1f\x7f-\x9f]')


class SyslogValidationError(Exception):
    """Raised when pre-mutation input validation fails.

    `errors` is a list of human-readable strings, one per invalid field, each
    naming the field and the allowed values/range.
    """

    def __init__(self, errors):
        if isinstance(errors, str):
            errors = [errors]
        self.errors = list(errors)
        super(SyslogValidationError, self).__init__("; ".join(self.errors))


class SyslogApiError(Exception):
    """Raised when the platform rejects a syslog PAPI call.

    Carries the platform's `code` and `message`, and `field` when supplied,
    per the uniform error-extraction contract (FR-014).
    """

    def __init__(self, message, code=None, field=None, http_status=None):
        self.message = message
        self.code = code
        self.field = field
        self.http_status = http_status
        super(SyslogApiError, self).__init__(message)


class SyslogVersionError(Exception):
    """Raised when the connected cluster is below the OneFS 9.15 minimum."""


class SyslogConnectivityError(Exception):
    """Raised when the PowerScale cluster cannot be reached."""


# ---------------------------------------------------------------------------
# Field validators
# ---------------------------------------------------------------------------

def _is_control_free(value):
    return not CONTROL_CHAR_PATTERN.search(value)


def _is_whitespace_free(value):
    return not any(ch.isspace() for ch in value)


def validate_name(name, field_name="name"):
    """Validate a server or rule `name`: 1-255 chars, ``^[A-Za-z0-9_]+$``."""
    errors = []
    if not isinstance(name, str) or not name:
        errors.append(
            f"{field_name} must be a non-empty string of 1-255 characters "
            f"matching ^[A-Za-z0-9_]+$")
        return errors
    if not _is_control_free(name):
        errors.append(f"{field_name} must not contain control characters")
        return errors
    if not (NAME_MIN_LEN <= len(name) <= NAME_MAX_LEN):
        errors.append(
            f"{field_name} must be between {NAME_MIN_LEN} and "
            f"{NAME_MAX_LEN} characters")
        return errors
    if not NAME_PATTERN.match(name):
        errors.append(
            f"{field_name} must match the pattern ^[A-Za-z0-9_]+$ "
            f"(letters, digits, and underscore only)")
    return errors


def _is_valid_ip(value):
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def validate_host(host, field_name="host"):
    """Validate `host`: 4-255 chars, IPv4/IPv6/FQDN with a TLD."""
    errors = []
    if not isinstance(host, str) or not host:
        errors.append(
            f"{field_name} must be a valid IPv4 address, IPv6 address, or "
            f"fully-qualified domain name between {HOST_MIN_LEN} and "
            f"{HOST_MAX_LEN} characters")
        return errors
    if not _is_control_free(host):
        errors.append(f"{field_name} must not contain control characters")
        return errors
    if not (HOST_MIN_LEN <= len(host) <= HOST_MAX_LEN):
        errors.append(
            f"{field_name} must be between {HOST_MIN_LEN} and "
            f"{HOST_MAX_LEN} characters")
        return errors
    if _is_valid_ip(host) or FQDN_PATTERN.match(host):
        return errors
    errors.append(
        f"{field_name} must be a valid IPv4 address, IPv6 address, or "
        f"fully-qualified domain name with a top-level domain")
    return errors


def validate_port(port, field_name="port"):
    """Validate `port`: integer 0-65535."""
    errors = []
    if isinstance(port, bool) or not isinstance(port, int):
        errors.append(f"{field_name} must be an integer between {PORT_MIN} "
                      f"and {PORT_MAX}")
        return errors
    if not (PORT_MIN <= port <= PORT_MAX):
        errors.append(f"{field_name} must be between {PORT_MIN} and "
                      f"{PORT_MAX}")
    return errors


def validate_tag_or_non_path_destination(value, field_name):
    """Validate `tag` or a non-path `destination`: 1-255 chars, no whitespace."""
    errors = []
    if not isinstance(value, str) or not value:
        errors.append(
            f"{field_name} must be a non-empty string of "
            f"{TAG_DESTINATION_MIN_LEN}-{TAG_DESTINATION_MAX_LEN} "
            f"characters with no whitespace")
        return errors
    if not _is_control_free(value):
        errors.append(f"{field_name} must not contain control characters")
        return errors
    if not (TAG_DESTINATION_MIN_LEN <= len(value) <= TAG_DESTINATION_MAX_LEN):
        errors.append(
            f"{field_name} must be between {TAG_DESTINATION_MIN_LEN} and "
            f"{TAG_DESTINATION_MAX_LEN} characters")
        return errors
    if not _is_whitespace_free(value):
        errors.append(f"{field_name} must not contain whitespace")
    return errors


def is_path_destination(destination):
    """A destination is a file path when it contains a ``/``; otherwise it
    names a server."""
    return isinstance(destination, str) and '/' in destination


def validate_safe_path(destination, field_name="destination"):
    """Safe Path Validation for a `/`-containing destination (Req-SEC-I-8).

    - Must start with ``/var/log/`` (slash-aware prefix check -- rejects
      look-alikes such as ``/var/logx.log``).
    - Must not contain a ``..`` segment anywhere (rejects traversal even
      after a valid-looking prefix).
    - Must not be exactly ``/var/log`` or end with a trailing ``/``
      (directory destinations are rejected).
    """
    errors = []
    if not isinstance(destination, str) or not destination:
        errors.append(f"{field_name} must be a non-empty string")
        return errors
    if not _is_control_free(destination):
        errors.append(f"{field_name} must not contain control characters")
        return errors
    if not (TAG_DESTINATION_MIN_LEN <= len(destination) <= TAG_DESTINATION_MAX_LEN):
        errors.append(
            f"{field_name} must be between {TAG_DESTINATION_MIN_LEN} and "
            f"{TAG_DESTINATION_MAX_LEN} characters")
        return errors
    if not _is_whitespace_free(destination):
        errors.append(f"{field_name} must not contain whitespace")
        return errors

    segments = destination.split('/')
    if '..' in segments:
        errors.append(
            f"{field_name} must not contain a '..' path traversal segment")
        return errors

    if destination == SAFE_LOG_PREFIX.rstrip('/'):
        errors.append(
            f"{field_name} must be a file under {SAFE_LOG_PREFIX}, not the "
            f"directory itself")
        return errors

    if not destination.startswith(SAFE_LOG_PREFIX):
        errors.append(
            f"{field_name} must start with the {SAFE_LOG_PREFIX} prefix")
        return errors

    if destination.endswith('/'):
        errors.append(f"{field_name} must name a file, not a directory "
                      f"(no trailing '/')")
        return errors

    if len(destination) == len(SAFE_LOG_PREFIX):
        errors.append(
            f"{field_name} must name a file under {SAFE_LOG_PREFIX}")
        return errors

    return errors


def validate_destination(destination, field_name="destination"):
    """Validate a rule `destination`: either a safe `/var/log/...` file path
    or a non-path server name."""
    if is_path_destination(destination):
        return validate_safe_path(destination, field_name)
    return validate_tag_or_non_path_destination(destination, field_name)


def validate_selector(selector, index):
    """Validate a single selector dict: `facility`/`severity` enums
    (case-sensitive, including ``*``), optional `qualifier` enum."""
    errors = []
    prefix = f"selectors[{index}]"
    if not isinstance(selector, dict):
        return [f"{prefix} must be a dict with facility and severity"]

    facility = selector.get('facility')
    if facility not in FACILITY_VALUES:
        errors.append(
            f"{prefix}.facility must be one of: "
            f"{', '.join(sorted(FACILITY_VALUES))}")

    severity = selector.get('severity')
    if severity not in SEVERITY_VALUES:
        errors.append(
            f"{prefix}.severity must be one of: "
            f"{', '.join(sorted(SEVERITY_VALUES))}")

    qualifier = selector.get('qualifier')
    if qualifier is not None and qualifier not in QUALIFIER_VALUES:
        errors.append(
            f"{prefix}.qualifier must be one of: "
            f"{', '.join(sorted(QUALIFIER_VALUES))}")

    return errors


def validate_selectors(selectors, field_name="selectors"):
    """Validate the full `selectors` list: 1-1024 entries, each a valid
    selector."""
    errors = []
    if not isinstance(selectors, list) or not selectors:
        errors.append(
            f"{field_name} must be a non-empty list of 1-"
            f"{SELECTORS_MAX_COUNT} selector entries")
        return errors
    if not (SELECTORS_MIN_COUNT <= len(selectors) <= SELECTORS_MAX_COUNT):
        errors.append(
            f"{field_name} must contain between {SELECTORS_MIN_COUNT} and "
            f"{SELECTORS_MAX_COUNT} entries")
        return errors
    for index, selector in enumerate(selectors):
        errors.extend(validate_selector(selector, index))
    return errors


def validate_fields(validations):
    """Validation aggregator: run every ``(validator, *args)`` tuple in
    `validations`, collect every failure, and raise a single
    :class:`SyslogValidationError` naming all invalid fields.

    :param validations: iterable of callables (each returning a list of
        error strings) already bound to their arguments, e.g.
        ``[lambda: validate_name(name), lambda: validate_host(host)]``.
    """
    errors = []
    for validator in validations:
        errors.extend(validator())
    if errors:
        raise SyslogValidationError(errors)


# ---------------------------------------------------------------------------
# Comparison helpers for idempotency (FR-1.5 / FR-008)
# ---------------------------------------------------------------------------

def severity_alias_equal(a, b):
    """Severity comparison treating `err`==`error` and `warn`==`warning`."""
    if a is None or b is None:
        return a == b
    return SEVERITY_ALIASES.get(a, a) == SEVERITY_ALIASES.get(b, b)


def _normalized_qualifier(qualifier):
    """An omitted qualifier is sent and compared as ``equal_to`` (D-08)."""
    return qualifier if qualifier is not None else DEFAULT_QUALIFIER


def _selector_key(selector):
    return (
        selector.get('facility'),
        SEVERITY_ALIASES.get(selector.get('severity'), selector.get('severity')),
        _normalized_qualifier(selector.get('qualifier')),
    )


def selectors_equal(desired, current):
    """Order-insensitive comparison of two selector lists."""
    if desired is None or current is None:
        return desired == current
    if len(desired) != len(current):
        return False
    desired_keys = sorted(_selector_key(s) for s in desired)
    current_keys = sorted(_selector_key(s) for s in current)
    return desired_keys == current_keys


def hosts_equal(desired, current):
    """Exact-string host comparison (case-sensitive)."""
    return desired == current


def ports_equal(desired, current):
    """Omitted port (``None``) is treated as different from any stored
    port value; two omitted ports are equal."""
    if desired is None and current is None:
        return True
    if desired is None or current is None:
        return False
    return desired == current


# ---------------------------------------------------------------------------
# Error extraction
# ---------------------------------------------------------------------------

def _parse_error_body(raw_body):
    """Parse a PAPI error body of shape ``{"errors": [{"code", "message",
    "field"}]}``. Falls back to the raw text when it is not JSON."""
    if not raw_body:
        return None, "Unknown error", None
    try:
        parsed = json.loads(raw_body)
    except (ValueError, TypeError):
        return None, raw_body if isinstance(raw_body, str) else str(raw_body), None

    errors = parsed.get('errors') if isinstance(parsed, dict) else None
    if errors:
        first = errors[0]
        return first.get('code'), first.get('message', 'Unknown error'), \
            first.get('field')
    message = parsed.get('message') if isinstance(parsed, dict) else None
    return None, message or str(parsed), None


def extract_error(http_error):
    """Extract `code`, `message`, and `field` (when supplied) from an
    :class:`HTTPError` raised by a syslog PAPI call."""
    try:
        raw_body = http_error.read()
        if isinstance(raw_body, bytes):
            raw_body = raw_body.decode('utf-8', errors='replace')
    except Exception:  # pragma: no cover - defensive, body already consumed
        raw_body = None
    code, message, field = _parse_error_body(raw_body)
    return code, message, field


# ---------------------------------------------------------------------------
# PAPI access
# ---------------------------------------------------------------------------

class SyslogApi(object):
    """Direct-PAPI REST helper for syslog server and rule management."""

    def __init__(self, module):
        self.module = module
        params = module.params
        self.host = params['onefs_host']
        self.port = params.get('port_no') or '8080'
        self.username = params['api_user']
        self.password = params['api_password']
        self.verify_ssl = params.get('verify_ssl', False)
        self.base_url = f"https://{self.host}:{self.port}"
        self._version_checked = False
        self._cookie_header = None
        self._csrf_token = None

    def _get_url(self, uri):
        return f"{self.base_url}{uri}"

    def _create_session(self):
        """Log in with a PAPI session. A session works whether or not HTTP
        Basic authentication is enabled on the cluster (the STIG hardening
        profile turns Basic authentication off)."""
        body = json.dumps({
            'username': self.username,
            'password': self.password,
            'services': ['platform'],
        })
        resp = open_url(
            self._get_url(SESSION_URI), data=body, method='POST',
            headers={'Content-Type': CONTENT_TYPE_JSON,
                     'Accept': CONTENT_TYPE_JSON},
            validate_certs=self.verify_ssl, timeout=30,
        )
        headers = resp.headers
        raw = headers.get_all('Set-Cookie') if hasattr(headers, 'get_all') \
            else [headers.get('Set-Cookie')]
        cookies = {}
        for item in raw or []:
            if item:
                name, separator, rest = item.partition('=')
                if separator:
                    cookies[name.strip()] = rest.split(';')[0]
        if 'isisessid' not in cookies:
            raise SyslogApiError(
                f"The PowerScale cluster '{self.host}' did not return a "
                f"session after login.")
        self._cookie_header = '; '.join(
            f"{name}={cookies[name]}" for name in SESSION_COOKIE_NAMES
            if name in cookies)
        self._csrf_token = cookies.get('isicsrf') or \
            headers.get('X-CSRF-Token') or ''

    def _delete_session(self):
        """Log out. A failure here must never hide the result of the call
        that was made with the session."""
        if not self._cookie_header:
            return
        try:
            open_url(
                self._get_url(SESSION_URI), method='DELETE',
                headers={'Cookie': self._cookie_header},
                validate_certs=self.verify_ssl, timeout=30,
            )
        except Exception as e:  # pylint: disable=broad-except
            LOG.debug("Session logout failed: %s", type(e).__name__)
        finally:
            self._cookie_header = None
            self._csrf_token = None

    def _request(self, uri, method='GET', data=None):
        """Make an authenticated PAPI request with a session login, then
        log out.

        Raises:
            SyslogVersionError: on a syslog-endpoint 404 "Path not found."
                (maps to the OneFS minimum-version message).
            SyslogApiError: on any other platform error, carrying `code`,
                `message`, and `field` when supplied.
            SyslogConnectivityError: when the cluster cannot be reached.
        """
        try:
            self._create_session()
            try:
                headers = {
                    'Content-Type': CONTENT_TYPE_JSON,
                    'Accept': CONTENT_TYPE_JSON,
                    'Cookie': self._cookie_header,
                    'X-CSRF-Token': self._csrf_token,
                    'Referer': self.base_url,
                }
                body = json.dumps(data) if data is not None else None
                resp = open_url(
                    self._get_url(uri), data=body, headers=headers,
                    method=method, validate_certs=self.verify_ssl,
                    timeout=30,
                )
                resp_data = resp.read()
            finally:
                self._delete_session()
            if resp_data:
                try:
                    return json.loads(resp_data)
                except (ValueError, TypeError):
                    return {}
            return {}
        except HTTPError as e:
            code, message, field = extract_error(e)
            if e.code == 404 and message == PATH_NOT_FOUND_MESSAGE:
                raise SyslogVersionError(MIN_VERSION_MESSAGE)
            raise SyslogApiError(message, code=code, field=field,
                                 http_status=e.code)
        except URLError as e:
            raise SyslogConnectivityError(
                f"Unable to connect to PowerScale cluster '{self.host}': "
                f"{e.reason}")

    # -- Version gate ------------------------------------------------------

    def assert_onefs_915_or_later(self):
        """Read ``onefs_version.release`` from the cluster config and fail
        with the minimum-version message on an older release. Must be
        called before any syslog call, including in check mode."""
        if self._version_checked:
            return
        if not HAS_PACKAGING:  # pragma: no cover - environment guard
            self._version_checked = True
            return
        try:
            config = self._request(CLUSTER_CONFIG_URI, method='GET')
        except SyslogApiError as e:
            # A rejected login must stop here, so a wrong password is tried
            # once and not again by the caller's own request.
            if e.http_status == 401:
                raise
            # Any other platform error here is not a version-gate failure;
            # let the caller's own request surface it.
            self._version_checked = True
            return
        release = (config or {}).get('onefs_version', {}).get('release')
        if release and parse_version(_normalize_release(release)) < \
                parse_version(MIN_ONEFS_VERSION):
            raise SyslogVersionError(MIN_VERSION_MESSAGE)
        self._version_checked = True

    # -- Servers -------------------------------------------------------

    def list_servers(self):
        result = self._request(SYSLOG_SERVERS_URI, method='GET')
        return result.get('servers', [])

    def get_server(self, name):
        """Fetch one server by name. The platform returns HTTP 404
        (``AEC_NOT_FOUND``) rather than an empty ``servers`` list for an
        unknown name -- confirmed against a live OneFS 9.15.0.0 cluster."""
        try:
            result = self._request(
                f"{SYSLOG_SERVERS_URI}/{quote(name, safe='')}", method='GET')
        except SyslogApiError as e:
            if e.http_status == 404:
                return None
            raise
        servers = result.get('servers', [])
        return servers[0] if servers else None

    def create_server(self, body):
        return self._request(SYSLOG_SERVERS_URI, method='POST', data=body)

    def delete_server(self, name):
        return self._request(
            f"{SYSLOG_SERVERS_URI}/{quote(name, safe='')}", method='DELETE')

    def delete_server_rules(self, name):
        """Cascade-delete all rules attached to a server. The platform
        returns 404 when there are no rules -- treated as a no-op success
        (D-09)."""
        try:
            return self._request(
                f"{SYSLOG_SERVERS_URI}/{quote(name, safe='')}/rules",
                method='DELETE')
        except SyslogApiError as e:
            if e.http_status == 404 or (e.message and 'not found' in e.message.lower()):
                return {}
            raise

    # -- Rules ---------------------------------------------------------

    def list_rules(self):
        result = self._request(SYSLOG_RULES_URI, method='GET')
        return result.get('rules', [])

    def get_rule(self, name):
        """Fetch one rule by name. The platform returns HTTP 404
        (``AEC_NOT_FOUND``) rather than an empty ``rules`` list for an
        unknown name -- confirmed against a live OneFS 9.15.0.0 cluster."""
        try:
            result = self._request(
                f"{SYSLOG_RULES_URI}/{quote(name, safe='')}", method='GET')
        except SyslogApiError as e:
            if e.http_status == 404:
                return None
            raise
        rules = result.get('rules', [])
        return rules[0] if rules else None

    def create_rule(self, body):
        return self._request(SYSLOG_RULES_URI, method='POST', data=body)

    def delete_rule(self, name):
        return self._request(
            f"{SYSLOG_RULES_URI}/{quote(name, safe='')}", method='DELETE')


def _normalize_release(release):
    """Normalize a OneFS release string (e.g. "9.15.0.0") down to a
    dotted-pair for comparison against :data:`MIN_ONEFS_VERSION`."""
    parts = release.split('.')
    return '.'.join(parts[:2]) if len(parts) >= 2 else release
