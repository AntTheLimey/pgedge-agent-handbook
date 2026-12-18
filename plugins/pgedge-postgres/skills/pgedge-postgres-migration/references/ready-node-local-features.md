---
title: Find Node-Local Tables, Notifications and Locks
consequence: breaks
topology: distributed-caution
---

## Find Node-Local Tables, Notifications and Locks

Some Postgres features never leave their node. Unlogged and temporary
tables write no WAL, so replication cannot carry them. `NOTIFY` reaches
only listeners on the same node. An advisory lock holds only on the node
that granted it. An application that relies on any of these behaves
differently when it writes to more than one node.

**Avoid:** an unlogged table that other nodes are expected to read

```sql
CREATE UNLOGGED TABLE shopping_carts (
    cart_id    bigint PRIMARY KEY,
    session_id text NOT NULL,
    updated_at timestamptz NOT NULL
);
```

**Use:** finding each pattern, then making the table logged

```sql
-- Unlogged tables
SELECT c.oid::regclass AS table_name
FROM pg_class c
WHERE c.relkind IN ('r', 'p')
  AND c.relpersistence = 'u';

-- Functions that send notifications or take advisory locks
SELECT p.oid::regprocedure AS function_name
FROM pg_proc p
WHERE p.pronamespace NOT IN ('pg_catalog'::regnamespace,
                             'information_schema'::regnamespace)
  AND (p.prosrc ~* '\mnotify\M|pg_notify'
       OR p.prosrc ~* 'pg_(try_)?advisory');

-- Statements the application runs. Needs the pg_stat_statements extension.
SELECT query, calls
FROM pg_stat_statements
WHERE query ~* '\mnotify\M|pg_notify|pg_(try_)?advisory'
ORDER BY calls DESC;

ALTER TABLE shopping_carts SET LOGGED;
```

`ALTER TABLE ... SET LOGGED` rewrites the table and writes it to WAL.

The function search matches text, so it also finds comments and string
literals. Read each match before you change it.

`pg_stat_statements` shows only statements run since its statistics were
last reset, so a rarely sent notification or lock can be missing from
it.

**On a multi-master cluster:** Make every table that other nodes need
a logged table. Keep temporary tables for data that belongs to one
session. Connect each listener to every node that can raise the
notification, or move notifications into the application. Replace an
advisory lock that coordinates work across the application with a
coordination method that spans nodes.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
