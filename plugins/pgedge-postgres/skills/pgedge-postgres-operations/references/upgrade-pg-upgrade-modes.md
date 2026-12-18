---
title: Choose the pg_upgrade Transfer Mode Deliberately and Rebuild Statistics
consequence: breaks
topology: distributed-caution
---

## Choose the pg_upgrade Transfer Mode Deliberately and Rebuild Statistics

`pg_upgrade` moves a data directory to a new major version in place.
Its transfer mode decides whether the old cluster survives, and its
version whether planner statistics come across. Opening the new server
to traffic before checking either risks a failed rollback or poor plans
on every large table.

**Avoid:** the upgrade is treated as done when the server reports the
new version

```sql
SELECT version();
```

**Use:** find tables with no planner statistics and analyze them
before traffic returns

```sql
SELECT t.schemaname, t.relname
FROM pg_stat_user_tables AS t
WHERE NOT EXISTS (
    SELECT 1
    FROM pg_stats AS s
    WHERE s.schemaname = t.schemaname
      AND s.tablename = t.relname
);

SELECT stxnamespace::regnamespace AS schema_name, stxname,
       stxrelid::regclass AS table_name
FROM pg_statistic_ext;

ANALYZE orders;
```

Before Postgres 18, `pg_upgrade` transfers no planner statistics, so
analyze every database. From Postgres 18, it transfers most planner
statistics unless you pass `--no-statistics`. It still does not transfer
extended statistics from `CREATE STATISTICS`, statistics that
extensions add, or the cumulative statistics that trigger autovacuum.
`vacuumdb` with `--analyze-in-stages --missing-stats-only` fills the
gaps quickly, and `vacuumdb` with `--analyze-only` refreshes the rest.

Choose the transfer mode before you start:

| Mode | Old cluster afterward | Condition |
| --- | --- | --- |
| `--copy` (default) | Still usable. | Needs space for a second copy. |
| `--link` | Unsafe to start after the new cluster has started. | Same file system for both data directories. |
| `--clone` | Untouched. | Same file system with reflink support. |
| `--swap` (Postgres 18 and later) | Destroyed when file transfer begins. | Pair it with `--sync-method=fsync`. |

With `--link` or `--swap`, a backup is the only way to undo the
upgrade, so take one first. Run `pg_upgrade --check` with the mode you
will use, and resolve everything it reports. Install the new version's
library for every extension in the old cluster before you run it.
`pg_upgrade` copies the extension definitions, so do not run
`CREATE EXTENSION`. It does not copy `postgresql.conf`,
`postgresql.auto.conf` or `pg_hba.conf`; port each setting by hand,
because parameters are renamed or removed between major versions.

A physical standby cannot keep streaming after its primary changes major
version. Rebuild it from the upgraded primary. In link mode, the
pg_upgrade documentation also describes updating a standby with rsync.

**On a multi-master cluster:** `pg_upgrade` does not carry Spock's
replication origins. Record each subscription's origin position before
the upgrade and restore it afterward, as the rule on rolling Spock
upgrades describes.

Reference: [Postgres 18 pg_upgrade](https://www.postgresql.org/docs/18/pgupgrade.html)
