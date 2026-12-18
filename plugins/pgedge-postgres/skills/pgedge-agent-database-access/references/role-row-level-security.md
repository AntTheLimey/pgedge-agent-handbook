---
title: Scope Agent Rows with Policies Keyed to the Role
consequence: breaks
topology: distributed-caution
---

## Scope Agent Rows with Policies Keyed to the Role

Row-level security filters rows inside the database, so it applies to whatever
SQL the agent writes. Key the policy to the agent's role. A policy keyed to a
session variable protects nothing when the agent can send its own SQL, because
Postgres accepts a `SET` for any two-part parameter name and the agent can set
the variable to another value.

**Avoid:** the policy trusts a setting the agent can change

```sql
CREATE TABLE support_tickets (
    ticket_id   bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    region      text NOT NULL,
    subject     text NOT NULL,
    body        text NOT NULL,
    opened_at   timestamptz NOT NULL DEFAULT now()
);

ALTER TABLE support_tickets ENABLE ROW LEVEL SECURITY;

CREATE POLICY region_scope ON support_tickets
    FOR SELECT
    USING (region = current_setting('app.region'));

-- The agent can run this itself and read another region:
-- SET app.region = 'us';
```

**Use:** one policy per agent role, and the owner is not exempt

```sql
ALTER TABLE support_tickets ENABLE ROW LEVEL SECURITY;
ALTER TABLE support_tickets FORCE ROW LEVEL SECURITY;

CREATE POLICY eu_agent_reads ON support_tickets
    FOR SELECT
    TO eu_support_agent
    USING (region = 'eu');

GRANT SELECT ON support_tickets TO eu_support_agent;

-- Review every policy on the table.
SELECT policyname, permissive, roles, cmd, qual
FROM pg_policies
WHERE tablename = 'support_tickets';
```

With row-level security enabled and no policy for a role, that role sees
no rows. Add a policy for each role that must read the table.

Policies are permissive by default, and Postgres combines permissive
policies with `OR`. A broad policy for another role, such as
`USING (true)` with no `TO` clause, also applies to the agent and opens
every row. Give every policy a `TO` clause, and read `pg_policies` after
each change.

Superusers and roles with `BYPASSRLS` always bypass row-level security. A
table owner bypasses it too unless the table has `FORCE ROW LEVEL
SECURITY`. Never connect an agent as any of these roles.

Unique, primary key and foreign key checks always bypass row-level
security. An agent that can insert rows can learn whether a hidden key
exists from a constraint error. Keep agents that write to a policy-scoped
table away from keys they must not discover.

A session variable is safe only when the agent cannot send its own SQL on
that connection. One example is a fixed tool that sets the variable from
the authenticated user and runs a fixed query. A text-to-SQL agent can
always send its own SQL.

**On a multi-master cluster:** when `spock.enable_ddl_replication` is
`on`, Spock replicates DDL statements other than the ones it excludes,
such as `CREATE DATABASE`. That includes `CREATE POLICY` and `CREATE
ROLE`. Create each role named in a `TO` clause before the policy. With
automatic DDL replication on, create it on one node. With it off, create
it on every node. Read `pg_policies` on each node after the change.

Reference: [Postgres row security policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html)
