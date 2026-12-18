---
title: Turn On Automatic DDL Replication Only on Matching Schemas
consequence: breaks
topology: distributed-caution
---

## Turn On Automatic DDL Replication Only on Matching Schemas

Postgres logical replication does not copy schema changes; Spock's
automatic DDL replication does. It works only when every node starts with
the same schema. If the schemas already differ, a
replicated statement can fail on another node and stop replication.

**Avoid:** DDL run on one node with automatic DDL replication off

```sql
SHOW spock.enable_ddl_replication;
-- off

ALTER TABLE orders ADD COLUMN gift_note text;
-- Only this node has the column. Changes that use it fail elsewhere.
```

**Use:** automatic DDL replication on, with all three settings

```ini
spock.enable_ddl_replication = on
spock.include_ddl_repset = on
spock.allow_ddl_from_functions = on
```

The three settings do different jobs:

| Setting | What it does when `on` |
| --- | --- |
| `spock.enable_ddl_replication` | Sends DDL statements to other nodes through the `default_insert_only` replication set |
| `spock.include_ddl_repset` | Adds each new table to a replication set: `default` with a key, `default_insert_only` without one |
| `spock.allow_ddl_from_functions` | Also sends DDL that runs inside a function |

With `spock.include_ddl_repset` on, adding or dropping a primary key
moves the table to the matching set. Setting a table to `UNLOGGED` takes
it out of replication, and setting it back to `LOGGED` does not return
it. Detaching a partition does not take a table out. A table whose only
key is deferrable joins no set at all.

When a function is meant to run on every node by itself, set
`spock.allow_ddl_from_functions` to `off`.

Some statements need care:

- `CREATE DATABASE` is never sent.
- `CREATE INDEX CONCURRENTLY`, `REINDEX ... CONCURRENTLY`,
  `DROP INDEX CONCURRENTLY` and `DETACH PARTITION ... CONCURRENTLY` are
  never sent. Run them on each node.
- `CREATE TABLE ... AS` is sent, but Spock marks it unsafe. The table is
  created before it joins a replication set, so its rows can differ
  between nodes.
- `DROP TABLE` can cause trouble on a cluster of three or more nodes.

Spock logs a message for each statement: replicated, replicated but
possibly unsafe, or not replicated. Watch for the last two.

To block all DDL on a node, for example during a repair, set
`spock.deny_all_ddl = on`.

**On a multi-master cluster:** turn on automatic DDL replication only when
the schemas match on every node. They match when every node is empty, or
when every node has the same objects with every table in a replication
set. After that, run schema changes on one node and let Spock copy them.

Reference: [Spock automatic DDL replication](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/spock_autoddl.md)
