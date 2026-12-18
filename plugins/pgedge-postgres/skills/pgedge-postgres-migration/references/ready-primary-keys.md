---
title: Give Every Replicated Table a Primary Key
consequence: breaks
topology: distributed-caution
---

## Give Every Replicated Table a Primary Key

Spock finds the row to update or delete on another node through the
table's replica identity index, normally its primary key. A table
without one cannot join a replication set that replicates updates and
deletes. With automatic DDL replication on, Spock puts such a table into
the `default_insert_only` set, from which only `INSERT` and `TRUNCATE`
replicate. Updates and deletes run on the receiving node and nowhere
else, with no error.

**Avoid:** a table that takes updates and has no primary key

```sql
CREATE TABLE inventory_levels (
    warehouse_code text    NOT NULL,
    sku            text    NOT NULL,
    quantity       integer NOT NULL
);
```

**Use:** finding such tables, then adding a primary key

```sql
-- Tables with no replica identity index, with their update and delete activity
SELECT s.relid::regclass AS table_name,
       c.relreplident,
       s.n_tup_upd,
       s.n_tup_del
FROM pg_stat_user_tables s
JOIN pg_class c ON c.oid = s.relid
WHERE NOT (c.relreplident = 'i'
           OR (c.relreplident = 'd'
               AND EXISTS (SELECT 1 FROM pg_constraint con
                           WHERE con.conrelid = s.relid
                             AND con.contype = 'p')))
ORDER BY s.n_tup_upd + s.n_tup_del DESC;

-- A natural key that is already unique and NOT NULL
ALTER TABLE inventory_levels
    ADD PRIMARY KEY (warehouse_code, sku);
```

A table at the top of that list, with nonzero update or delete counts,
is the most urgent. A table with zero counts may be insert-only by
design, such as an event log; it can stay without a key when nothing
ever updates or deletes its rows.

When no natural key exists, add a `bigint` identity column as the
primary key. On a cluster, its sequence then needs converting to
Snowflake. See `ready-sequences-to-snowflake`.

A unique index can serve instead of a primary key. Set it with `ALTER
TABLE ... REPLICA IDENTITY USING INDEX`. Postgres accepts only an index
that is unique, not partial and not deferrable, on `NOT NULL` columns.
A table whose `relreplident` is `f` or `n` has no replica identity
index, even with a primary key.

**On a multi-master cluster:** `REPLICA IDENTITY FULL` is not a
substitute. It gives Spock no index to find the row with, so Spock
refuses to add the table to a replication set that replicates updates
or deletes. Give each table that takes updates or deletes a primary key
or a replica identity index.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
