---
title: Match Encoding and Collation
consequence: breaks
topology: distributed-caution
---

## Match Encoding and Collation

Encoding decides which characters the target accepts. Locale provider
and collation decide text sort order, which drives `ORDER BY`, range
comparisons and every B-tree index on text. Comparing encoding alone
misses a provider or locale change.

**Avoid:** comparing the encoding only

```sql
SELECT pg_encoding_to_char(encoding) AS encoding
FROM pg_database
WHERE datname = current_database();
```

**Use:** comparing encoding, provider, locale and collation version

```sql
-- Postgres 17 and later. Run on the source and on the target.
SELECT pg_encoding_to_char(encoding) AS encoding,
       datlocprovider,          -- b = builtin, c = libc, i = ICU
       datcollate,
       datctype,
       datlocale,
       datcollversion
FROM pg_database
WHERE datname = current_database();
```

Before Postgres 17, `datlocale` does not exist; Postgres 15 and 16 hold
the ICU locale in `daticulocale`. Before Postgres 15, `datlocprovider`
does not exist either.

Create the target database with the same encoding, provider and locale
as the source. When they must differ, test every query that sorts or
compares text before cutover.

A dump and restore rebuilds every index under the target's collation
library. A data-file copy, or an operating system upgrade under a
running server, keeps the old index order. Existing indexes can return
wrong results when the collation library's version changes under them.
When a database's data files moved or its operating system changed, run
this check:

```sql
SELECT pg_describe_object(d.refclassid, d.refobjid, d.refobjsubid)
           AS collation_name,
       pg_describe_object(d.classid, d.objid, d.objsubid)
           AS dependent_object
FROM pg_depend d
JOIN pg_collation c
  ON d.refclassid = 'pg_collation'::regclass
 AND d.refobjid = c.oid
WHERE c.collversion <> pg_collation_actual_version(c.oid)
ORDER BY 1, 2;
```

Rebuild each dependent index with `REINDEX` first. Then run `ALTER
COLLATION ... REFRESH VERSION`, or `ALTER DATABASE ... REFRESH COLLATION
VERSION` for the database default. The refresh only records the new
version; it does not check that the indexes were rebuilt.

With the GNU C library, Postgres uses the C library's version as the
collation version. A distribution can change collation data without
changing that version.

**On a multi-master cluster:** Spock does not replicate between
databases with different encodings. The subscription is created without
an error and then stays `down`. Every node needs the same encoding.
UTF-8 is the usual choice.

Reference: [Postgres: pg_database](https://www.postgresql.org/docs/current/catalog-pg-database.html)
