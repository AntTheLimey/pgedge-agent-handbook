---
title: Store Binary Data in bytea, or Use LOLOR for Large Objects
consequence: breaks
topology: distributed-caution
---

## Store Binary Data in bytea, or Use LOLOR for Large Objects

Postgres logical decoding does not decode changes to large objects. A
file stored with `lo_import` or `lo_create` stays on the node that wrote
it. The `oid` in your table replicates, but on other nodes it points at
nothing, or at an unrelated large object with the same `oid`.

**Avoid:** native large objects on a cluster

```sql
CREATE TABLE documents (
    document_id bigint PRIMARY KEY,
    file_name   text NOT NULL,
    content_oid oid NOT NULL
);

INSERT INTO documents (document_id, file_name, content_oid)
VALUES (1, 'contract.pdf', lo_from_bytea(0, '\x255044462d'::bytea));
```

**Use:** bytea for new designs

```sql
CREATE TABLE documents (
    document_id bigint PRIMARY KEY,
    file_name   text NOT NULL,
    content     bytea NOT NULL
);
```

A `bytea` column replicates like any other column.

When the application must keep the large object API, use the LOLOR
extension, which stores large objects in ordinary tables that Spock can
replicate. It needs Postgres 16 or later. Each node needs its own
`lolor.node` value, which LOLOR uses to make new large object OIDs. Run
`CREATE EXTENSION lolor` on each node. Automatic DDL replication does not
send `CREATE`, `ALTER` or `DROP EXTENSION` for LOLOR. Add the LOLOR tables
to a replication set:

```sql
CREATE EXTENSION lolor;

SELECT spock.repset_add_table('default', 'lolor.pg_largeobject');
SELECT spock.repset_add_table('default', 'lolor.pg_largeobject_metadata');
-- LOLOR 2.0 only: comments carried over from native objects.
SELECT spock.repset_add_table('default', 'lolor.pg_largeobject_description');
```

LOLOR 1.2 accepts a `lolor.node` from 1 to 16; LOLOR 2.0 accepts 1 to 15.
LOLOR 1.2 cannot move native large objects already in `pg_largeobject`.
LOLOR 2.0 adds `lolor.migrate_from_native()`, which moves the objects on
the node where it runs. It refuses objects with security labels, and
native OIDs that another node also holds, so check that it succeeded on
each node. pgEdge Enterprise Postgres ships LOLOR.

While LOLOR is in use, you cannot use the native large object storage.
LOLOR does not support `ALTER LARGE OBJECT`, `GRANT ON LARGE OBJECT`,
`REVOKE ON LARGE OBJECT` or `COMMENT ON LARGE OBJECT`.

To find native large objects and `oid` columns that may point at them:

```sql
SELECT count(*) AS large_objects FROM pg_largeobject_metadata;

SELECT attrelid::regclass AS table_name, attname AS column_name
FROM pg_attribute
WHERE atttypid = 'oid'::regtype
  AND attnum > 0
  AND NOT attisdropped
  AND attrelid IN (
      SELECT oid FROM pg_class
      WHERE relkind = 'r'
        AND relnamespace NOT IN ('pg_catalog'::regnamespace,
                                 'information_schema'::regnamespace));
```

**On a multi-master cluster:** do not use native large objects. Use
`bytea` for new tables. Use LOLOR when the application needs the large
object API.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
