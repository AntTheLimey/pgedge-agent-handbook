---
title: Expose a Separate Schema of Views to the Agent
consequence: breaks
topology: distributed-caution
---

## Expose a Separate Schema of Views to the Agent

A grant on the application schema shows the agent every table, column and row
in it, including ones added later. A separate schema of views lists exactly
what the agent may read, and the agent needs no privilege on the base tables.

**Avoid:** the agent reads the base tables directly

```sql
CREATE TABLE customers (
    customer_id   bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email         text NOT NULL,
    full_name     text NOT NULL,
    date_of_birth date,
    region        text NOT NULL,
    is_test       boolean NOT NULL DEFAULT false
);

GRANT USAGE ON SCHEMA public TO support_agent;
GRANT SELECT ON customers TO support_agent;
```

**Use:** a view schema, owned by the table owner, with no base-table grant

```sql
CREATE SCHEMA agent_api AUTHORIZATION shop_owner;

-- Run as shop_owner.
CREATE VIEW agent_api.customers
    WITH (security_barrier = true) AS
    SELECT customer_id, full_name, region
    FROM public.customers
    WHERE NOT is_test;

REVOKE ALL ON SCHEMA public FROM support_agent;
REVOKE ALL ON customers FROM support_agent;
GRANT USAGE ON SCHEMA agent_api TO support_agent;
GRANT SELECT ON agent_api.customers TO support_agent;
```

By default, Postgres checks access to a view's base tables against the view
owner, not the caller, so the agent needs a grant only on the view. Make the
owner a non-superuser role such as `shop_owner`.

Set `security_barrier = true` when the view filters rows that the agent must
not see. It stops a function in the agent's own `WHERE` clause from seeing rows
before the view's filter removes them. It can make queries on the view slower,
because the planner must reject any faster plan that could expose hidden rows.

When a base table uses row-level security, a view applies the policies of
the view owner by default. A table owner bypasses its own policies unless
the table has `FORCE ROW LEVEL SECURITY`. On Postgres 15 and later, set
`security_invoker = true` on the view when the agent's own policies must
apply. The agent then also needs `SELECT` on the base table.

A function that the view calls runs with the caller's privileges unless it is
`SECURITY DEFINER`, so the agent needs `EXECUTE` on every function the view
calls.

**On a multi-master cluster:** when `spock.enable_ddl_replication` is
`on`, Spock replicates the `CREATE SCHEMA`, `CREATE VIEW` and `GRANT`
statements. The agent role and `shop_owner` must exist on every node
first. Create them once with automatic DDL replication on, or on each
node with it off. Check the view and its grants on each node.

Reference: [Postgres CREATE VIEW](https://www.postgresql.org/docs/current/sql-createview.html)
