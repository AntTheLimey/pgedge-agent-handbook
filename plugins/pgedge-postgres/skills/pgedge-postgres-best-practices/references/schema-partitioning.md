---
title: Partition Very Large Tables by the Column Queries Filter On
consequence: degrades
topology: distributed-caution
---

## Partition Very Large Tables by the Column Queries Filter On

A very large table that queries filter by time, or by another key, can be
split into partitions. The planner skips partitions that the `WHERE`
clause rules out. Removing old data becomes a `DROP TABLE` or
`DETACH PARTITION` on one partition, not a large `DELETE` that leaves dead
rows for vacuum.

**Avoid:** one table holds every year, old rows are deleted

```sql
CREATE TABLE events (
    id bigint PRIMARY KEY,
    occurred_at timestamptz NOT NULL,
    payload jsonb NOT NULL
);

DELETE FROM events WHERE occurred_at < now() - interval '1 year';
```

**Use:** range partitions by month

```sql
CREATE TABLE events (
    id bigint NOT NULL,
    occurred_at timestamptz NOT NULL,
    payload jsonb NOT NULL,
    PRIMARY KEY (id, occurred_at)
) PARTITION BY RANGE (occurred_at);

CREATE TABLE events_2026_01 PARTITION OF events
    FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');
CREATE TABLE events_2026_02 PARTITION OF events
    FOR VALUES FROM ('2026-02-01') TO ('2026-03-01');

-- Removes a month of data without a large DELETE.
ALTER TABLE events DETACH PARTITION events_2026_01;
DROP TABLE events_2026_01;
```

A primary key or unique constraint on a partitioned table must include every
partition key column, hence the key `(id, occurred_at)` above. Create
partitions before data for their range arrives. An insert with no matching
partition fails unless a default partition exists.

Partition only when the table is large and queries or retention follow the
partition key. Small tables gain nothing, and each partition adds planning
work.

**On a multi-master cluster:**

With `spock.enable_ddl_replication` and `spock.include_ddl_repset` on, run
`CREATE TABLE ... PARTITION OF` on one node. Spock replicates it, and each
node adds the new partition to the `default` replication set, or to
`default_insert_only` when it has neither a primary key nor a replica
identity index. Without automatic DDL
replication, create the same partitions with the same bounds on every node.
Then run `spock.repset_add_partition()` on every node. With only the parent
named, it adds each partition that is not yet in the parent's replication
sets:

```sql
SELECT spock.repset_add_partition('public.events');
```

Detaching a partition does not remove it from a replication set. Spock does
not replicate `DETACH PARTITION ... CONCURRENTLY`, so run that form on every
node. To take a detached partition out of replication, name it:

```sql
SELECT spock.repset_remove_partition('public.events', 'public.events_2026_01');
```

For the full treatment, use the pgedge-multi-master skill.

Reference: [Postgres docs: Table Partitioning](https://www.postgresql.org/docs/current/ddl-partitioning.html)
