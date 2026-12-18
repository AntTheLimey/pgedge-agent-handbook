---
title: Test Restores and Stop Recovery at a Named Target
consequence: breaks
topology: distributed-caution
---

## Test Restores and Stop Recovery at a Named Target

A backup never restored is untested. Restore regularly to a separate
host and check the data before you rely on it. Recovery without a target
replays all archived WAL, including the change you meant to undo.

**Avoid:** no recovery target, so replay runs to the end of the
archive and reapplies the accidental delete

```ini
# postgresql.conf on the host being restored
restore_command = 'pgbackrest --stanza=orders archive-get %f "%p"'
```

**Use:** stop just before the target and pause for inspection

```ini
# postgresql.conf on the host being restored
restore_command = 'pgbackrest --stanza=orders archive-get %f "%p"'
recovery_target_time = '2026-11-30 14:05:00+00'
recovery_target_inclusive = off
recovery_target_action = 'pause'
```

pgBackRest writes these settings when its restore runs with
`--type=time`, `--target` and `--target-action`. Set only one target:
`recovery_target_time`, `_lsn`, `_name`, `_xid` or `recovery_target`.
Postgres refuses more than one. `recovery_target_inclusive` and
`recovery_target_action` only modify it.
Give `recovery_target_time` a numeric UTC offset or full time zone
name, not an abbreviation. The target must fall after the end of the
restored base backup.

`recovery_target_action = 'pause'` lets you inspect the data before
recovery ends. `pause` needs `hot_standby` on, or it behaves like
`shutdown`. If the archive runs out before the target, the server stops
with a fatal error.

Before a risky change, create a named restore point, so recovery can
stop there with `recovery_target_name` instead of a guessed time.

```sql
SELECT pg_create_restore_point('before_orders_archive_migration');
```

Check a test restore before you trust it:

```sql
SELECT pg_is_in_recovery();
SELECT pg_last_xact_replay_timestamp();
SELECT count(*) FROM orders WHERE created_at >= now() - interval '1 day';
```

**On a multi-master cluster:** Run test restores on a separate host that
is not part of the cluster. Before the restored copy starts, remove
`spock` from `shared_preload_libraries`, so Spock does not run with the
configuration copied from the source node. Do not recover a live Spock
node to an earlier point in place and let it rejoin. Its apply workers
resume from the restored replication origins, but each provider's slot
has moved past those positions, and the other nodes already hold the
changes the node made after the restore point. To replace a node's
data, follow the rule on rebuilding a Spock node.

Reference: [Postgres recovery target settings](https://www.postgresql.org/docs/current/runtime-config-wal.html#RUNTIME-CONFIG-WAL-RECOVERY-TARGET)
