---
title: Rebuild a Lost Spock Node Instead of Starting a Restored Copy
consequence: breaks
topology: distributed-caution
---

## Rebuild a Lost Spock Node Instead of Starting a Restored Copy

A physical backup of a Spock node carries its Spock catalog: node
entry, replication sets and subscriptions. A restored copy that starts
with Spock loaded acts on configuration no longer valid for it. The
Spock documentation recovers a lost node by removing it from the cluster
and adding a fresh replacement.

**Avoid:** a restored copy of `n1` starts with Spock loaded and with
`n1`'s subscriptions

```ini
# postgresql.conf on the restored host
shared_preload_libraries = 'spock'
```

**Use:** remove the lost node on every surviving node, then add a
replacement

```sql
-- On n2: drop each subscription whose provider is n1
SELECT spock.sub_drop('sub_n1_n2');

-- On n2: then drop n2's record of n1
SELECT spock.node_drop('n1', true);

-- Repeat both steps on n3 and every other surviving node
```

Each node keeps its own record of every peer, so run the cleanup on
every survivor. `spock.node_drop` fails while that node still has a
subscription to or from the lost node, so drop the subscriptions first.
Dropping the last subscription can already remove the record, so pass
`true` to make `node_drop` succeed when the record is gone.
Dropping a node and its subscriptions cannot be undone. Before you drop
it, confirm the node is lost and will not return. Then add the
replacement with Zodan's `spock.add_node` procedure, which creates the
slots, runs the initial sync and wires the subscriptions.

After recovery, check every node for slots the lost node left behind,
such as each survivor's slot for the lost node's subscription to it. An
inactive slot keeps WAL and can fill the disk. Drop it with
`pg_drop_replication_slot` on the node that owns it.

```sql
SELECT slot_name, active, restart_lsn,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn))
           AS retained_wal
FROM pg_replication_slots
WHERE NOT active;
```

**On a multi-master cluster:** This rule exists for multi-master
clusters. When a lost node had not sent all its changes to every survivor, the
survivors can also differ from each other. Repair them with the Active
Consistency Engine (ACE), using the most complete survivor as the source
of truth, per the Spock recovery procedure. On a
single node, a restore from backup is the whole recovery.

Reference: [Spock: recovering from catastrophic node failure](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/recovery/catastrophic_node_failure.md)
