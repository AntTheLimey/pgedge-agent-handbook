---
title: Log Every Statement the Agent Role Runs
consequence: hygiene
topology: distributed-caution
---

## Log Every Statement the Agent Role Runs

When an agent returns a wrong answer or changes the wrong rows, you need the
SQL it sent, not the model's account of it. Turn on audit logging for the
agent's role only, so the log holds the agent's statements without every
application query.

**Avoid:** no audit, or statement logging for the whole server

```sql
-- Nothing records the agent's statements.
-- Turning on log_statement = 'all' for the whole server instead
-- floods the log with every application query.
ALTER SYSTEM SET log_statement = 'all';
```

**Use:** pgaudit session logging set on the agent role

```sql
-- Needs pgaudit in shared_preload_libraries. A superuser runs these.
CREATE EXTENSION IF NOT EXISTS pgaudit;

ALTER ROLE support_agent SET pgaudit.log = 'read, write, ddl, role';
ALTER ROLE support_agent SET pgaudit.log_relation = on;

-- Without pgaudit, log this role's statements with a core setting.
-- Run as a superuser, or as a role granted SET on log_statement.
ALTER ROLE report_agent SET log_statement = 'all';
```

pgaudit writes to the standard Postgres log. Its classes include `READ` for
`SELECT` and `COPY` from a table, `WRITE` for data changes, `DDL`, and `ROLE`
for grants and role changes. With `pgaudit.log_relation` on, it writes one
entry per table a statement touches. Only a superuser can change pgaudit
settings. A role-level setting is not inherited through role membership, and
`SET ROLE` does not change it.

The core `log_statement` setting takes `none`, `ddl`, `mod` or `all`. Only
a superuser, or a role granted `SET` on the parameter, can change it.
`log_statement` does not log a statement with a simple syntax error.
Set `log_min_error_statement` to `error` or lower to capture those too.

Identify the agent by its role (`usename`, `%u` in `log_line_prefix`),
which needs one login role per agent. The client chooses its own
`application_name`, so use that only to tell one agent's tasks apart.
The pgEdge MCP Server labels every connection `pgEdge Natural Language
Agent` unless its connection string sets `application_name`.

Logs hold statement text, which can include personal data and plaintext
passwords. Restrict who can read the server log. Keep it out of what the agent
can read. pgaudit logging is best effort and not transactional, so a crash can
lose entries.

Do not change `shared_preload_libraries` or server-wide logging unless you
have been asked to configure the server.

On pgEdge Starfleet, pgaudit is installed on every Managed database, and
pgEdge configures it.

pgEdge Enterprise Postgres ships pgaudit as a packaged component.

**On a multi-master cluster:** Spock never replicates `ALTER SYSTEM`, so set
server logging on every node. Role settings live in `pg_db_role_setting`. When
`spock.enable_ddl_replication` is `on`, Spock replays `ALTER ROLE ... SET` on
the other nodes. When it is `off`, run the statement on each node. Check the
role settings on every node. Each node writes its own log, so collect the logs
from every node to see all the agent ran.

Reference: [pgaudit](https://github.com/pgaudit/pgaudit)
