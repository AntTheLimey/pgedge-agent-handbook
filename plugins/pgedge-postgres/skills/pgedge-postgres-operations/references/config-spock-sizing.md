---
title: Size Workers, Slots and WAL Senders From the Cluster Shape
consequence: breaks
topology: distributed-caution
---

## Size Workers, Slots and WAL Senders From the Cluster Shape

Spock draws on three separate pools: background workers, walsenders,
and replication slots with their origins. An undersized pool is a hard
failure: Spock errors when it cannot register a worker and retries in a
loop, so replication does not start. Every parameter below needs a
restart to change.

**Avoid:** default-sized pools on a five-node mesh that replicates two
databases

```ini
# postgresql.conf
max_worker_processes = 8
max_replication_slots = 10
max_wal_senders = 10
```

**Use:** sized from nodes, databases and standbys, Postgres 18

```ini
# postgresql.conf, 5 nodes, 2 replicated databases, 2 standbys per node
# workers: 1 supervisor + 4 managers + 8 apply + 8 sync
#          + 8 parallel + 3 spare
max_worker_processes = 32
# slots: 2 x 2 databases x 4 peers + 2 standbys + 2 spare
max_replication_slots = 20
max_wal_senders = 20
max_active_replication_origins = 20
```

Inputs, per node:

- `N` is the number of Spock nodes.
- `D` is the number of databases that allow connections, including
  `postgres` and `template1`. Spock starts a manager for each one.
- `R` is the number of replicated databases.
- `S` is the number of subscriptions, which is `R * (N - 1)` in a full
  mesh.

Pool sizes:

- `max_worker_processes` is at least `2 + D + 2 * S`, plus
  `max_parallel_workers`, plus workers from other extensions, plus
  headroom. Parallel query draws from the same pool, so a parallel-heavy
  workload can starve replication.
- `max_replication_slots` is `2 * R * (N - 1)`, plus one per physical
  standby, plus 2. Keep it at 10 or more.
- `max_wal_senders` equals `max_replication_slots`. Walsenders are not
  background workers, so raising `max_worker_processes` does not help
  with walsender exhaustion.
- On Postgres 18 and later, set `max_active_replication_origins` equal
  to `max_replication_slots`. Its default of 10 can be too low.

On Postgres 15 to 17, budget one worker for Spock's slot sync on every
node, primaries included. On Postgres 18 Spock does not start it; the
native slot sync process does not use a worker slot. Table sync also opens an ordinary `COPY` connection, counted
against `max_connections`.

List the Spock workers running on a node:

```sql
SELECT pid, backend_type, datname
FROM pg_stat_activity
WHERE backend_type LIKE 'spock%'
ORDER BY backend_type;
```

**On a multi-master cluster:** Size every node and every standby with
the same formulas. A standby needs a `max_wal_senders` at least as high
as its primary's. A subscription stuck in `initializing` usually means
the provider ran out of slots or walsenders; a table sync needs one of
each on top of the apply stream.

Reference: [Spock sizing](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/sizing.md)
