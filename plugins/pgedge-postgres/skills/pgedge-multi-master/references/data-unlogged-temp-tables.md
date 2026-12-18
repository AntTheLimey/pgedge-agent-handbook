---
title: Keep Shared Data out of Unlogged and Temporary Tables
consequence: breaks
topology: distributed-caution
---

## Keep Shared Data out of Unlogged and Temporary Tables

Spock reads changes from the write-ahead log. Unlogged and temporary
tables do not write to it, so Spock cannot replicate them. Their rows
exist only on the node that wrote them.

**Avoid:** shared session state in an unlogged table

```sql
CREATE UNLOGGED TABLE user_sessions (
    session_id uuid PRIMARY KEY,
    user_id    bigint NOT NULL,
    expires_at timestamptz NOT NULL
);
-- A user whose next request reaches another node has no session.
```

**Use:** a logged table, which Spock can replicate

```sql
CREATE TABLE user_sessions (
    session_id uuid PRIMARY KEY,
    user_id    bigint NOT NULL,
    expires_at timestamptz NOT NULL
);
```

To make an existing unlogged table logged, change it in place (this
rewrites the table):

```sql
ALTER TABLE user_sessions SET LOGGED;
```

Then add it to a replication set with `spock.repset_add_table` on every
node. Automatic DDL replication does not add it back for you, even for a
table that was logged before.

`spock.repset_add_table` raises an error for an unlogged or temporary
table. With automatic DDL replication on, `ALTER TABLE ... SET UNLOGGED`
takes a table out of replication.

An unlogged or temporary table still suits data that belongs to one node,
such as a scratch table for a batch job on that node.

To find unlogged tables:

```sql
SELECT oid::regclass AS table_name
FROM pg_class
WHERE relkind IN ('r', 'p')
  AND relpersistence = 'u';
```

**On a multi-master cluster:** use a logged table for any data that more
than one node reads. Keep unlogged and temporary tables for data that one
node owns and no other node needs.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
