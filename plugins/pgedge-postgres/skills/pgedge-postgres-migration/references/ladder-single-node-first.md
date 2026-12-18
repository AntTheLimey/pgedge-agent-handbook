---
title: Land on One Node, Then Add Nodes
consequence: hygiene
topology: distributed-caution
---

## Land on One Node, Then Add Nodes

A move and a change to multi-master are two changes; making both
together hides whether a failure comes from the load or from
replication. Restore into a single pgEdge Enterprise Postgres node
first, with a schema that is ready for multi-master. Then add nodes to
the same database, without re-platforming.

**Avoid:** restoring several application databases into one instance

```sql
SELECT datname
FROM pg_database
WHERE NOT datistemplate
  AND datname <> 'postgres';
-- shop
-- billing
```

**Use:** one application database per instance, checked for readiness before the second node

```sql
SELECT datname
FROM pg_database
WHERE NOT datistemplate
  AND datname <> 'postgres';
-- shop

-- Tables with no primary key. See ready-primary-keys for the full check.
SELECT s.relid::regclass AS table_name
FROM pg_stat_user_tables s
WHERE NOT EXISTS (SELECT 1 FROM pg_constraint con
                  WHERE con.conrelid = s.relid
                    AND con.contype = 'p');
```

Spock replicates one database at a time. Each database in an instance
needs its own Spock nodes and subscriptions, and all of them share the
instance's worker and slot limits. Decide which databases will be
distributed before you restore several into one instance.

Follow this order:

1. Create a single-node database with the same database name and the
   source's roles.
2. Restore and verify it. See the `move-` and `verify-` rules.
3. Run every `ready-` check, and fix each finding on the single node.
4. Add nodes.

On pgEdge Enterprise Postgres managed by the Control Plane, the
migration guide follows the same order: it creates a single-instance
database, restores into it with `pg_dump` and `pg_restore`, then updates
the database spec with more nodes. Adding a distributed node through a
spec update is a zero-downtime add node operation. The new node loads
its data and structure from the first node, or from the node its
`source_node` property names.

Without the Control Plane, Spock's Z0DAN procedures add a node to a
running cluster with zero downtime. The entry point, `spock.add_node`,
runs on the new node and reaches the other nodes through the `dblink`
extension. The new database must hold no user tables. It must already
have a login role of the same name for each one on the source node,
except `postgres` and the RDS admin roles. Spock then copies the schema
and the data from the source node.

**On a multi-master cluster:** Add the second node only after every
`ready-` finding is fixed or accepted. A second node that takes writes
exposes every open finding: tables without a primary key or a replica
identity index lose updates, and ordinary key sequences hand out
colliding values.

Reference: [pgEdge Control Plane: Migrating a Database](https://github.com/pgEdge/control-plane/blob/main/docs/using/migrate-db.md)
