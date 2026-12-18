---
title: Compare Exact Row Counts
consequence: breaks
topology: any
---

## Compare Exact Row Counts

A `pg_restore` that exits with status 1 still keeps every row that did
not fail, so most tables look complete while one can be empty. Planner
estimates miss this, because they can be stale or zero right after a
load.

**Avoid:** reading planner estimates as row counts

```sql
SELECT relname, reltuples::bigint AS estimated_rows
FROM pg_class
WHERE relnamespace = 'public'::regnamespace
  AND relkind IN ('r', 'p')
ORDER BY relname;
```

**Use:** counting every table exactly, on the source and on the target

```sql
SELECT c.oid::regclass AS table_name,
       (xpath('/row/n/text()',
              query_to_xml(format('SELECT count(*) AS n FROM %s',
                                  c.oid::regclass),
                           false, true, '')))[1]::text::bigint
           AS row_count
FROM pg_class c
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname NOT IN ('pg_catalog', 'information_schema')
  AND n.nspname NOT LIKE 'pg_toast%'
  AND c.relkind IN ('r', 'p')
ORDER BY 1;
```

Run the same query on both sides and compare the output line by line.
Treat any difference as a failed load until you explain it.

Each count scans its whole table. On a large database, run the query
outside peak hours, or count the largest tables one at a time.

For a dump and restore, compare counts after the `data` pass and before
the `post-data` pass. For a logical replication move, compare after
writes stop on the source and the subscription has caught up. See
`cutover-freeze-writes`.

Counts prove that rows arrived, not that their contents match. For
critical tables, also compare an aggregate over the content, such as a
sum of a numeric column or a hash of an ordered key list.

Reference: [Postgres: pg_restore](https://www.postgresql.org/docs/current/app-pgrestore.html)
