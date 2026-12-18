---
title: Inventory Extensions Against the Target
consequence: breaks
topology: distributed-caution
---

## Inventory Extensions Against the Target

A schema that uses an extension type, such as `vector`, cannot load on a
target that lacks the extension. A list of installed extensions misleads
both ways: it does not show whether the target offers each one, and it
flags extensions no object uses.

**Avoid:** listing installed extensions only

```sql
SELECT extname, extversion
FROM pg_extension
ORDER BY extname;
```

**Use:** finding which extensions the tables depend on, then checking the target

```sql
-- On the source: tables whose columns use a type that an extension owns.
SELECT e.extname,
       e.extversion,
       count(DISTINCT a.attrelid) AS tables_using_extension_types
FROM pg_extension e
JOIN pg_depend d
  ON d.refclassid = 'pg_extension'::regclass
 AND d.refobjid = e.oid
 AND d.classid = 'pg_type'::regclass
 AND d.deptype = 'e'
JOIN pg_attribute a
  ON a.atttypid = d.objid
 AND a.attnum > 0
 AND NOT a.attisdropped
JOIN pg_class c
  ON c.oid = a.attrelid
 AND c.relkind IN ('r', 'p')
GROUP BY e.extname, e.extversion
ORDER BY e.extname;

-- On the target: which of those extensions it offers, and at what version.
SELECT name, default_version, installed_version
FROM pg_available_extensions
WHERE name IN ('vector', 'pg_trgm', 'postgis')
ORDER BY name;
```

The first query covers column types only. An index operator class,
column default or function body can also need an extension. Check those
for any extension the application calls that the first query does not
list.

An installed extension that no object depends on is not a blocker.
Record it, and decide whether to install it on the target at all.

When the target does not offer an extension the schema depends on,
change the schema before the move.

Record each extension's schema. A dump names extension types
schema-qualified, such as `public.vector`, so the target needs the
extension in the same schema. See `move-restore-in-passes`.

On pgEdge Enterprise Postgres managed by the Control Plane, the database
supports only the extensions bundled in the standard pgEdge images.
Compare the inventory with that list before you create the database.

On pgEdge Starfleet Managed, only the extensions its extensions
documentation lists are supported. Some, such as `vector`, install as
`admin` only; the rest install as `app`.

**On a multi-master cluster:** Before you add a node, install the
package for every extension the schema uses on every node's server. A
node lacking a column type or function a table uses cannot apply its
changes. When Z0DAN's `spock.add_node` adds a node, Spock copies the
schema from the source node with `pg_dump`; the copy runs `CREATE
EXTENSION` for its extensions and keeps object owners and grants. Create
every role on the new node first. Spock leaves the `snowflake` and
`lolor` schemas out of the copy, so create those two extensions on the
new node yourself.

Reference: [pgEdge Control Plane: Migrating a Database](https://github.com/pgEdge/control-plane/blob/main/docs/using/migrate-db.md)
