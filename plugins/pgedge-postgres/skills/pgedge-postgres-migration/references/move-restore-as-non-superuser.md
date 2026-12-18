---
title: Restore Without Superuser Privileges
consequence: breaks
topology: any
---

## Restore Without Superuser Privileges

A restore recipe written for a superuser fails quietly on a target where
you are not one. `pg_restore --disable-triggers` and `SET
session_replication_role = replica` both need a superuser, or on
Postgres 15 and later a `GRANT SET ON PARAMETER` for the second; without
either,
foreign keys stay enforced for the whole data load. `pg_restore` loads
tables in the archive's order, not yours, so a child table that loads
before its parent aborts its `COPY` on the foreign key. The run
continues, then exits with status 1, and that table stays empty.

**Avoid:** relying on disabled triggers as a role that is not a superuser

```sql
-- What pg_restore --disable-triggers issues for each table
ALTER TABLE public.order_lines DISABLE TRIGGER ALL;
-- Fails for a role that is not a superuser, so the foreign key from
-- order_lines to orders stays enforced during the data load.
```

**Use:** finding the load order from the foreign keys, then loading parents first

```sql
WITH RECURSIVE edges AS (
    SELECT conrelid AS child_oid, confrelid AS parent_oid
    FROM pg_constraint
    WHERE contype = 'f'
      AND conrelid <> confrelid
),
levels AS (
    SELECT c.oid AS table_oid, 0 AS load_pass
    FROM pg_class c
    JOIN pg_namespace n ON n.oid = c.relnamespace
    WHERE c.relkind IN ('r', 'p')
      AND n.nspname NOT IN ('pg_catalog', 'information_schema')
      AND n.nspname NOT LIKE 'pg_toast%'
      AND NOT EXISTS (SELECT 1 FROM edges e WHERE e.child_oid = c.oid)
    UNION ALL
    SELECT e.child_oid, l.load_pass + 1
    FROM edges e
    JOIN levels l ON l.table_oid = e.parent_oid
    WHERE l.load_pass < 50
)
SELECT table_oid::regclass::text AS table_name,
       max(load_pass) AS load_pass
FROM levels
GROUP BY table_oid
ORDER BY load_pass, table_name;
```

Run one `pg_restore --data-only` pass per `load_pass` value, naming that
pass's tables with `--table`. A table the query does not list sits in a
foreign key cycle. For those tables, drop the foreign keys as the table
owner, load the data, and add the foreign keys back.

The alternative to parent-first passes: drop every foreign key, load in
one pass, and add them back. Adding a foreign key back checks every
existing row, so a violation surfaces then.

Add `--no-owner` to skip the original owners. Add `--role` to make a
named role own the restored objects. When the grants name roles the
target lacks, add `--no-acl`, and apply the grants yourself after you
create those roles.

Treat exit status 1 as a failed load, even when most tables have rows.
Compare exact row counts with the source. See `verify-exact-row-counts`.

On pgEdge Enterprise Postgres, the Control Plane migration guide
declares the restoring user with the `SUPERUSER` attribute in the
database spec. It also excludes the `spock` schema from the dump.

On pgEdge Starfleet Managed, neither `admin` nor `app` is a superuser,
so `--disable-triggers` cannot work. Load as `app` with `--no-owner`,
`--no-acl` and `--role=app`, so that `app` owns every object. Load the
schema first, then the data in one pass per foreign key level.

Reference: [Postgres: pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html)
