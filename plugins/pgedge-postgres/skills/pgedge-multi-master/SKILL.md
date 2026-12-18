---
name: pgedge-multi-master
description: Use when you design schemas or application code for, or run, a pgEdge Distributed Postgres cluster with Spock multi-master (active-active) replication and multi-region writes. Covers primary key and replica identity rules, one unique constraint, deferrable constraints, foreign keys during apply, pgEdge Snowflake sequences, replication conflicts and conflict resolution (last_update_wins, track_commit_timestamp), delta-apply columns for counters and balances, write locality, DDL replication (AutoDDL, spock.replicate_ddl), TRUNCATE CASCADE, unlogged tables, large objects with LOLOR, NOTIFY and advisory locks, triggers and session_replication_role, replication sets, replication lag, the spock.exception_log, and ACE consistency checks. Not for general schema and query rules (use `pgedge-postgres-best-practices`), moving an existing database (use `pgedge-postgres-migration`), or HA, backups and upgrades (use `pgedge-postgres-operations`).
license: PostgreSQL
metadata:
  author: pgEdge
---

# pgEdge Multi-Master

Schema and application design for a pgEdge Distributed Postgres cluster,
where Spock replicates writes made on every node to every other node.

## When to Apply

- You create or change a table that a Spock cluster replicates.
- You choose how a table generates its keys.
- You write code that updates the same rows from more than one node.
- You plan a schema change on a running cluster.
- You read a replication error, a conflict record or a lag figure.

## Rule Categories

| Priority | Category | Prefix |
| --- | --- | --- |
| 1 | Schema requirements | `schema-` |
| 2 | Key generation | `id-` |
| 3 | Conflicts | `conflict-` |
| 4 | DDL replication | `ddl-` |
| 5 | Node-local data | `data-` |
| 6 | Replication topology | `topo-` |
| 7 | Monitoring | `monitor-` |

## Topology

Every rule declares one topology value:

| Value | Meaning |
| --- | --- |
| `any` | The rule holds on a single node and on a multi-master cluster. |
| `single-node-only` | The rule is correct on one node and wrong on a multi-master cluster. The multi-master paragraph gives the replacement. |
| `distributed-caution` | The rule holds on a cluster with an extra condition, which the multi-master paragraph states. |

## How to Use

Read `references/_sections.md` for the rule list, then the rule files
whose prefix matches your task. For a new table, read every
`schema-` and `id-` rule. For a schema change on a running cluster, read
every `ddl-` rule.

Facts for nearly every task:

- Spock replicates `UPDATE` and `DELETE` only for a table with a primary
  key or a replica identity index.
- Conflict resolution keeps the row with the newest commit timestamp, and
  it needs `track_commit_timestamp = on` on every node.
