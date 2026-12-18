---
title: Upgrade a Spock Cluster One Node at a Time
consequence: breaks
topology: distributed-caution
---

## Upgrade a Spock Cluster One Node at a Time

Spock replicates between nodes on different Postgres major versions,
so a cluster can move to a new major version one node at a time.
Cross-version replication is for the length of the rollout, not a
lasting state. Older-to-newer is the safer direction; across versions, a
change valid on the provider is more likely to fail on the subscriber.

**Avoid:** DDL replication left on, and a slot WAL limit set without
regard to how long a node will be down

```ini
# postgresql.conf on every node
spock.enable_ddl_replication = on
max_slot_wal_keep_size = 2GB
```

**Use:** no DDL replication for the rollout, and WAL kept for the
whole window

```ini
# postgresql.conf on every node
spock.enable_ddl_replication = off
max_slot_wal_keep_size = -1
```

Run no DDL anywhere in the cluster until every node is upgraded. Then
turn `spock.enable_ddl_replication` back on. While a node is down, the
other nodes keep WAL for their subscriptions to it. If
`max_slot_wal_keep_size` is too small for the upgrade window, those
slots are invalidated and the node needs a full rebuild. `-1` removes
the limit, so watch disk space while it applies.

Spock documents two rolling paths:

- **Replace each node.** Build a node on the target version, add it
  with Zodan's `spock.add_node` procedure, confirm it is replicating,
  then remove the old node with `spock.remove_node`. The cluster never
  drops below its node count. Users on the source node must also exist
  on the new node, with the same permissions.
- **Upgrade each node in place with `pg_upgrade --link`.** This needs no
  second copy of the data, but the node is down for its upgrade. The
  cluster needs at least three nodes, and your router must stop sending
  traffic to the node first.

Zodan is not part of the extension. Its procedures come from the
`zodan.sql` and `zodremove.sql` scripts in the Spock distribution, and
they need the `dblink` extension. Run `remove_node` on the node being
removed; it refuses to run anywhere else. Run `add_node` on the new node,
as the Spock tutorial does. Zodan checks Spock versions
but not Postgres versions, so confirm that the new node runs the same
or a newer Postgres release than the node it replaces.

For the in-place path, drain traffic from the node, here `n1`. Then
confirm that every other node has applied all of its changes:

```sql
-- On n1: returns the LSN to wait for
SELECT spock.sync_event();

-- On every other node: result must be true
CALL spock.wait_for_sync_event(NULL, 'n1'::name, '0/3000158'::pg_lsn, 600);
```

Record where each of `n1`'s subscriptions has applied up to, because
`pg_upgrade` does not carry replication origins:

```sql
SELECT s.sub_name, s.sub_slot_name, o.remote_lsn
FROM spock.subscription AS s
LEFT JOIN pg_replication_origin_status AS o
       ON o.external_id = s.sub_slot_name;
```

Every row must show a `remote_lsn` before you continue. Also record each
other node's subscription to `n1`, from `spock.subscription` on that
node. While `n1` is still running, disable its own subscriptions and
drop the other nodes' subscriptions to it. A drop made while `n1` is
reachable also removes the slot on `n1`.

```sql
-- On n1, once per subscription
SELECT spock.sub_disable('sub_n2_n1');

-- On n2, and the matching subscription on every other node
SELECT spock.sub_drop('sub_n1_n2');
```

After the upgrade, restore each origin before the node's subscriptions
run again, then recreate the other nodes' subscriptions without copying
data, and re-enable the node's own subscriptions:

```sql
-- On n1, once per row recorded above
SELECT pg_replication_origin_create('spk_inventory_n2_sub_n2_n1')
WHERE NOT EXISTS (SELECT 1 FROM pg_replication_origin
                  WHERE roname = 'spk_inventory_n2_sub_n2_n1');
SELECT pg_replication_origin_advance('spk_inventory_n2_sub_n2_n1',
                                     '0/3000158'::pg_lsn);

-- On n2, from the recorded definition
SELECT spock.sub_create(
    subscription_name     := 'sub_n1_n2',
    provider_dsn          := 'host=n1.internal dbname=inventory user=pgedge',
    synchronize_structure := false,
    synchronize_data      := false
);

-- On n1, once per subscription
SELECT spock.sub_enable('sub_n2_n1', true);
```

A data sync would copy rows the node already holds, so it fails. Pass
the recorded replication sets, forward origins, apply delay and skipped
schemas to `sub_create` as well.

Set `wal_level`, `max_replication_slots` and, where the server has it,
`output_plugin_libraries` in the new data directory before you run
`pg_upgrade --check`. When the old cluster is Postgres 17 or later, the
check reads them. Install the same Spock version for the target Postgres
version. When only a newer Spock is packaged for the target, Spock's
manager worker updates the extension in each database when it starts.
Confirm `extversion` in `pg_extension` in every Spock database before
you restore the origins. Finish the rollout before you add any node.
`add_node` needs the new node's Spock major and minor version to be the
same as or newer than the version on every existing node.

Rebuild each node's physical standby from that node after its upgrade.
Keep each standby under its own node's Patroni scope.

**On a multi-master cluster:** This rule exists for multi-master
clusters. On a single node, use the `pg_upgrade` rule alone.

Reference: [Spock rolling pg_upgrade tutorial](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/modify/pg_upgrade_rolling_tutorial.md)
