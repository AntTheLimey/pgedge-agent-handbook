---
title: Set Timeouts and a Connection Limit on the Agent Role
consequence: degrades
topology: distributed-caution
---

## Set Timeouts and a Connection Limit on the Agent Role

An agent can generate a query that scans a large table for hours, leave a
transaction open while it waits for a model reply, or open connections in a
retry loop. Every timeout defaults to zero, which means no limit, and a login
role has no connection limit by default. Set the limits on the agent's role, so
they apply to the agent and nothing else.

**Avoid:** no limits, or limits for every session on the server

```sql
CREATE ROLE report_agent LOGIN PASSWORD '<password>';
-- No timeouts and no connection limit. Setting statement_timeout in
-- postgresql.conf instead would also cut off maintenance and batch jobs.
```

**Use:** limits on the agent role only

```sql
ALTER ROLE report_agent SET statement_timeout = '30s';
ALTER ROLE report_agent SET lock_timeout = '2s';
ALTER ROLE report_agent SET idle_in_transaction_session_timeout = '60s';
ALTER ROLE report_agent CONNECTION LIMIT 5;

-- PostgreSQL 17 and later: cap a whole transaction as well.
ALTER ROLE report_agent SET transaction_timeout = '120s';

-- Read the stored role settings.
SELECT r.rolname, s.setconfig, r.rolconnlimit
FROM pg_db_role_setting AS s
JOIN pg_roles AS r ON r.oid = s.setrole
WHERE r.rolname = 'report_agent';
```

What each setting does:

- `statement_timeout` cancels any statement that runs longer than the
  limit.
- `lock_timeout` cancels a statement that waits longer than the limit for
  any one lock.
- `idle_in_transaction_session_timeout` ends a session that sits idle
  inside an open transaction longer than the limit.
- `transaction_timeout` ends a session whose transaction runs longer than
  the limit, on Postgres 17 and later.
- `CONNECTION LIMIT` caps the role's concurrent connections.

Choose values from the agent's real workload. The values above are
examples, not recommendations.

Role settings become a new session's defaults, which `SET` can change for the
rest of the session. Treat these limits as protection against accidents, not
against an agent that tries to escape them.

Postgres enforces `CONNECTION LIMIT` approximately, and never for a superuser.
Prepared transactions and background workers do not count toward it. When the
agent connects through a pool, such as the pgEdge MCP Server's `pool_max_conns`
setting, keep the pool size at or below the role's limit.

**On a multi-master cluster:** role settings live in `pg_db_role_setting`,
a catalog that every database on one server shares. The connection limit
is an attribute of the role. Each node keeps its own copy of both. When
`spock.enable_ddl_replication` is `on`, Spock replays `ALTER ROLE`
statements on the other nodes, including `ALTER ROLE ... SET` and
`CONNECTION LIMIT`. When it is `off`, run them on each node. Either way,
run the `pg_db_role_setting` query on every node, and apply any missing
setting there. Each node enforces its own connection limit.

Reference: [Postgres client connection defaults](https://www.postgresql.org/docs/current/runtime-config-client.html)
