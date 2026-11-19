# Multi-Party Authorization: Privileged Action Coverage

This page lists every Multi-Party Authorization (MPA) privileged action on PowerScale and the
`dellemc.powerscale` module that handles it, or why no module does. When MPA is enabled, OneFS holds
a privileged action until a registered approver approves its MPA request.

## Source of Truth

The cluster is authoritative: `GET /platform/23/mpa/settings/privilege-action/metadata` on an
MPA-enabled cluster, or `isi mpa settings pa-metadata list`. The table below is a documented
baseline built from two Dell sources, which disagree:

- OneFS 9.14.0.0 CLI Administration Guide, Table 139 (14 actions).
- Dell InfoHub, "Dell PowerScale: Administrative Security with Multi-Party Authorization", Table 2,
  "OneFS MPA privileged actions" for OneFS 9.12 (13 actions, with action IDs).

The baseline is their union, 15 actions. `upload_trust_anchor` appears only in the InfoHub table.
"Disable syslog access logging config" and "Modify snapshot name" appear only in Table 139, and their
action IDs are not published (marked *provisional*).

The unit test `tests/unit/plugins/module_utils/test_mpa_action_coverage.py` fails when an action in
the saved metadata (`mpa_privilege_action_metadata.json`) has no entry in
`mpa_action_coverage.json`. When a live capture is available, replace the saved metadata with it
and update the mapping until the test passes.

## Coverage

| Service | Action ID | Action | Owning module | Out-of-scope reason |
|---------|-----------|--------|---------------|---------------------|
| mpa | `register_approval_admin` | Register approval admin | — | Needs the approver's own authenticator app (TOTP); not automatable without handling one-time codes |
| mpa | `upload_trust_anchor` | Upload a trust anchor certificate | `mpa_dell_approval` (planned) | — |
| cli | `cli_mpa_check` | CLI MPA check | — | Interactive CLI elevation check, for example to root under Root Lockdown |
| hardening | `apply_hardening` | Apply a hardening profile | `hardening` | — |
| hardening | `disable_hardening` | Disable a hardening profile | `hardening` | — |
| s3 | `reduce_immutable_bucket_retention` | Reduce immutable bucket retention | `s3_bucket` (retention added by ER-Ansible-BR29112-001) | — |
| s3 | `modify_server_access_logging_config` | Modify server access logging config | — | No module exposes bucket access logging; recorded gap |
| platform | `reduce_immutable_bucket_retention` | Reduce immutable bucket retention | `s3_bucket` (retention added by ER-Ansible-BR29112-001) | — |
| platform | `modify_server_access_logging_config` | Modify server access logging config | — | No module exposes bucket access logging; recorded gap |
| platform | `disable_syslog_access_logging_config` *(provisional)* | Disable syslog access logging config | — | Zone setting `syslog_access_logging`, not exposed by `s3_zone_settings` |
| snapshot | `delete_snapshot` | Delete a snapshot | `snapshot` | — |
| snapshot | `modify_snapshot` | Modify a snapshot | `snapshot` | — |
| snapshot | `delete_snapshot_schedule` | Delete a snapshot schedule | `snapshotschedule` | — |
| snapshot | `modify_snapshot_schedule` | Modify a snapshot schedule | `snapshotschedule` | — |
| snapshot | `modify_snapshot_name` *(provisional)* | Rename a snapshot with an expiration date | `snapshot` | — |

Owning modules handle a held action through the shared handler
(`plugins/module_utils/storage/dell/mpa_handler.py`): they fail with the MPA request ID, or, with
`mpa_wait_for_approval: true`, wait for approval and retry once.

## Candidate Modules

| Module | Decision | Reason |
|--------|----------|--------|
| `writable_snapshots` | Out of scope | Creates and deletes writable snapshots; the gated snapshot actions apply to snapshots and schedules |
| `s3_global_settings` | Out of scope | Sets ports, HTTPS-only and the service state; none is privileged |
| `s3_zone_settings` | Out of scope today | Its options are not privileged. The zone API also has `syslog_access_logging` (gated), which the module does not expose; see follow-up 1 |
| `settings` | Out of scope | Email, NTP, cluster identity and owner; none is privileged |

## Follow-Up Items

1. `s3_zone_settings`: if `syslog_access_logging` is added, run the update through `mpa_handler.run_gated()`.
2. `s3_bucket`: bucket access logging (`access_logging`, `target_bucket`, `log_prefix`) is not exposed; adding it needs `mpa_handler.run_gated()`. No engineering requirement covers it yet.
3. `s3_bucket` retention reduction: delivered by ER-Ansible-BR29112-001, using `mpa_handler.run_gated()`.
4. `mpa_dell_approval`: the trust-anchor upload is itself privileged once MPA is enabled, so it must run through `mpa_handler`.
5. Replace the documented baseline with a live capture and confirm the two provisional action IDs.
