---
title: Analyze Tables and Check Indexes After the Load
consequence: degrades
topology: any
---

## Analyze Tables and Check Indexes After the Load

A freshly loaded table has no planner statistics until `ANALYZE` runs,
so the planner works from defaults. On Postgres 18, `pg_dump` leaves
statistics out by default. Even `pg_dump --statistics` does not carry
extended statistics or extension statistics. An index that failed to
build can also exist in an invalid state that queries cannot use.

**Avoid:** sending traffic to tables that have never been analyzed

```sql
SELECT relname, last_analyze, last_autoanalyze
FROM pg_stat_user_tables
WHERE last_analyze IS NULL
  AND last_autoanalyze IS NULL;
-- Every loaded table is listed, and the application is already live.
```

**Use:** analyzing the database, then checking for invalid indexes

```sql
ANALYZE;

SELECT i.indexrelid::regclass AS index_name,
       i.indrelid::regclass   AS table_name
FROM pg_index i
JOIN pg_class c ON c.oid = i.indrelid
WHERE NOT i.indisvalid
  AND c.relnamespace NOT IN ('pg_catalog'::regnamespace,
                             'information_schema'::regnamespace);
```

Run `ANALYZE` as a role that may analyze every table, such as each
table's owner. It skips tables the role cannot analyze, with a warning.

Rebuild each invalid index with `REINDEX INDEX CONCURRENTLY`, or drop it
and create it again.

Compare the number of valid indexes per table with the source, counting
only valid indexes there too.

On pgEdge Starfleet Managed, `admin` can run `ANALYZE` on any table on
Postgres 17 and 18. On Postgres 16, `admin` can analyze only the tables
that `app` owns.

Reference: [Postgres: ANALYZE](https://www.postgresql.org/docs/current/sql-analyze.html)
