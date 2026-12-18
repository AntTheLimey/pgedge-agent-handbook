---
title: Grant Read Access with Default Privileges for the Owning Role
consequence: breaks
topology: distributed-caution
---

## Grant Read Access with Default Privileges for the Owning Role

`GRANT SELECT ON ALL TABLES IN SCHEMA` covers only the tables that exist
when you run it. `ALTER DEFAULT PRIVILEGES` covers future tables, but only
tables that the named role creates. Run it without `FOR ROLE` and it
applies to tables that you create, which is often not the role that runs
the migrations.

**Avoid:** default privileges set for the wrong creator

```sql
CREATE TABLE orders (
    order_id    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id bigint NOT NULL,
    status      text NOT NULL,
    total_cents bigint NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);

-- Run as an administrator. Migrations run as shop_owner, so tables
-- that shop_owner creates later get no grant for the agent.
GRANT SELECT ON ALL TABLES IN SCHEMA public TO support_agent;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT SELECT ON TABLES TO support_agent;
```

**Use:** existing tables, plus future tables created by the owner

```sql
GRANT USAGE ON SCHEMA public TO support_agent;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO support_agent;

ALTER DEFAULT PRIVILEGES FOR ROLE shop_owner IN SCHEMA public
    GRANT SELECT ON TABLES TO support_agent;

-- Stop roles without their own grant, the agent included, from creating
-- objects in public.
REVOKE CREATE ON SCHEMA public FROM PUBLIC;

-- Check what the agent can do on one table.
SELECT has_table_privilege('support_agent', 'orders', 'SELECT') AS can_read,
       has_table_privilege('support_agent', 'orders', 'INSERT') AS can_insert,
       has_table_privilege('support_agent', 'orders', 'UPDATE') AS can_update,
       has_table_privilege('support_agent', 'orders', 'DELETE') AS can_delete;
```

Grant only `SELECT`, and only on the schemas the agent needs. Do not grant
`INSERT`, `UPDATE`, `DELETE`, `TRUNCATE` or schema `CREATE` to a read-only
agent. A read-only transaction setting is not a substitute, because the
connected role can change it. See
[session-enforce-read-only](session-enforce-read-only.md).

From Postgres 15, new databases no longer grant `PUBLIC` the `CREATE`
privilege on the `public` schema. A database upgraded or restored from an
older release keeps its old permissions. Run the `REVOKE` above on any
database that started before Postgres 15.

`PUBLIC` still receives `EXECUTE` on new functions and procedures by
default. When a function changes data or reads data the agent must not
see, revoke `EXECUTE` from `PUBLIC`. Then grant it only to the roles that
need it.

On pgEdge Starfleet, the built-in `app_read_only` role reads every table
that `app` can read, and the database refuses every write from it. Use it
when the agent may read everything `app` reads. Use a dedicated role with
narrower grants when the agent must see less.

**On a multi-master cluster:** when `spock.enable_ddl_replication` is
`on`, Spock replays `GRANT`, `REVOKE` and `ALTER DEFAULT PRIVILEGES`
statements on the other nodes. The agent role must already exist on
every node. With automatic DDL replication off, run the statements on
each node. After the grants, run the `has_table_privilege` check on
each node.

Reference: [Postgres ALTER DEFAULT PRIVILEGES](https://www.postgresql.org/docs/current/sql-alterdefaultprivileges.html)
