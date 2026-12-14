.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _smartquota_module:


smartquota -- Manage Smart Quotas on PowerScale
===============================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Manages Smart Quotas on a PowerScale storage system. This includes getting details, modifying, creating and deleting Smart Quotas.



Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system running OneFS 9.12.x, 9.13.x, 9.15.x or 9.16.x.
- Ansible\-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  path (True, str, None)
    The path on which the quota will be imposed.

    For system access zone, the path is absolute. For all other access zones, the path is a relative path from the base of the access zone.


  quota_type (True, str, None)
    The type of quota which will be imposed on the path.


  user_name (optional, str, None)
    The name of the user account for which quota operations will be performed.


  group_name (optional, str, None)
    The name of the group for which quota operations will be performed.


  access_zone (optional, str, system)
    This option mentions the zone in which the user/group exists.

    For a non\-system access zone, the path relative to the non\-system Access Zone's base directory has to be given.

    For a system access zone, the absolute path has to be given.


  provider_type (optional, str, local)
    This option defines the type which is used to authenticate the user/group.

    If the :emphasis:`provider\_type` is 'ads' then the domain name of the Active Directory Server has to be mentioned in the :emphasis:`user\_name`. The format for the :emphasis:`user\_name` should be 'DOMAIN\_NAME\\user\_name' or "DOMAIN\_NAME\\\\user\_name".

    This option acts as a filter for all operations except creation.


  description (optional, str, None)
    A description of the quota.

    Maximum length is 1024 characters.


  labels (optional, str, None)
    A string of labels for the quota, comma\-separated.

    Maximum length is 1024 characters.


  force (optional, bool, None)
    Whether to force creation of a quota on the root of /ifs.


  quota (optional, dict, None)
    Specifies Smart Quota parameters.


    include_snapshots (optional, bool, False)
      Whether to include the snapshots in the quota or not.


    include_overheads (optional, bool, None)
      Whether to include the data protection overheads in the quota or not.

      If not passed during quota creation then quota will be created excluding the overheads.

      This parameter is supported for SDK 8.1.1


    thresholds_on (optional, str, None)
      For SDK 9.0.0 the parameter :emphasis:`include\_overheads` is deprecated and :emphasis:`thresholds\_on` is used.


    advisory_limit_size (optional, float, None)
      The threshold value after which the advisory notification will be sent.


    soft_limit_size (optional, float, None)
      Threshold value after which the soft limit exceeded notification will be sent and the :emphasis:`soft\_grace` period will start.

      Write access will be restricted after the grace period expires.

      Both :emphasis:`soft\_grace\_period` and either :emphasis:`soft\_limit\_size` or :emphasis:`percent\_soft` are required to modify soft threshold for the quota.

      Mutually exclusive with :emphasis:`percent\_soft`.


    soft_grace_period (optional, int, None)
      Grace Period after the soft limit for quota is exceeded.

      After the grace period, the write access to the quota will be restricted.

      Required when :emphasis:`soft\_limit\_size` or :emphasis:`percent\_soft` is set.


    period_unit (optional, str, None)
      Unit of the time period for :emphasis:`soft\_grace\_period`.

      For months the number of days is assumed to be 30 days.

      This parameter is required only if the :emphasis:`soft\_grace\_period`\ , is specified.


    hard_limit_size (optional, float, None)
      Threshold value after which a hard limit exceeded notification will be sent.

      Write access will be restricted after the hard limit is exceeded.


    cap_unit (optional, str, None)
      Unit of storage for the hard, soft and advisory limits.

      This parameter is required if any of the hard, soft or advisory limits is specified.


    percent_soft (optional, float, None)
      The soft threshold as a percentage of the hard limit.

      Must be between 0.01 and 99.99.

      Mutually exclusive with :emphasis:`soft\_limit\_size`.

      Requires :emphasis:`hard\_limit\_size` to be set.

      Both :emphasis:`soft\_grace\_period` and either :emphasis:`soft\_limit\_size` or :emphasis:`percent\_soft` are required to modify soft threshold for the quota.


    percent_advisory (optional, float, None)
      The advisory threshold as a percentage of the hard limit.

      Must be between 0.01 and 99.99.

      Mutually exclusive with :emphasis:`advisory\_limit\_size`.

      Requires :emphasis:`hard\_limit\_size` to be set.


    container (optional, bool, False)
      If :literal:`true`\ , SMB shares using the quota directory see the quota thresholds as share size.



  quota_notification_rules (optional, list, None)
    List of notification rules to configure for the Smart Quota.

    Each rule defines a :emphasis:`condition` and :emphasis:`threshold` at which it triggers, along with one or more actions.

    Set to an empty list to delete all custom notification rules for the quota and revert it to the global default notification rules.

    This parameter requires the quota to already exist, or to be created in the same task via :emphasis:`quota`.


    id (optional, str, None)
      The system\-assigned Id of an existing notification rule.

      Required to update or delete a specific rule. Omit when creating a new rule.


    condition (optional, str, None)
      The condition that triggers the notification rule.

      This field cannot be changed after the rule is created; changing it will delete and recreate the rule.


    threshold (optional, str, None)
      The quota threshold that the rule monitors.

      This field cannot be changed after the rule is created; changing it will delete and recreate the rule.


    action_alert (optional, bool, None)
      Whether to send a cluster alert when the rule matches.


    action_email_owner (optional, bool, None)
      Whether to email the quota domain owner when the rule matches.


    action_email_address (optional, list, None)
      List of email addresses to notify when the rule matches.


    holdoff (optional, int, None)
      Time in seconds to wait before sending another notification after the rule has triggered.

      Required for instant notification conditions (:emphasis:`exceeded`, :emphasis:`denied`).

      Mutually exclusive with :emphasis:`schedule`.


    schedule (optional, str, None)
      The isidate compatible natural language description of the schedule on which recurring notifications are sent, for example :literal:`every day at 2am` or :literal:`every Sunday at 2am`.

      Required for ongoing notification conditions (:emphasis:`violated`, :emphasis:`expired`).

      Mutually exclusive with :emphasis:`holdoff`.


    state (optional, str, present)
      Whether this specific notification rule should exist or not.

      :literal:`present` creates the rule if :emphasis:`id` is not given, or updates it if :emphasis:`id` matches an existing rule.

      :literal:`absent` deletes the rule identified by :emphasis:`id`.



  state (True, str, None)
    Define whether the Smart Quota should exist or not.

    :literal:`present` \- indicates that the Smart Quota should exist on the system.

    :literal:`absent` \- indicates that the Smart Quota should not exist on the system.


  onefs_host (True, str, None)
    IP address or FQDN of the PowerScale cluster.


  port_no (False, str, 8080)
    Port number of the PowerScale cluster.It defaults to 8080 if not specified.


  verify_ssl (True, bool, None)
    boolean variable to specify whether to validate SSL certificate or not.

    :literal:`true` \- indicates that the SSL certificate should be verified.

    :literal:`false` \- indicates that the SSL certificate should not be verified.


  api_user (True, str, None)
    username of the PowerScale cluster.


  api_password (True, str, None)
    the password of the PowerScale cluster.





