---
title: Narrow the MCP Server's Tools, Users and Connections
consequence: breaks
topology: any
---

## Narrow the MCP Server's Tools, Users and Connections

Every tool the pgEdge MCP Server advertises is something the model can call,
and every database entry is somewhere it can reach. Turn off the tools the
agent does not need. Restrict each database entry to the users who need it.
Keep authentication and TLS on. These settings narrow what the agent can
attempt. The database role from [mcp-role-is-boundary](mcp-role-is-boundary.md)
still decides what succeeds.

**Avoid:** every tool on, every user on every database, writes allowed

```yaml
databases:
    - name: "production"
      host: "db.internal"
      database: "shop"
      user: "shop_owner"
      allow_writes: true
      available_to_users: []

builtins:
  tools:
    llm_connection_selection: true
```

**Use:** only the needed tools, one user per entry, read-only

```yaml
databases:
    - name: "support-reports"
      host: "db.internal"
      database: "shop"
      user: "support_agent"
      password: ""
      sslmode: "verify-full"
      allow_writes: false
      allow_llm_switching: false
      available_to_users:
          - "support-team"

builtins:
  tools:
    query_database: true
    get_schema_info: true
    count_rows: true
    execute_explain: true
    similarity_search: false
    generate_embedding: false
    llm_connection_selection: false
```

What each control does:

- A tool set to `false` under `builtins` is not advertised to the model,
  and a call to it returns an error. The `read_resource` tool is always
  on.
- `llm_connection_selection` is off by default. When on, it lets the model
  list and switch between configured databases. Set
  `allow_llm_switching: false` on any database the model must not switch
  to.
- `available_to_users` limits a database entry to the named MCP Server
  users. An empty list means every user.
- `allow_writes` defaults to `false`. Leave it off for any database that
  holds production data.

Map each MCP Server user to its own database entry and its own database
role. Row-level security and column grants then apply per user, because
each entry connects as a different role.

In HTTP mode, the server requires authentication on its MCP endpoint by
default, through API tokens, user accounts or OAuth. Do not start it with
`-no-auth` outside a local test. With authentication on, each API token gets
its own connection pool, so a session setting made for one token does not
affect another. Serve the HTTP endpoint over TLS. When you have the database
server's certificate authority, connect to the database with `sslmode` set to
`verify-full`.

On pgEdge Starfleet, the MCP Server refuses every client connection until you
add an address range to its allowlist. The database allowlist does not apply to
the MCP Server. Add only the ranges your agents connect from. pgEdge Starfleet
sets the server's role from the `Allow writes` setting; see
[mcp-role-is-boundary](mcp-role-is-boundary.md).

Reference: [pgEdge MCP Server feature configuration](https://github.com/pgEdge/pgedge-postgres-mcp/blob/main/docs/guide/feature_config.md)
