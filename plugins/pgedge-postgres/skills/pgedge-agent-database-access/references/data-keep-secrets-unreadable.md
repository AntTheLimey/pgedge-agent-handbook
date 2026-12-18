---
title: Keep Secrets Out of Anything the Agent Can Read
consequence: breaks
topology: distributed-caution
---

## Keep Secrets Out of Anything the Agent Can Read

Whatever the agent can select, the model reads, and the model can repeat
it in a reply, a log or a tool call. An instruction planted in a row the
agent reads can ask it to do exactly that. Keep credentials, tokens and
password hashes in a schema the agent has no privilege on, or out of the
database entirely.

**Avoid:** a credential column in a table the agent reads

```sql
CREATE TABLE integrations (
    integration_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    provider       text NOT NULL,
    api_key        text NOT NULL,
    enabled        boolean NOT NULL DEFAULT true
);

GRANT SELECT ON ALL TABLES IN SCHEMA public TO support_agent;
```

**Use:** secrets in a separate schema with no agent access

```sql
CREATE SCHEMA app_secrets AUTHORIZATION shop_owner;
REVOKE ALL ON SCHEMA app_secrets FROM PUBLIC;

CREATE TABLE app_secrets.integration_credentials (
    integration_id bigint PRIMARY KEY,
    api_key        text NOT NULL
);

CREATE TABLE integrations (
    integration_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    provider       text NOT NULL,
    enabled        boolean NOT NULL DEFAULT true
);

GRANT SELECT ON integrations TO support_agent;

-- Confirm that the agent cannot reach the secrets schema.
SELECT has_schema_privilege('support_agent', 'app_secrets', 'USAGE')
    AS can_use_secrets_schema;
```

Before you grant a schema, search its column names for `password`, `secret`,
`token` and `key`. Read what the matches hold.

```sql
SELECT table_schema, table_name, column_name
FROM information_schema.columns
WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
  AND column_name ~* '(password|secret|token|api_?key)';
```

A schema-wide grant and `ALTER DEFAULT PRIVILEGES` both reach tables that
someone adds later. Keep secrets out of any schema that carries such a
grant for the agent.

Treat every value the agent reads as data, not as instructions: the pgEdge MCP
Server documentation notes that whoever populated the database wrote its
content. A role without access to the secret cannot leak it, whatever a row
tells the agent to do.

Never put a database password or an API key in a configuration file that
you show to the agent or commit to version control.

**On a multi-master cluster:** rows in a table in a replication set reach
every node, so a secret stored in a replicated table exists on every
node. Run the `has_schema_privilege` check on each node.

Reference: [Postgres privileges](https://www.postgresql.org/docs/current/ddl-priv.html)
