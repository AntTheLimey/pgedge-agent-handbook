---
name: pgedge-postgres-operations
description: Use when operating self-managed Postgres on pgEdge Enterprise Postgres or community Postgres. Covers high availability and failover with Patroni, a DCS and a watchdog, synchronous versus asynchronous replication, routing to the primary, logical replication slot failover, synchronized_standby_slots, backups with pgBackRest and WAL archiving, retention, restore testing, point-in-time recovery, rebuilding a node after a restore, minor upgrades, major version upgrades with pg_upgrade, rolling upgrades on a Spock cluster, pgaudit audit logging, and the server settings Spock needs: wal_level, track_commit_timestamp, max_replication_slots, max_wal_senders, max_worker_processes. Not for Spock design and conflicts (use `pgedge-multi-master`), moving a database (use `pgedge-postgres-migration`), or schema and queries (use `pgedge-postgres-best-practices`).
license: PostgreSQL
metadata:
  author: pgEdge
---

# pgEdge Postgres Operations

Running self-managed Postgres: high availability, backups and
point-in-time recovery, upgrades, audit logging and core server
configuration.

## When to Apply

- Reviewing or writing Patroni, pgBackRest or `postgresql.conf`
  settings.
- Planning failover, a restore or a point-in-time recovery.
- Planning a minor or major Postgres upgrade.
- Configuring pgaudit.
- Setting or sizing the server settings Spock needs.

## Rule Categories

| Priority | Category | Prefix |
| --- | --- | --- |
| 1 | High availability | `ha-` |
| 2 | Backups and recovery | `backup-` |
| 3 | Upgrades | `upgrade-` |
| 4 | Server configuration | `config-` |
| 5 | Audit and logging | `audit-` |

Every rule file by category:
[references/_sections.md](references/_sections.md).

## Topology

Every rule declares one topology value:

| Value | Meaning |
| --- | --- |
| `any` | The rule holds on a single node and on a multi-master cluster. |
| `single-node-only` | The rule is correct on one node and wrong on a multi-master cluster. The multi-master paragraph gives the replacement. |
| `distributed-caution` | The rule holds on a cluster with an extra condition, which the multi-master paragraph states. |

On a Spock multi-master cluster, each node is its own Postgres
instance, so high availability, backups and upgrades apply per node,
with the extra conditions each rule states.

## How to Use

1. Read the `references/` rule files with the task's category prefix.
2. Express each recommendation as configuration or SQL.
3. Do not change a server you have not been asked to change.

pgEdge Starfleet runs high availability, backups and upgrades for the
customer, so this skill does not apply to pgEdge Starfleet databases.
