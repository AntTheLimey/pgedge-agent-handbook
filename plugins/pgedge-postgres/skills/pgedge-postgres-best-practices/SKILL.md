---
name: pgedge-postgres-best-practices
description: "Use when writing or reviewing Postgres SQL, for one node or a pgEdge Spock multi-master (distributed) cluster: creating or altering tables, choosing column types and primary keys (identity, serial, UUIDv7, Snowflake sequences), adding constraints or partitions, schema changes on live tables (lock_timeout, NOT VALID, CREATE INDEX CONCURRENTLY, column defaults), prepared statements behind a pooler, deadlocks, row-level security, SECURITY DEFINER functions, upserts with ON CONFLICT, job queues with SKIP LOCKED and advisory locks. Each rule says whether it holds on a cluster, covering unique constraints, replica identity, UNLOGGED tables, large objects and DDL replication. Not for operating Spock clusters or resolving conflicts (use pgedge-multi-master), vector search or RAG (use pgedge-postgres-ai), giving an AI agent database access (use pgedge-agent-database-access), moving an existing database (use pgedge-postgres-migration), or HA, backups and upgrades (use pgedge-postgres-operations)."
license: PostgreSQL
metadata:
  author: pgEdge
---

# pgEdge Postgres Best Practices

Rules for Postgres schema, queries and migrations that perform well on one node
and stay correct on a pgEdge Spock multi-master cluster.

## When to Apply

Read the matching rules when you:

- create or alter a table, or choose a column type or primary key
- add a constraint or a partition
- write a migration that runs against a live table
- use prepared statements behind a connection pooler, or fix deadlocks
- write upserts, job queues or advisory locks
- set up row-level security, roles or `SECURITY DEFINER` functions
- write any SQL for a database that runs Spock multi-master replication

## Rule Categories

| Priority | Category | Prefix |
| --- | --- | --- |
| 1 | Schema Design | `schema-` |
| 2 | Multi-Master Essentials | `dist-` |
| 3 | Safe Schema Changes | `ddl-` |
| 4 | Security | `security-` |
| 5 | Concurrency and Locking | `lock-` |
| 6 | Data Access Patterns | `data-` |
| 7 | Connection Management | `conn-` |

## Topology

Every rule declares one topology value:

| Value | Meaning |
| --- | --- |
| `any` | The rule holds on a single node and on a multi-master cluster. |
| `single-node-only` | The rule is correct on one node and wrong on a multi-master cluster. The multi-master paragraph gives the replacement. |
| `distributed-caution` | The rule holds on a cluster with an extra condition, which the multi-master paragraph states. |

## How to Use

1. Read [references/_sections.md](references/_sections.md): every rule file by
   category, with title and topology.
2. Read the rule files whose prefix matches the task.
3. When the code, configuration or developer shows the database runs Spock
   multi-master replication, read every `dist-` rule and follow the
   multi-master paragraph of each rule you apply. When it is unknown, ask
   only if a rule you apply has topology `single-node-only`, since only
   then does the answer change the SQL.
4. When a rule depends on a server setting, name the setting and its value to
   the developer. Do not change a server that you were not asked to change.
