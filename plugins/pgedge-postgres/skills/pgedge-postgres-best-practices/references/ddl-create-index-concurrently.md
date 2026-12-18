---
title: Build Indexes on Live Tables with CREATE INDEX CONCURRENTLY
consequence: degrades
topology: distributed-caution
---

## Build Indexes on Live Tables with CREATE INDEX CONCURRENTLY

A plain `CREATE INDEX` blocks inserts, updates and deletes on the table until
the build finishes, which can take minutes on a large table. `CREATE INDEX
CONCURRENTLY` lets writes continue.

**Avoid:** a plain build on a table that takes writes

```sql
CREATE INDEX orders_created_at_idx ON orders (created_at);
```

**Use:** a concurrent build

```sql
CREATE INDEX CONCURRENTLY orders_created_at_idx ON orders (created_at);
```

Conditions:

- Run `CREATE INDEX CONCURRENTLY` outside a transaction block. Many
  migration tools wrap each migration in a transaction. Turn that off for
  this migration.
- A concurrent build that fails leaves an index marked `INVALID`. The
  planner ignores it, but writes still maintain it. Drop it and build it
  again, or rebuild it with `REINDEX INDEX CONCURRENTLY`.
- A concurrent build cannot run on a partitioned table. Build the index
  concurrently on each partition, then create the index on the parent
  table without `CONCURRENTLY`.

Find invalid indexes:

```sql
SELECT indexrelid::regclass AS index_name
FROM pg_index
WHERE NOT indisvalid;
```

**On a multi-master cluster:**

Spock automatic DDL replication does not replicate `CREATE INDEX CONCURRENTLY`,
`REINDEX ... CONCURRENTLY`, `DROP INDEX CONCURRENTLY` or
`ALTER TABLE ... DETACH PARTITION ... CONCURRENTLY`. It runs the statement on
the local node and raises the warning
`This DDL statement will not be replicated.` Run the same statement on every
node. Use the same index name on every node, so later DDL that names the index
works everywhere. For the full treatment, use the pgedge-multi-master skill.

Reference: [Postgres docs: CREATE INDEX, building indexes concurrently](https://www.postgresql.org/docs/current/sql-createindex.html#SQL-CREATEINDEX-CONCURRENTLY)