Notes
-----

.. note::
   - To perform any operation, path, quota\_type and state are mandatory parameters.
   - There can be two quotas for each type per directory, one with snapshots included and one without snapshots included.
   - The :emphasis:`check\_mode` is supported.
   - Once the limits are assigned, then the quota cannot be converted to accounting. Only modification to the threshold limits is permitted.
   - Running with \-\-diff returns diff.before/diff.after reflecting the :emphasis:`quota\_notification\_rules` state immediately before and after the change. :emphasis:`quota` threshold changes are not currently reflected in diff.
   - :emphasis:`quota\_notification\_rules` requires the target quota to already exist, or to be created in the same task via :emphasis:`quota`. If a quota is created in the same task and its notification rule(s) then fail to be created, the module fails with an error explicitly stating that the quota was created but its notification rules were not; the quota is not rolled back.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Create a Quota for a User excluding snapshot
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "user"
        user_name: "{{user_name}}"
        access_zone: "sample-zone"
        provider_type: "local"
        quota:
          include_overheads: false
          advisory_limit_size: "{{advisory_limit_size}}"
          soft_limit_size: "{{soft_limit_size}}"
          soft_grace_period: "{{soft_grace_period}}"
          period_unit: "{{period_unit}}"
          hard_limit_size: "{{hard_limit_size}}"
          cap_unit: "{{cap_unit}}"
        state: "present"

    - name: Create a Quota for a Directory for accounting includes snapshots
        and data protection overheads
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "directory"
        quota:
          include_snapshots: true
          include_overheads: true
        state: "present"

    - name: Create default-user Quota for a Directory with snaps and overheads
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "default-user"
        quota:
          include_snapshots: true
          include_overheads: true
        state: "present"

    - name: Get a Quota Details for a Group
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "group"
        group_name: "{{user_name}}"
        access_zone: "sample-zone"
        provider_type: "local"
        quota:
          include_snapshots: true
        state: "present"

    - name: Update Quota for a User
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "user"
        user_name: "{{user_name}}"
        access_zone: "sample-zone"
        provider_type: "local"
        quota:
          include_snapshots: true
          include_overheads: true
          advisory_limit_size: "{{new_advisory_limit_size}}"
          hard_limit_size: "{{new_hard_limit_size}}"
          cap_unit: "{{cap_unit}}"
        state: "present"

    - name: Modify Soft Limit and Grace period of default-user Quota
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "default-user"
        access_zone: "sample-zone"
        quota:
          include_snapshots: true
          include_overheads: true
          soft_limit_size: "{{soft_limit_size}}"
          cap_unit: "{{cap_unit}}"
          soft_grace_period: "{{soft_grace_period}}"
          period_unit: "{{period_unit}}"
        state: "present"

    - name: Delete a Quota for a Directory
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "directory"
        quota:
          include_snapshots: true
        state: "absent"

    - name: Delete Quota for a default-group
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "default-group"
        quota:
          include_snapshots: true
        state: "absent"

    - name: Create a default-directory Quota with description and labels
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "default-directory"
        description: "Production data quota"
        labels: "prod,tier1"
        quota:
          thresholds_on: "fs_logical_size"
          hard_limit_size: 10
          cap_unit: "TB"
          include_snapshots: false
        state: "present"

    - name: Create a Quota with percent-based thresholds and force
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "directory"
        force: true
        quota:
          thresholds_on: "fs_logical_size"
          hard_limit_size: 10
          cap_unit: "TB"
          percent_soft: 80.0
          percent_advisory: 50.0
          soft_grace_period: 14
          period_unit: "days"
          include_snapshots: false
        state: "present"

    - name: Update description and labels on an existing Quota
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "directory"
        description: "Updated quota description"
        labels: "updated,labels"
        quota:
          include_snapshots: false
        state: "present"

    - name: Create a notification rule for a Quota
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "directory"
        quota_notification_rules:
          - condition: "exceeded"
            threshold: "advisory"
            action_alert: true
            holdoff: 3600
        state: "present"

    - name: Create a notification rule for the violated condition with a schedule
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "directory"
        quota_notification_rules:
          - condition: "violated"
            threshold: "advisory"
            schedule: "every day at 2am"
            action_email_address:
              - "admin@example.com"
        state: "present"

    - name: Update a notification rule's actions by id
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "directory"
        quota_notification_rules:
          - id: "<notification_rule_id>"
            action_alert: false
            action_email_owner: true
        state: "present"

    - name: Delete a specific notification rule by id
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "directory"
        quota_notification_rules:
          - id: "<notification_rule_id>"
            state: "absent"
        state: "present"

    - name: Delete all notification rules for a Quota
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "directory"
        quota_notification_rules: []
        state: "present"

    - name: Create a Quota and its notification rules in a single task
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "directory"
        quota:
          thresholds_on: "fs_logical_size"
          hard_limit_size: 10
          cap_unit: "TB"
          include_snapshots: false
        quota_notification_rules:
          - condition: "exceeded"
            threshold: "hard"
            action_alert: true
            action_email_owner: true
        state: "present"

    - name: Preview a notification rule change with check_mode and diff
      dellemc.powerscale.smartquota:
        onefs_host: "{{onefs_host}}"
        verify_ssl: "{{verify_ssl}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        path: "<path>"
        quota_type: "directory"
        quota_notification_rules:
          - condition: "exceeded"
            threshold: "advisory"
            action_alert: true
        state: "present"
      check_mode: true
      diff: true



