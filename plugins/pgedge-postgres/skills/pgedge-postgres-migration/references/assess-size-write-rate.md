---
title: Measure Size and Write Rate to Choose a Method
consequence: degrades
topology: any
---

## Measure Size and Write Rate to Choose a Method

A dump and restore needs writes stopped for the whole dump, restore and
index build. Logical replication copies the data while the source keeps
taking writes, then streams later changes. Database size and write rate
decide which fits the downtime the application can accept.

**Avoid:** estimating size from one table's row count

```sql
SELECT count(*) FROM orders;
```

**Use:** measuring the database, its largest tables and their write activity

```sql
SELECT pg_size_pretty(pg_database_size(current_database()))
       AS database_size;

SELECT s.relid::regclass AS table_name,
       pg_size_pretty(pg_total_relation_size(s.relid)) AS total_size,
       s.n_tup_ins,
       s.n_tup_upd,
       s.n_tup_del
FROM pg_stat_user_tables s
ORDER BY pg_total_relation_size(s.relid) DESC
LIMIT 20;

-- The write counters above count from this moment.
SELECT stats_reset
FROM pg_stat_database
WHERE datname = current_database();
```

Read the counters twice, a known interval apart, to get a write rate.
The totals alone cover an unknown period.

Time a dump and restore of a copy of the database. When that time fits
the downtime window, use dump and restore, the simpler method. See
`move-restore-in-passes`.

When it does not fit, use logical replication. Through Postgres 18, it
needs `wal_level = logical` on the source, and a change to `wal_level`
needs a server restart. On a managed Postgres service, that setting
belongs to the provider's configuration. See `move-logical-replication`.

A table with update or delete activity and no primary key matters for
both methods. Published for logical replication, it blocks updates and
deletes on the source. Under multi-master replication, its updates and
deletes do not reach other nodes. See `move-logical-replication` and
`ready-primary-keys`.

A parallel dump with `pg_dump --jobs` needs the directory format and
opens one more connection than the number of jobs. Before you choose a
job count, check `max_connections` on the source.

Reference: [Postgres: Database Object Management Functions](https://www.postgresql.org/docs/current/functions-admin.html#FUNCTIONS-ADMIN-DBOBJECT)
