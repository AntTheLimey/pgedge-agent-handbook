---
name: pgedge-postgres-migration
description: Use when moving an existing Postgres database, self-hosted or on a managed Postgres service, to pgEdge in a brownfield migration. Covers how to migrate or move a database, dump and restore with pg_dump and pg_restore, a pg_restore that exits with status 1 or leaves a table empty, missing extensions or roles on the target, extension compatibility, encoding and collation or locale mismatches, major version differences, a logical replication cutover or zero-downtime migration, sequences after migration, row-count and schema verification, large objects, and multi-master readiness checks such as tables without primary keys, deferrable constraints, sequences to convert to Snowflake, unlogged tables, NOTIFY and advisory locks. Also covers adding nodes to an existing database after the move. Not for designing a new schema (use `pgedge-postgres-best-practices`), running a Spock cluster (use `pgedge-multi-master`), or upgrades, backups and high availability (use `pgedge-postgres-operations`).
license: PostgreSQL
metadata:
  author: pgEdge
---

# pgEdge Postgres Migration

Move an existing Postgres database to pgEdge and get its schema ready
for multi-master replication.

## When to Apply

- Plan a move from a self-hosted server or a managed Postgres service.
- Assess extensions, versions, roles, encoding and collation first.
- Run a dump and restore, or a logical replication move.
- Cut over, then verify counts, objects and indexes.
- Check a schema for multi-master readiness before adding nodes.

## Categories

| Priority | Category | Prefix |
| --- | --- | --- |
| 1 | Assess the source and target | `assess-` |
| 2 | Move the schema and data | `move-` |
| 3 | Cut over | `cutover-` |
| 4 | Verify the result | `verify-` |
| 5 | Multi-master readiness | `ready-` |
| 6 | The adoption ladder | `ladder-` |

## Topology

Every rule declares one topology value:

| Value | Meaning |
| --- | --- |
| `any` | The rule holds on a single node and on a multi-master cluster. |
| `single-node-only` | The rule is correct on one node and wrong on a multi-master cluster. The multi-master paragraph gives the replacement. |
| `distributed-caution` | The rule holds on a cluster with an extra condition, which the multi-master paragraph states. |

## How to Use

Read `references/_sections.md` for the rule list, then the rule files
for the task at hand, by prefix:

- Before any move, read every `assess-` rule.
- For a dump and restore, read the `move-restore-` rules and
  `move-large-objects`.
- For a near-zero-downtime move, read `move-logical-replication` and
  every `cutover-` rule.
- After the load, read every `verify-` rule.
- Before adding a second node, read every `ready-` rule and
  `ladder-single-node-first`.
