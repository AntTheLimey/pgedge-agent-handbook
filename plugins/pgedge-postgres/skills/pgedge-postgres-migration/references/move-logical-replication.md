---
title: Check Replica Identity Before a Logical Replication Move
consequence: breaks
topology: distributed-caution
---

## Check Replica Identity Before a Logical Replication Move

Native logical replication copies a table then streams its changes, so
the source keeps taking writes during the move. A published table needs
a replica identity, normally its primary key, to replicate updates and
deletes. If you publish a table without one, every `UPDATE` and `DELETE`
on it fails on the source.

**Avoid:** publishing every table without checking replica identity

```sql
CREATE TABLE audit_events (
    recorded_at timestamptz NOT NULL,
    detail      text
);

CREATE PUBLICATION migration_pub FOR ALL TABLES;

UPDATE audit_events SET detail = 'reviewed' WHERE recorded_at < now();
-- ERROR:  cannot update table "audit_events" because it does not have
-- a replica identity and publishes updates
```

**Use:** finding tables without a usable replica identity before publishing

```sql
-- On the source
SELECT c.oid::regclass AS table_name, c.relreplident
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE c.relkind = 'r'
  AND n.nspname NOT IN ('pg_catalog', 'information_schema')
  AND n.nspname NOT LIKE 'pg_toast%'
  AND (c.relreplident = 'n'
       OR (c.relreplident = 'd'
           AND NOT EXISTS (SELECT 1 FROM pg_constraint con
                           WHERE con.conrelid = c.oid
                             AND con.contype = 'p')));

-- Fix each one, preferably with a primary key
ALTER TABLE audit_events
    ADD COLUMN audit_event_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY;

CREATE PUBLICATION migration_pub FOR ALL TABLES;

-- On the target, after the schema is loaded
CREATE SUBSCRIPTION migration_sub
    CONNECTION 'host=source.example.com dbname=shop user=replicator'
    PUBLICATION migration_pub
    WITH (copy_data = true);
```

`REPLICA IDENTITY FULL` is a fallback for a table that cannot take a
key. It uses the whole row as the key, and the subscriber can be slow to
find rows without a suitable index.

Logical replication does not carry the schema. Load the schema on the
target first, for example from `pg_dump --schema-only`. Apply any later
schema change to both sides by hand until cutover.

Through Postgres 18, the source needs `wal_level = logical`. It also
needs enough `max_replication_slots` and `max_wal_senders` for the
subscription and its table synchronization workers.

On Postgres 16 and later, the role that creates the subscription needs
membership in `pg_create_subscription` and `CREATE` on the target
database.

Logical replication does not carry large objects, and it does not keep
sequences current. See `move-large-objects` and
`cutover-sync-sequences`.

On pgEdge Starfleet Managed, the `admin` role can create logical
replication subscriptions.

**On a multi-master cluster:** Spock and native logical replication can
collide on origin identifiers. Do not run both on one database. Finish
the native move into one node, drop the subscription at cutover, and
only then add nodes. `REPLICA IDENTITY FULL` on its own does not let
Spock replicate updates and deletes. Give every table a primary key or
a replica identity index. See `ready-primary-keys`.

Reference: [Postgres: Publication](https://www.postgresql.org/docs/current/logical-replication-publication.html)
