---
title: Check Five Schema Choices Before a Table Runs on a Spock Cluster
consequence: breaks
topology: distributed-caution
---

## Check Five Schema Choices Before a Table Runs on a Spock Cluster

Spock replicates row changes through logical decoding. Five schema choices
that are valid on one node break on a multi-master cluster, mostly with no
error on the node that wrote the data.

**Avoid:** a table that a cluster cannot replicate correctly

```sql
CREATE UNLOGGED TABLE accounts (
    account_id bigint PRIMARY KEY DEFERRABLE INITIALLY DEFERRED,
    email      text NOT NULL UNIQUE,
    avatar     oid
);
```

**Use:** a logged table, one immediate key, and bytea

```sql
CREATE TABLE accounts (
    account_id bigint PRIMARY KEY,
    email      text NOT NULL,
    avatar     bytea
);

-- A plain index keeps email lookups fast without a second unique rule.
CREATE INDEX accounts_email_idx ON accounts (email);
```

The five choices:

- **Primary key.** Give every table that takes `UPDATE` or `DELETE` a
  primary key, or a replica identity index: unique, not partial, not
  deferrable, on `NOT NULL` columns. Without one, updates and deletes stay
  on the node that ran them. `REPLICA IDENTITY FULL` does not count.
- **Immediate keys.** Spock cannot use a deferrable index as the replica
  identity or to resolve an insert conflict, and a replicated duplicate on
  one is written with no error. A table whose only key is a deferrable
  primary key replicates no rows at all. Drop a deferrable key and add it
  again without `DEFERRABLE`.
- **One unique constraint.** By default, Spock resolves an insert
  conflict through the replica identity index only. A collision on a second unique index fails
  the apply, and with the default `spock.exception_behaviour`,
  `transdiscard`, the receiving node discards the whole transaction. Keep
  a second constraint only when writes that can collide on it go to one
  node.
- **Logged tables.** Spock does not replicate `UNLOGGED` or `TEMPORARY`
  tables and refuses to add them to a replication set. Keep them for
  node-local scratch data.
- **No native large objects.** Logical decoding skips `pg_largeobject`, so
  the `oid` replicates but points at nothing, or at another object, on
  other nodes. Use `bytea`,
  or the LOLOR extension when the code needs the `lo_*` functions.

Spock does not replicate `CREATE INDEX CONCURRENTLY`. When a fix needs a
new index on a replicating table, build it on every node with the same
name before the replicated `ALTER TABLE` runs.

**On a multi-master cluster:** apply all five to every replicated table.
The pgedge-multi-master skill has the full rule for each, with queries that
find existing cases: `schema-primary-key-or-replica-identity`,
`schema-non-deferrable-unique`, `schema-one-unique-constraint`,
`data-unlogged-temp-tables` and `data-large-objects-lolor`. On one node,
each of the five Avoid choices is valid.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
