---
title: Carry Large Objects Across Explicitly
consequence: breaks
topology: distributed-caution
---

## Carry Large Objects Across Explicitly

Large objects live in a system catalog; a table holds only each object's
`oid`. `pg_dump` includes large objects in a whole-database dump but
leaves them out when you filter with `--schema` or `--table`. Logical
replication never carries them. Either way, the rows arrive and the
objects they reference do not.

**Avoid:** moving the tables and assuming the objects came with them

```sql
-- On the target, after a pg_dump --schema=public restore
SELECT count(*) FROM pg_largeobject_metadata;   -- 0
SELECT count(*) FROM documents
WHERE content_oid IS NOT NULL;                  -- 12000
```

**Use:** finding large objects and oid columns on the source first

```sql
-- On the source
SELECT count(*) AS large_objects
FROM pg_largeobject_metadata;

SELECT c.oid::regclass AS table_name, a.attname AS column_name
FROM pg_attribute a
JOIN pg_class c ON c.oid = a.attrelid
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE c.relkind = 'r'
  AND a.attnum > 0
  AND NOT a.attisdropped
  AND a.atttypid = 'oid'::regtype
  AND n.nspname NOT IN ('pg_catalog', 'information_schema')
ORDER BY 1, 2;
```

When the source has large objects and you filter the dump by schema or
table, add `pg_dump --large-objects`. Before Postgres 16, the option is
`--blobs`. Large objects belong to a dump's `data` section.

When you move by logical replication, copy the large objects separately
at cutover, after writes stop. Storing the content in a `bytea` column
instead removes the problem for future moves.

Compare the large object count on both sides after the load.

**On a multi-master cluster:** Logical decoding does not support large
objects, so Spock cannot replicate them. Use the `lolor` extension,
which keeps large objects in ordinary tables that replicate. `lolor`
needs Postgres 16 or later, and each node needs its own `lolor.node`
value. Spock does not replicate `CREATE EXTENSION lolor`, so run it on
every node. Z0DAN refuses to add a node without `lolor` when the source
node replicates `lolor` tables. From LOLOR 2.0,
`lolor.migrate_from_native()` moves existing large objects into `lolor`
storage and keeps their original `oid` values; LOLOR 1.2 has no such
function. It needs superuser privileges, moves only the large objects on
the node where it runs, and refuses objects with security labels. Run it
on the single node before you add the second one, so no other node holds
the same native OIDs.

Reference: [Postgres: pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)
