---
title: Send Schema Changes Through Spock DDL Replication
consequence: breaks
topology: distributed-caution
---

## Send Schema Changes Through Spock DDL Replication

Spock replicates row changes. A schema change that reaches only one node
leaves the nodes with different tables. When a replicated change no longer
fits the receiving table, the apply fails. With the default
`spock.exception_behaviour` of `transdiscard`, the receiving node discards
that whole transaction and records it in `spock.exception_log`.

**Avoid:** DDL on one node, with automatic DDL replication off

```sql
SHOW spock.enable_ddl_replication;
-- off

ALTER TABLE orders ADD COLUMN notes text;
-- Only this node has the column.
```

**Use:** automatic DDL replication is on, run the DDL once

```sql
SHOW spock.enable_ddl_replication;
-- on

ALTER TABLE orders ADD COLUMN notes text;
```

**Use:** automatic DDL replication is off, queue the DDL

```sql
SELECT spock.replicate_ddl('ALTER TABLE public.orders ADD COLUMN notes text');
```

`spock.replicate_ddl()` runs the statement on the local node and queues it
for the nodes that subscribe to the `ddl_sql` replication set.

Conditions:

- `spock.enable_ddl_replication` is off by default.
- Spock does not replicate `CREATE DATABASE`.
- Spock does not replicate `CREATE INDEX CONCURRENTLY`,
  `REINDEX ... CONCURRENTLY`, `DROP INDEX CONCURRENTLY` or
  `DETACH PARTITION ... CONCURRENTLY`. Run them on every node, as the rule
  `ddl-create-index-concurrently` describes.
- Spock replicates `CREATE TABLE ... AS`, but warns that it could be
  unsafe, because each node runs the defining query again against its own
  data. Create the table, then fill it with `INSERT ... SELECT`.
- With `spock.include_ddl_repset` on, a new table with a primary key or
  replica identity index joins the `default` replication set. A new table
  without one joins `default_insert_only`.
- When `spock.allow_ddl_from_functions` is on, DDL inside a function is
  replicated too. DDL that runs inside `CREATE EXTENSION`,
  `DROP EXTENSION` or `CREATE SCHEMA` is not.

Some changes make queued rows unfit for the new table, such as dropping or
retyping a column that other nodes still write. For such a change, DDL
replication is not enough. Stop writes on every node, and wait for every node
to catch up before you run it.

**On a multi-master cluster:**

This rule applies only to a cluster. On a single node, run DDL as usual. Check
`spock.enable_ddl_replication` before every migration. When it is on, run each
DDL statement on one node only, because Spock sends it to the other nodes. For
the full treatment, use the pgedge-multi-master skill.

Reference: [Spock docs: Automatic DDL replication](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/spock_autoddl.md)
