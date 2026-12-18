---
title: Watch Conflict Resolutions, Lag and Slot Retention Together
consequence: hygiene
topology: distributed-caution
---

## Watch Conflict Resolutions, Lag and Slot Retention Together

Each reading means little alone: low lag does not show a slot that nobody
reads, and an empty conflict table can mean nobody turned on recording.
Read them together.

**Avoid:** one reading taken alone

```sql
SELECT origin_name, receiver_name, replication_lag
FROM spock.lag_tracker;
-- Low lag here does not show a slot that nobody reads.
```

**Use:** lag, slot state and conflict records read together

```sql
-- Lag for each pair of nodes.
SELECT origin_name, receiver_name, commit_timestamp,
       replication_lag_bytes, replication_lag
FROM spock.lag_tracker;

-- Slots on this node, and how much WAL each one keeps.
SELECT slot_name, active,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn))
           AS retained_wal
FROM pg_replication_slots
WHERE plugin = 'spock_output';

-- Tables with the most resolved conflicts in the last day.
SELECT relname, conflict_type, count(*)
FROM spock.resolutions
WHERE log_time > now() - interval '1 day'
GROUP BY relname, conflict_type
ORDER BY count(*) DESC;
```

An inactive slot that keeps growing means its subscriber is not
reading. The node keeps that WAL until the subscriber returns, the slot
is dropped, or `max_slot_wal_keep_size` invalidates the slot. Without
that limit, the disk can fill.

| Setting | Default | Effect |
| --- | --- | --- |
| `spock.save_resolutions` | `off` | Spock writes resolved conflicts to `spock.resolutions` only when `on` |
| `spock.conflict_log_level` | `LOG` | Level at which Spock logs each conflict |
| `spock.resolutions_retention_days` | `100` | Spock deletes `spock.resolutions` rows older than this; `0` turns off automatic cleanup |

`spock.resolutions` records only three conflict types: `insert_exists`,
`delete_missing` and `delete_exists`. An update to a row last written by
another node is `update_origin_differs`. Spock treats that as normal
replication flow, so the type alone does not prove a concurrent update.
Spock settles it by last-update-wins and never writes it to
`spock.resolutions`. When the remote row wins, the clash reaches
the server log only if `spock.log_origin_change` is not `none`. On
Postgres 18 and later, `spock.get_subscription_stats(subid)` counts every
conflict type for a subscription.

A table that shows up often in `spock.resolutions` is a write hot spot.
An empty `spock.resolutions` does not prove that no updates clashed. Fix
a hot spot with `conflict-write-locality.md`, or for a counter with
`conflict-delta-apply-counters.md`.

`spock.sub_show_status()` shows each subscription and its state. A
subscription that is not `replicating` needs attention.

Lag grows with large transactions and with a slow receiving node. Break
large batch jobs into smaller transactions.

**On a multi-master cluster:** read lag, slot retention and conflict
records together on every node. Turn on `spock.save_resolutions` when you
need a record of `insert_exists`, `delete_missing` and `delete_exists`
resolutions. It never records update conflicts.

Reference: [Spock lag tracking](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/monitoring/lag_tracking.md)
