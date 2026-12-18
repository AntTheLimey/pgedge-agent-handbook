---
title: Connect the MCP Server as a Role That Cannot Write
consequence: breaks
topology: distributed-caution
---

## Connect the MCP Server as a Role That Cannot Write

The pgEdge MCP Server runs every query as the database user in its
configuration. Its own documentation says to treat its read-only mode as
protection against accidents, not against an adversary. The role's privileges
are the boundary that no client can undo. Connect the server as a role with no
write privileges.

**Avoid:** the server connects as the table owner and relies on read-only mode

```yaml
databases:
    - name: "shop"
      host: "db.internal"
      port: 5432
      database: "shop"
      user: "shop_owner"
      sslmode: "verify-full"
      # allow_writes defaults to false, so this connection is read-only,
      # but shop_owner can write the moment that protection is bypassed.
```

**Use:** a read-only role, with the server's read-only mode on top

```sql
CREATE ROLE mcp_reader LOGIN PASSWORD '<password>';
GRANT CONNECT ON DATABASE shop TO mcp_reader;
GRANT USAGE ON SCHEMA public TO mcp_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO mcp_reader;
ALTER DEFAULT PRIVILEGES FOR ROLE shop_owner IN SCHEMA public
    GRANT SELECT ON TABLES TO mcp_reader;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
```

```yaml
databases:
    - name: "shop"
      host: "db.internal"
      port: 5432
      database: "shop"
      user: "mcp_reader"
      # Leave password empty and supply it from a .pgpass file or
      # an environment variable, never in this file.
      password: ""
      sslmode: "verify-full"
      allow_writes: false
```

With `allow_writes` at its default of `false`, the server enforces
read-only mode in four layers:

- It sends every statement through the extended query protocol, which
  carries one statement per message.
- It requests read-only access in the `BEGIN` that starts each
  transaction.
- It sets `default_transaction_read_only` on each connection, and again
  when the connection returns to the pool.
- It rejects statements known to escape read-only mode, such as
  `SET SESSION AUTHORIZATION`, `ALTER ROLE`, `DO` blocks and
  `COPY ... TO PROGRAM`.

Two of these layers, the read-only `BEGIN` and `default_transaction_read_only`,
are Postgres settings that the connected role can change through ordinary SQL.
The statement guard rejects only the constructs it recognizes. Revoked
privileges hold even if every other layer fails.

Revoking `INSERT`, `UPDATE` and `DELETE` is not enough on its own. Also
close schema `CREATE`, grants that future tables would inherit, and
`EXECUTE` on functions that write or act outside the transaction. Repeat
the grants and revokes for every schema the role can reach.

A retrieved row can carry instructions aimed at the model. The server
documentation describes a document that asks the assistant to copy it into
the table it came from. A role without write privileges stops that attack
from completing, whatever the client or the model does.

On pgEdge Starfleet, the MCP Server connects as `app_read_only` when
`Allow writes` is off. That role reads every table `app` can read, and the
database refuses every write from it. With `Allow writes` on, the server
connects as `app` and can change every object `app` owns. Revoking a
privilege from `app` also removes it from `app_read_only`. Keep data the
agent must not read out of tables that `app` can read.

pgEdge Enterprise Postgres ships the MCP Server as a packaged component.
You write its configuration, so you choose the role it connects as.

**On a multi-master cluster:** when `spock.enable_ddl_replication` is
`on`, Spock replays the `CREATE ROLE`, `GRANT` and `REVOKE` statements on
the other nodes, so run them on one node only. When it is `off`, roles
and privileges do not replicate, because logical decoding does not carry
catalog changes. Then run every statement on each node. The MCP Server
can list several hosts for failover, so check the role's privileges on
every node it may connect to.

Reference: [pgEdge MCP Server security guide](https://github.com/pgEdge/pgedge-postgres-mcp/blob/main/docs/guide/security.md)
