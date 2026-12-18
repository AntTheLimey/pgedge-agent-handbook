---
title: Give Every Replicated Table a Primary Key
consequence: breaks
topology: distributed-caution
---

## Give Every Replicated Table a Primary Key

Spock finds a row on another node by its primary key or its replica
identity index. Without one, Spock cannot send an `UPDATE` or a `DELETE`.
Spock refuses to add such a table to a set that sends them, but AutoDDL
puts it in `default_insert_only` with no error. Its updates and deletes
stay on one node, and the nodes drift apart.

**Avoid:** no key, so updates and deletes stay on one node

```sql
CREATE TABLE customer_notes (
    customer_id bigint NOT NULL,
    note_text   text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);

-- REPLICA IDENTITY FULL does not replace a key for Spock.
ALTER TABLE customer_notes REPLICA IDENTITY FULL;
```

**Use:** a primary key, or a unique index as the replica identity

```sql
CREATE TABLE customer_notes (
    note_id     bigint NOT NULL,
    customer_id bigint NOT NULL,
    note_text   text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (note_id)
);

-- When a primary key is not possible, name a unique index as the
-- replica identity.
CREATE TABLE audit_events (
    event_uuid uuid NOT NULL,
    payload    jsonb NOT NULL
);
CREATE UNIQUE INDEX audit_events_event_uuid_key
    ON audit_events (event_uuid);
ALTER TABLE audit_events
    REPLICA IDENTITY USING INDEX audit_events_event_uuid_key;
```

A replica identity index must meet four conditions: unique, not partial,
not deferrable, and covering only `NOT NULL` columns.

Spock does not accept `REPLICA IDENTITY FULL`, even on a table with a
primary key. `FULL` gives the table no replica identity index, so
`spock.repset_add_table` rejects it for a set that sends updates or
deletes. With `spock.include_ddl_repset` on, `ALTER TABLE ... REPLICA
IDENTITY FULL` takes the table out of the `default` set. Keep the default
replica identity, which uses the primary key.

Automatic DDL replication sorts new tables into replication sets: a table
with a key into `default`, which sends every operation, and a table
without a key into `default_insert_only`, which sends only `INSERT` and
`TRUNCATE`. If you add a table without a key to a set that
sends updates or deletes, `spock.repset_add_table` raises an error.

An append-only table, such as an event log, can stay in
`default_insert_only` without a key. A table that gets updates or deletes
needs a key.

To add a key to a table that is already replicating, build the unique
index first, then attach it. Spock does not replicate `CREATE INDEX
CONCURRENTLY`, so run it on every node with the same index name. Then run
the `ALTER TABLE` once, through DDL replication:

```sql
-- On every node. Assumes a NOT NULL note_id column with unique values.
CREATE UNIQUE INDEX CONCURRENTLY customer_notes_pkey_idx
    ON customer_notes (note_id);

-- Once, after the index exists on every node.
ALTER TABLE customer_notes
    ADD CONSTRAINT customer_notes_pkey
    PRIMARY KEY USING INDEX customer_notes_pkey_idx;
```

With `spock.include_ddl_repset` on, that `ALTER TABLE` moves the table
from `default_insert_only` to `default` on each node. A table in a
replication set you created stays where it is.

**On a multi-master cluster:** a key is required, not only advised. A table
without one loses its updates and deletes on every other node. Nothing
reports the loss when it happens. Add a primary key before you add the
table to replication. If you cannot, set a replica identity index that
meets the four conditions.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
