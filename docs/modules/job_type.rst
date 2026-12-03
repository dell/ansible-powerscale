.. Copyright © 2026 Dell Inc. or its subsidiaries. All Rights Reserved.

.. _job_type_module:


job_type -- Manage persistent job type settings on a PowerScale Storage System
==============================================================================

.. contents::
   :local:
   :depth: 1


Synopsis
--------

Managing job types on PowerScale storage system includes modifying the persistent default settings of a platform-defined job type.

This module acts on persistent job type settings. It does not start, stop or control running jobs; use :ref:`dellemc.powerscale.job <job_module>` for those.

To only read job type settings, use :ref:`dellemc.powerscale.job_type_info <job_type_info_module>`.

Job types are platform-defined; they cannot be created or deleted.



Requirements
------------
The below requirements are needed on the host that executes this module.

- A Dell PowerScale Storage system running OneFS 9.12.x, 9.13.x, 9.15.x or 9.16.x.
- Ansible-core 2.17 or later.
- Python 3.11, 3.12 or 3.13.



Parameters
----------

  job_type_id (True, str, None)
    The identifier of the job type, exactly as the platform uses it, for example :literal:`FSAnalyze`.


  schedule (optional, str, None)
    The schedule of the job type, in the schedule expression format accepted by the platform, for example :literal:`every day at 11pm`.

    The platform may store the schedule in a normalized form, for example :literal:`every day at 11:00pm`. The value returned is the one read back from the cluster.

    Omit this option to leave the schedule unchanged.

    Specify :literal:`null` or an empty string :literal:`""` to clear the schedule.


  enabled (optional, bool, None)
    Whether the job type is enabled.

    Omit this option to leave the enabled state unchanged.


  priority (optional, int, None)
    The default priority of the job type, an integer from :literal:`1` to :literal:`10`.

    Lower numbers preempt higher numbers.

    Omit this option to leave the priority unchanged.


  policy (optional, str, None)
    The impact policy of the job type, for example :literal:`LOW` or :literal:`OFF_HOURS`.

    The policy must already exist on the cluster. The name is matched without regard to case and is stored in the form the platform uses.

    Omit this option to leave the impact policy unchanged.


  consec_job_non_success_alert_severity (optional, str, None)
    The severity of the alert raised when the job type fails consecutively the number of times set by :emphasis:`consec\_job\_non\_success\_alert\_threshold`.

    Requires OneFS 9.15 or later.

    Omit this option to leave the alert severity unchanged.

    Valid choices are :literal:`info`, :literal:`warning`, :literal:`critical`, :literal:`emergency`.


  consec_job_non_success_alert_threshold (optional, int, None)
    The number of consecutive failed runs of the job type that raises an alert, an integer from :literal:`0` to :literal:`20`. :literal:`0` disables the alert.

    Requires OneFS 9.15 or later.

    Omit this option to leave the alert threshold unchanged.


  max_job_instances_history (optional, int, None)
    The maximum number of job run records kept in the report database for the job type, an integer of at least :literal:`1`.

    Requires OneFS 9.15 or later.

    Omit this option to leave the report history retention unchanged.


  state (optional, str, present)
    The state of the job type settings.

    Job types are platform-defined and cannot be created or deleted, so :literal:`present` is the only valid value.

    Valid choices are :literal:`present`.


  onefs_host (True, str, None)
    IP address or FQDN of the PowerScale cluster.


  port_no (False, str, 8080)
    Port number of the PowerScale cluster.It defaults to 8080 if not specified.


  verify_ssl (True, bool, None)
    boolean variable to specify whether to validate SSL certificate or not.

    :literal:`true` - indicates that the SSL certificate should be verified.

    :literal:`false` - indicates that the SSL certificate should not be verified.


  api_user (True, str, None)
    username of the PowerScale cluster.


  api_password (True, str, None)
    the password of the PowerScale cluster.





Notes
-----

.. note::
   - Only the settings specified in the task are changed. At least one setting must be specified.
   - Modifying a job type requires the :literal:`ISI_PRIV_JOB_ENGINE` privilege with write access. Without it the run fails with a message naming the privilege.
   - The :emphasis:`consec\_job\_non\_success\_alert\_severity`, :emphasis:`consec\_job\_non\_success\_alert\_threshold` and :emphasis:`max\_job\_instances\_history` options require OneFS 9.15 or later. On older clusters the run fails naming the setting and the OneFS version. The other options work on every supported OneFS version.
   - The platform may store a schedule in a normalized form, for example :literal:`every day at 11pm` as :literal:`every day at 11:00pm`. The module compares the settings read before and after the run, so an equivalent schedule is not reported as a change.
   - For :emphasis:`schedule`, omitting the option leaves it unchanged, :literal:`null` or an empty string clears it, and any other value sets it.
   - Hidden job types are internal job types used by the system. They can be modified as well as visible ones; change them with care.
   - All invalid values are reported in a single message before any change is made.
   - This module supports :literal:`check_mode` and :literal:`diff` mode. In check mode the change is predicted from the values given; a schedule the platform would store in a normalized form can be reported as a change.
   - The modules present in this collection named as 'dellemc.powerscale' are built to support the Dell PowerScale storage platform.




