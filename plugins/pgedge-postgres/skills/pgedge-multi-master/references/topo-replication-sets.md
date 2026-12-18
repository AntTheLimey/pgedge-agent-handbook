---
title: Put Every Shared Table in the Right Replication Set
consequence: breaks
topology: distributed-caution
---

## Put Every Shared Table in the Right Replication Set

Spock replicates a table only when it is in a replication set that a
subscription receives; a table outside every set stays on its node. A
set also decides which operations go out. Each node starts with three
sets:

| Set | Sends |
| --- | --- |
| `default` | `INSERT`, `UPDATE`, `DELETE` and `TRUNCATE` |
| `default_insert_only` | `INSERT` and `TRUNCATE` |
| `ddl_sql` | Statements queued by `spock.replicate_ddl` |

Automatic DDL replication queues its statements in `default_insert_only`.
A subscription receives all three sets by default.

**Avoid:** a new table that no set holds

```sql
SHOW spock.include_ddl_repset;
-- off

CREATE TABLE shipping_rates (
    rate_id   bigint PRIMARY KEY,
    region    text NOT NULL,
    rate      numeric(10, 2) NOT NULL
);
-- The table exists only on this node, and its rows never leave it.
```

**Use:** the table is added to the default set

```sql
SELECT spock.repset_add_table('default', 'public.shipping_rates');
```

To copy the table's current rows to the other nodes when you add it, pass
`synchronize_data`:

```sql
SELECT spock.repset_add_table(
    set_name         := 'default',
    relation         := 'public.shipping_rates',
    synchronize_data := true);
```

To find tables that no set holds, compare the catalog with
`spock.replication_set_table`:

```sql
SELECT c.oid::regclass AS table_name
FROM pg_class AS c
JOIN pg_namespace AS n ON n.oid = c.relnamespace
WHERE c.relkind IN ('r', 'p')
  AND c.relpersistence = 'p'
  AND n.nspname NOT IN ('pg_catalog', 'information_schema', 'spock')
  AND NOT EXISTS (
      SELECT 1 FROM spock.replication_set_table AS rst
      WHERE rst.set_reloid = c.oid);
```

Create your own set with `spock.repset_create` when a group of tables
needs different operations, or when only some nodes should receive it.

With `spock.include_ddl_repset` off, a partition created after the parent
was added does not join the set by itself. Add it with
`spock.repset_add_partition`. With it on, automatic DDL replication adds
a partition made with `CREATE TABLE ... PARTITION OF`. A detached
partition stays in the set until you call `spock.repset_remove_partition`.

**On a multi-master cluster:** check that every shared table is in a set.
Put tables with a key in `default`. Put append-only tables without a key
in `default_insert_only`.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
