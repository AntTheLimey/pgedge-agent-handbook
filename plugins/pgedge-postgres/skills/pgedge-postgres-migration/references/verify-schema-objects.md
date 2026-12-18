---
title: Compare Schema Objects Per Column, Not Per Catalog Row
consequence: breaks
topology: any
---

## Compare Schema Objects Per Column, Not Per Catalog Row

Across different major versions, a schema compare that counts catalog
rows reports losses that are not there: Postgres 18 stores each `NOT
NULL` as a `pg_constraint` row with `contype = 'n'`, and earlier
versions do not. Also compare function grants and default privileges,
which a restore can drop without an error.

**Avoid:** counting all constraints across major versions

```sql
SELECT count(*) AS constraints
FROM pg_constraint
WHERE connamespace = 'public'::regnamespace;
-- 18 on the source, 46 on a Postgres 18 target, with nothing lost
```

**Use:** comparing objects by kind, constraints without NOT NULL rows, and nullability per column

```sql
-- Relations by kind
SELECT n.nspname, c.relkind, count(*) AS objects
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
  AND n.nspname NOT LIKE 'pg_toast%'
GROUP BY n.nspname, c.relkind
ORDER BY 1, 2;

-- Constraints by type, leaving out NOT NULL rows
SELECT conrelid::regclass AS table_name, contype, count(*) AS constraints
FROM pg_constraint
WHERE connamespace = 'public'::regnamespace
  AND contype <> 'n'
GROUP BY 1, 2
ORDER BY 1, 2;

-- Nullability per column
SELECT c.oid::regclass AS table_name, a.attname, a.attnotnull
FROM pg_attribute a
JOIN pg_class c ON c.oid = a.attrelid
WHERE c.relnamespace = 'public'::regnamespace
  AND c.relkind IN ('r', 'p')
  AND a.attnum > 0
  AND NOT a.attisdropped
ORDER BY 1, 2;

-- Function grants
SELECT p.oid::regprocedure AS function_name, p.proacl
FROM pg_proc p
WHERE p.pronamespace = 'public'::regnamespace
ORDER BY 1;

-- Default privileges for objects created later
SELECT pg_get_userbyid(d.defaclrole) AS for_role,
       d.defaclnamespace::regnamespace AS schema_name,
       d.defaclobjtype,
       d.defaclacl
FROM pg_default_acl d
ORDER BY 1, 2, 3;
```

Run each query on both sides and compare the output.

Some targets set default privileges that give `EXECUTE` on new functions
to the owner only. There, a function restored with `--no-acl` loses the
`PUBLIC` grant it had on the source, and a policy that calls it fails
with a permission error for every role except the owner.

Default privileges belong to the role that set them. When that role does
not exist on the target, its default privileges do not come across, and
tables created after the move get no grants. On the target, set default
privileges as the role that will create the tables.

Reference: [Postgres: pg_constraint](https://www.postgresql.org/docs/current/catalog-pg-constraint.html)
