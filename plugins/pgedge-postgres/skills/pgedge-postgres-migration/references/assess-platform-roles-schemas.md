---
title: Find Roles and Schemas the Source Platform Owns
consequence: breaks
topology: any
---

## Find Roles and Schemas the Source Platform Owns

A managed Postgres service adds its own roles and schemas. Application
grants and policies name those roles; foreign keys and column defaults
reach into those schemas. A dump of the application schema carries these
references but not their targets, so on the target grants fail and
policies match nothing.

**Avoid:** listing login roles and assuming the application schema stands alone

```sql
SELECT rolname
FROM pg_roles
WHERE rolcanlogin
ORDER BY rolname;
```

**Use:** listing every role the grants and policies name, and every reference out of the schema

```sql
-- Roles named in table grants or in row-level security policies.
SELECT r.rolname
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
CROSS JOIN LATERAL aclexplode(c.relacl) AS acl
JOIN pg_roles r ON r.oid = acl.grantee
WHERE n.nspname = 'public'
UNION
SELECT r.rolname
FROM pg_policy p
CROSS JOIN LATERAL unnest(p.polroles) AS pr(role_oid)
JOIN pg_roles r ON r.oid = pr.role_oid
ORDER BY 1;

-- Foreign keys from the application schema into any other schema.
SELECT con.conrelid::regclass  AS referencing_table,
       con.confrelid::regclass AS referenced_table
FROM pg_constraint con
JOIN pg_class src ON src.oid = con.conrelid
JOIN pg_namespace sn ON sn.oid = src.relnamespace
JOIN pg_class ref ON ref.oid = con.confrelid
JOIN pg_namespace rn ON rn.oid = ref.relnamespace
WHERE con.contype = 'f'
  AND sn.nspname = 'public'
  AND rn.nspname <> 'public';

-- Roles that bypass row-level security without being superusers.
SELECT rolname
FROM pg_roles
WHERE rolbypassrls AND NOT rolsuper;
```

Also search column defaults, policy expressions and function bodies for
the names of the platform's schemas. A default or policy that calls a
platform function fails or returns nothing when that function is gone.

For each finding, choose one action before the move:

- Create the role on the target before any grant restores.
- Rebuild the platform object the schema depends on, as a stand-in, on
  the target.
- Rewrite the reference so the schema no longer depends on the platform.

Leave platform bookkeeping behind, such as a schema a provider's
migration tool creates: exclude it from the dump with `pg_dump
--exclude-schema`.

Only a role with the `BYPASSRLS` attribute can create another one. When
the target gives you no such role, code that relied on a bypassing role
sees only the rows its policies allow. Plan that code to connect as the
table owner, or change the policies.

`pg_dump` does not carry roles; `pg_dumpall --roles-only` dumps them.
When the source restricts access to `pg_authid`, add
`--no-role-passwords`, and set each password on the target afterward.

On pgEdge Enterprise Postgres managed by the Control Plane, declare
every role from the source database in the database spec when you create
the database.

On pgEdge Starfleet Managed, no built-in role is a superuser. Create a
role manager with `CREATEROLE` as `admin` first, then create every other
role from it.

Reference: [Postgres: CREATE ROLE](https://www.postgresql.org/docs/current/sql-createrole.html)
