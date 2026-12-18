---
name: pgedge-agent-database-access
description: Use when you give an AI agent, LLM, MCP server or text-to-SQL tool access to a Postgres database, or review that access. Covers a dedicated agent login role, a read-only role with GRANT SELECT and ALTER DEFAULT PRIVILEGES, least privilege, views and column grants that hide sensitive columns, row-level security for agents, default_transaction_read_only versus the pgEdge SafeSession extension, statement_timeout, lock_timeout, idle_in_transaction_session_timeout and connection limits per role, human approval for agent writes, LIMIT and EXPLAIN before heavy queries, anonymized copies with pgEdge Anonymizer, secrets in readable tables, auditing what an agent ran with pgaudit and application_name, the pgEdge MCP Server (pgedge-postgres-mcp) read-only mode, allow_writes and tool settings, and prompt injection reaching the database. Not for general schema and query rules (use `pgedge-postgres-best-practices`) or vector search and RAG (use `pgedge-postgres-ai`).
license: PostgreSQL
metadata:
  author: pgEdge
---

# pgEdge Agent Database Access

Safe Postgres access for an AI agent, or an MCP server acting for one, through
database roles, session settings and server configuration.

## When to Apply

- You create the database role an agent or MCP server connects as.
- You decide which tables, columns and rows an agent may read.
- You let an agent propose or run writes.
- You configure the pgEdge MCP Server's database connections and tools.
- You set limits or audit logging for agent sessions.
- You review an existing agent setup for least privilege.

## Rule Categories

| Priority | Category | Prefix |
| --- | --- | --- |
| 1 | Roles and grants | `role-` |
| 2 | Session controls | `session-` |
| 3 | pgEdge MCP Server | `mcp-` |
| 4 | Query guardrails | `guard-` |
| 5 | Data exposure | `data-` |
| 6 | Audit and tracing | `audit-` |

## Topology

Every rule declares one topology value:

| Value | Meaning |
| --- | --- |
| `any` | The rule holds on a single node and on a multi-master cluster. |
| `single-node-only` | The rule is correct on one node and wrong on a multi-master cluster. The multi-master paragraph gives the replacement. |
| `distributed-caution` | The rule holds on a cluster with an extra condition, which the multi-master paragraph states. |

## Facts Most Tasks Need

- The database role is the boundary. A read-only setting, a client
  prompt or an MCP Server mode only adds a layer above it.
- `default_transaction_read_only` is a default that the connected role
  can turn off with `SET`.
- On a Spock cluster, roles do not replicate as row changes. With
  `spock.enable_ddl_replication` on, Spock replays `CREATE ROLE`,
  `ALTER ROLE`, `GRANT` and `REVOKE` on the other nodes. Check the agent
  role on every node.

## How to Use

Read [references/_sections.md](references/_sections.md) for the rule list, then
the rule files whose prefix matches the task. For a new agent, read every
`role-` and `session-` rule. When the agent connects through the pgEdge MCP
Server, also read every `mcp-` rule.
