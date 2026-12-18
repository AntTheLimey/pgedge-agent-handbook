---
title: Give Each Agent Its Own Login Role
consequence: breaks
topology: distributed-caution
---

## Give Each Agent Its Own Login Role

An agent that connects as a superuser, or as the role that owns the
application tables, can change or drop anything that role can reach. Any
text that steers the agent, including text the agent reads from the
database, then reaches all of it. Create a separate login role for each
agent, and grant that role only what the agent needs.

**Avoid:** the agent is a member of the role that owns the tables

```sql
-- shop_owner owns customers and runs the migrations.
CREATE TABLE customers (
    customer_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email       text NOT NULL,
    full_name   text NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE ROLE support_agent LOGIN PASSWORD '<password>';
GRANT shop_owner TO support_agent;
```

**Use:** a separate role with explicit attributes and explicit grants

```sql
CREATE ROLE support_agent LOGIN
    NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS
    PASSWORD '<password>';

GRANT CONNECT ON DATABASE shop TO support_agent;
GRANT USAGE ON SCHEMA public TO support_agent;
GRANT SELECT ON customers TO support_agent;

-- Check the result.
SELECT rolname, rolsuper, rolcreaterole, rolcreatedb, rolbypassrls
FROM pg_roles
WHERE rolname = 'support_agent';

SELECT r.rolname AS member_of
FROM pg_auth_members AS m
JOIN pg_roles AS r ON r.oid = m.roleid
WHERE m.member = 'support_agent'::regrole;
```

`NOSUPERUSER`, `NOCREATEDB`, `NOCREATEROLE` and `NOBYPASSRLS` are the defaults;
write them out so a reviewer sees the intent. A superuser can access every
object whatever its privileges. A table owner holds every privilege on its
table. Neither role is a safe identity for an agent.

Membership in another role is a second path to its privileges. On Postgres 16
and later, a membership grant carries a `SET` option, default `TRUE`, that lets
the member run `SET ROLE` to the granted role. When an agent must inherit a
group role's read privileges, grant the membership with `WITH INHERIT TRUE, SET
FALSE`. Never grant the agent membership in the role that owns the tables.

Give each agent its own role, even when two agents need the same
privileges. A separate role lets you revoke one agent, cap its sessions
and find its statements in the logs by user name.

On pgEdge Starfleet, every database has three built-in roles: `admin`,
`app` and `app_read_only`. `app` owns the database and its objects, and
no built-in role is a superuser. `admin` can create further roles, and the
documentation advises creating a role manager with `CREATEROLE` first and
creating every other role from it. A new role cannot create objects in the
`public` schema. Grant it access to application tables by connecting as
`app` and running `GRANT`.

**On a multi-master cluster:** roles live in shared catalogs, which
logical decoding does not carry. When `spock.enable_ddl_replication` is
`on`, Spock replays a top-level `CREATE ROLE`, `ALTER ROLE`, `GRANT` or
`REVOKE` on the other nodes as statement text. Run each statement on one
node only. If you also run a `CREATE ROLE` on a second node, each
replayed copy fails where the role already exists. The replayed text includes any password
it contains. With automatic DDL replication off, run every statement on
each node yourself. Either way, query `pg_roles` on every node to confirm
the role, and check the grants on each node.

Reference: [Postgres CREATE ROLE](https://www.postgresql.org/docs/current/sql-createrole.html)