Examples
--------

.. code-block:: yaml+jinja

    
    - name: Set the schedule of the FSAnalyze job type
      dellemc.powerscale.job_type:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        job_type_id: "FSAnalyze"
        schedule: "every day at 11pm"

    - name: Clear the schedule of the FSAnalyze job type
      dellemc.powerscale.job_type:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        job_type_id: "FSAnalyze"
        schedule: ""

    - name: Disable the Dedupe job type
      dellemc.powerscale.job_type:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        job_type_id: "Dedupe"
        enabled: false

    - name: Set the priority of the MediaScan job type
      dellemc.powerscale.job_type:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        job_type_id: "MediaScan"
        priority: 6

    - name: Assign the OFF_HOURS impact policy to the Dedupe job type
      dellemc.powerscale.job_type:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        job_type_id: "Dedupe"
        policy: "OFF_HOURS"

    - name: Preview a priority change without applying it
      dellemc.powerscale.job_type:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        job_type_id: "Dedupe"
        priority: 4
      check_mode: true
      diff: true

    - name: Raise a critical alert after three consecutive failed FlexProtect runs
      dellemc.powerscale.job_type:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        job_type_id: "FlexProtect"
        consec_job_non_success_alert_severity: "critical"
        consec_job_non_success_alert_threshold: 3

    - name: Keep the last 1000 TreeDelete run records
      dellemc.powerscale.job_type:
        onefs_host: "{{onefs_host}}"
        api_user: "{{api_user}}"
        api_password: "{{api_password}}"
        verify_ssl: "{{verify_ssl}}"
        job_type_id: "TreeDelete"
        max_job_instances_history: 1000



Return Values
-------------

changed (always, bool, false)
  A boolean indicating if the task had to make changes.


job_type_details (always, dict, {'allow_multiple_instances': False, 'consec_job_non_success_alert_severity': 'info', 'consec_job_non_success_alert_threshold': 3, 'current_consec_job_non_success_streak': 0, 'description': 'Gather information about the file system.', 'enabled': True, 'hidden': False, 'id': 'FSAnalyze', 'max_job_instances_history': 5000, 'policy': 'LOW', 'priority': 6, 'schedule': 'every day at 11:00pm'})
  The job type settings as read from the cluster after the run.
  In check mode, the current settings; the predicted values are in :literal:`diff.after` when diff mode is enabled.


  id (, str, )
    The identifier of the job type.


  description (, str, )
    A description of the job type.


  enabled (, bool, )
    Whether the job type is enabled.


  schedule (, str, )
    The schedule of the job type, or null if none.


  priority (, int, )
    The priority of the job type.


  policy (, str, )
    The impact policy of the job type.


  hidden (, bool, )
    Whether the job type is hidden.


  allow_multiple_instances (, bool, )
    Whether multiple instances of the job type can run concurrently.


  exclusion_set (, str, )
    The exclusion set of the job type. Returned on OneFS versions earlier than 9.15.


  consec_job_non_success_alert_severity (, str, )
    The severity of the alert raised after consecutive failed runs. Returned on OneFS 9.15 or later.


  consec_job_non_success_alert_threshold (, int, )
    The number of consecutive failed runs that raises an alert; :literal:`0` means the alert is disabled. Returned on OneFS 9.15 or later.


  current_consec_job_non_success_streak (, int, )
    The current number of consecutive failed runs. Read-only. Returned on OneFS 9.15 or later.


  max_job_instances_history (, int, )
    The maximum number of job run records kept in the report database. Returned on OneFS 9.15 or later.


diff (When diff mode is enabled and a setting changed, dict, {'before': {'priority': 4}, 'after': {'priority': 6}})
  The settings that changed, or would change in check mode.
  :literal:`before` holds the values read from the cluster before the run and :literal:`after` the values read back after it (the desired values in check mode).


  before (, dict, )
    The changed settings before the run.


  after (, dict, )
    The changed settings after the run.





Status
------





Authors
~~~~~~~

- Mangirish Kenkare (@MangirishK)



See Also
--------

.. seealso::
   :ref:`job_module`


.. seealso::
   :ref:`job_type_info_module`
