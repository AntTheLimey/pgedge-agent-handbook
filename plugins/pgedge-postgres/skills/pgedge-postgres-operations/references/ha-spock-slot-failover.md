---
title: Synchronize Spock Slots to Each Node's Standby
consequence: breaks
topology: distributed-caution
---

## Synchronize Spock Slots to Each Node's Standby

Spock creates a logical replication slot on the provider for each
subscriber. A physical standby holds copies only when slot
synchronization is configured. A standby promoted without them forces
every subscriber to recreate its slot and resynchronize its tables.

**Avoid:** the standby streams WAL but holds no synchronized logical
slots

```ini
# standby postgresql.conf, PostgreSQL 18
primary_conninfo = 'host=n1.internal user=replicator'
```

**Use:** Postgres 17 and later, native slot synchronization

```ini
# primary postgresql.conf
synchronized_standby_slots = 'n1_standby_slot'

# standby postgresql.conf
sync_replication_slots = on
hot_standby_feedback = on
primary_slot_name = 'n1_standby_slot'
primary_conninfo = 'host=n1.internal user=replicator dbname=inventory'
```

The standby streams through the physical slot named in
`primary_slot_name`, which must exist on the primary. Through
`hot_standby_feedback`, that slot stops vacuum on the primary from
removing catalog rows the synchronized slots still need.
`primary_conninfo` must include `dbname`. `synchronized_standby_slots`
holds logical walsenders on the primary until the standby confirms the
WAL, so no subscriber receives a change before the standby has it.

Mechanism by Postgres version:

| Postgres | Slot synchronization |
| --- | --- |
| 15, 16 | Spock's `spock_failover_slots` worker. |
| 17 | Spock's worker, or the native worker when `sync_replication_slots = on`. |
| 18 and later | The native worker only. Spock's worker is not registered. |

On Postgres 15 and 16, `synchronized_standby_slots` does not exist.
Spock's `spock.pg_standby_slot_names` gives the same hold-back on every
version, and `spock.standby_slots_min_confirmed` sets how many of its
slots must confirm. Use one of the two mechanisms, not both. With Spock's
worker on Postgres 16 or 17, also set `spock.failover_slots_database`.
Without it, transactions can be lost after a promotion.

On Postgres 17, a standby that Spock's worker has been syncing does not
switch to the native worker when you only set
`sync_replication_slots = on`. Drop the copies the Spock worker made,
which show `synced = false`, as the Spock failover guide describes.

The native worker synchronizes only logical slots created with
`failover = true`.
Spock 6.0.0 sets that flag on new slots when the provider runs
Postgres 17 or later. The extension update from Spock 5 sets it on
existing slots but skips a slot that is in use. Pause the subscribers
that hold a skipped slot, then run this on the primary:

```sql
SELECT spock.slot_enable_failover();
```

Check each standby after setup and after every switchover:

```sql
SELECT slot_name, synced, failover, invalidation_reason
FROM pg_replication_slots
WHERE plugin = 'spock_output' AND NOT temporary;
```

`synced` and `failover` must both be true, and `invalidation_reason`
must be null.

After a failover, point each subscriber's connection string at the
promoted node; replication resumes from the last synchronized position.

**On a multi-master cluster:** Configure this on every Spock node that
has a physical standby. Under Patroni, use Postgres 17 or later with
Patroni 4.1.4 or later, and use the native mechanism. Spock's own worker
is unreliable under Patroni, because Patroni drops and recreates the
physical slot that protects the copied slots. Put
`sync_replication_slots`, `hot_standby_feedback` and `wal_level` in
Patroni's dynamic configuration, so every member agrees. Where the
server has `output_plugin_libraries`, put it there too, with
`spock_output` listed, because a promoted member without it cannot
serve its synchronized slots. Never list the
Spock slots as Patroni permanent logical slots. On an older Patroni
release, add an `ignore_slots` entry for `plugin: spock_output` with
`type: logical`, so Patroni neither drops nor copies them.

Reference: [Spock logical slot failover](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/logical_slot_failover.md)
