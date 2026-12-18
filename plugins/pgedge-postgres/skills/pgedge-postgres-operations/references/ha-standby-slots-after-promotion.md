---
title: Clear Orphaned synchronized_standby_slots After a Promotion
consequence: breaks
topology: distributed-caution
---

## Clear Orphaned synchronized_standby_slots After a Promotion

`synchronized_standby_slots`, added in Postgres 17, makes the primary's
logical walsenders wait until every physical slot in the list confirms
the WAL. A standby often carries the same value, because `pg_basebackup`
copies `postgresql.auto.conf` or one configuration is deployed to every
member. Once that standby is promoted, the list names slots nothing
consumes, its walsenders wait forever, and logical replication to every
subscriber freezes after a promotion that looked successful.

**Avoid:** the promoted node still waits for the slot that fed it as a
standby

```ini
# postgresql.conf on the newly promoted node
synchronized_standby_slots = 'n1_standby_slot'
```

**Use:** check the setting on the promoted node, then clear it or
point it at the new standby's slot

```sql
SHOW synchronized_standby_slots;

ALTER SYSTEM SET synchronized_standby_slots = '';
SELECT pg_reload_conf();
```

When the new topology has its own physical standby, set the value to
that standby's slot instead of an empty string. Apply this only on the
node you were asked to repair.

`spock.pg_standby_slot_names` has the same edge on every Postgres
version. When a promoted node names a slot it does not have, logical
walsenders wait until `wal_sender_timeout`, or indefinitely when that is
0, and then start over. Create the slot on the promoted node or clear
the setting, as above.

The physical slot itself stays on the server that created it. Drop it
there after that server is rebuilt or retired, unless Patroni manages it.

**On a multi-master cluster:** The setting is per Spock node. Under
Patroni the value is role-specific, but Patroni's dynamic configuration
is cluster-wide, so a fixed value breaks on every switchover. Handle it
with an `on_role_change` callback that sets the value on the new leader
and clears it on a replica. The callback does not run when a standby
leaves or rejoins, so also run a periodic reconcile on every member.
Leaving the setting unset avoids the freeze, but a subscriber can then
hold changes the standby lacks at promotion. Do not drop
Patroni member slots by hand. Patroni removes a departed member's slot
after `member_slots_ttl`.

Reference: [Postgres 17 replication settings](https://www.postgresql.org/docs/17/runtime-config-replication.html)