Return Values
-------------

changed (always, bool, true)
  Whether or not the resource has changed.


diff (When diff mode is enabled and a quota_notification_rules change is detected., dict, {'before': [], 'after': [{'action_alert': True, 'action_email_address': None, 'action_email_owner': False, 'condition': 'exceeded', 'id': 'id1', 'threshold': 'advisory'}]})
  The before/after diff of the quota notification rules when running in diff mode.


  before (, list, )
    The notification rules configured for the quota before the change.


  after (, list, )
    The notification rules configured for the quota after the change.




quota_details (When Quota exists., complex, {'container': True, 'description': '', 'efficiency_ratio': None, 'enforced': False, 'id': 'iddd', 'include_snapshots': False, 'labels': '', 'linked': False, 'notifications': 'default', 'path': 'VALUE_SPECIFIED_IN_NO_LOG_PARAMETER', 'persona': {'id': 'UID:9355', 'name': 'test_user_12', 'type': 'user'}, 'ready': True, 'reduction_ratio': None, 'thresholds': {'advisory': None, 'advisory_exceeded': False, 'advisory_last_exceeded': None, 'hard': None, 'hard_exceeded': False, 'hard_last_exceeded': None, 'percent_advisory': None, 'percent_soft': None, 'soft': None, 'soft_exceeded': False, 'soft_grace': None, 'soft_last_exceeded': None}, 'thresholds_on': 'applogicalsize', 'type': 'user', 'usage': {'applogical': 0, 'applogical_ready': True, 'fslogical': 0, 'fslogical_ready': True, 'fsphysical': 0, 'fsphysical_ready': False, 'inodes': 0, 'inodes_ready': True, 'physical': 0, 'physical_data': 0, 'physical_data_ready': True, 'physical_protection': 0, 'physical_protection_ready': True, 'physical_ready': True, 'shadow_refs': 0, 'shadow_refs_ready': True}})
  The quota details.


  id (, str, 2nQKAAEAAAAAAAAAAAAAQIMCAAAAAAAA)
    The ID of the Quota.


  enforced (, bool, True)
    Whether the limits are enforced on Quota or not.


  container (, bool, True)
    If :literal:`true`\ , SMB shares using the quota directory see the quota thresholds as share size.


  thresholds (, dict, {'advisory': 3221225472, 'advisory(GB)': '3.0', 'advisory_exceeded': False, 'advisory_last_exceeded': 0, 'hard': 6442450944, 'hard(GB)': '6.0', 'hard_exceeded': False, 'hard_last_exceeded': 0, 'soft': 5368709120, 'soft(GB)': '5.0', 'soft_exceeded': False, 'soft_grace': 3024000, 'soft_last_exceeded': 0})
    Includes information about all the limits imposed on quota. The limits are mentioned in bytes and :emphasis:`soft\_grace` is in seconds.


  type (, str, directory)
    The type of Quota.


  usage (, dict, {'inodes': 1, 'logical': 0, 'physical': 2048})
    The Quota usage.


  notification_rules (, list, [{'action_alert': True, 'action_email_address': None, 'action_email_owner': False, 'condition': 'exceeded', 'id': 'id1', 'threshold': 'advisory'}])
    The list of notification rules configured for the Quota.






Status
------





Authors
~~~~~~~

- P Srinivas Rao (@srinivas-rao5) <ansible.team@dell.com>
- Kritika Bhateja(@Kritika-Bhateja-03) <ansible.team.dell.com>)

