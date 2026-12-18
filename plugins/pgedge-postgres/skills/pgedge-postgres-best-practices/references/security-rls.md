---
title: Isolate Tenants with Row-Level Security
consequence: breaks
topology: any
---

## Isolate Tenants with Row-Level Security

A shared table that relies on every query adding `WHERE tenant_id = ...`
leaks data the first time a query forgets it. Row-level security (RLS)
makes Postgres add the condition to every query on the table.

**Avoid:** isolation depends on every query

```sql
CREATE TABLE projects (
    id bigint PRIMARY KEY,
    tenant_id bigint NOT NULL,
    name text NOT NULL
);

-- One missing condition returns every tenant's rows.
SELECT id, name FROM projects;
```

**Use:** a policy filters every query

```sql
ALTER TABLE projects ENABLE ROW LEVEL SECURITY;
ALTER TABLE projects FORCE ROW LEVEL SECURITY;

CREATE POLICY projects_tenant_isolation ON projects
    USING (
        tenant_id = nullif(current_setting('app.tenant_id', true), '')::bigint
    )
    WITH CHECK (
        tenant_id = nullif(current_setting('app.tenant_id', true), '')::bigint
    );

CREATE INDEX projects_tenant_id_idx ON projects (tenant_id);

-- The application sets the tenant for each transaction.
BEGIN;
SET LOCAL app.tenant_id = '42';
SELECT id, name FROM projects;
COMMIT;
```

Conditions:

- `app.tenant_id` is not a credential. Postgres lets any session `SET`
  a two-part parameter name, so a caller who can send its own SQL can
  pick another tenant. Use this pattern only when trusted application
  code sets the value from the authenticated user and the caller cannot
  send SQL on that connection. For an agent or any other caller that
  writes its own SQL, give it its own role and key the policy to that
  role with `TO`.
- `USING` filters the rows that a query can see. `WITH CHECK` rejects new
  or changed rows that break the policy.
- The table owner bypasses RLS unless the table has
  `FORCE ROW LEVEL SECURITY`. Superusers and roles with `BYPASSRLS` always
  bypass it. Connect the application with a role that has neither.
- When `app.tenant_id` is not set, `current_setting(..., true)` returns
  null instead of an error. The `nullif` call turns an empty value into
  null too. A null tenant matches no rows, so nothing leaks.
- Use `SET LOCAL` inside a transaction, so the value does not leak to the
  next client of a pooled connection.
- Index the column that the policy tests. The policy condition runs on
  every query.

On a multi-master cluster, a policy limits only the sessions on the node
they connect to. Spock applies replicated rows on the receiving node
without evaluating its policies.

Reference: [Postgres docs: Row Security Policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
