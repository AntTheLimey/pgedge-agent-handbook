---
title: Compare Major Versions Before You Move
consequence: breaks
topology: distributed-caution
---

## Compare Major Versions Before You Move

A move to an older Postgres major version is a downgrade: a dump from a
newer server can need hand edits to load into an older one. Catalog
layouts also differ between major versions.

**Avoid:** choosing a target that runs an older major version

```sql
-- On the source
SHOW server_version;   -- 18.4
-- On the target
SHOW server_version;   -- 17.11
```

**Use:** reading the major version on both sides and moving forward or across

```sql
-- Run on the source and on the target. The target must be equal or higher.
SELECT current_setting('server_version_num')::integer / 10000
       AS major_version;
```

Use a `pg_dump` whose major version is at least the source's; `pg_dump`
refuses to dump a newer server. A dump generally loads into a newer
server.

When the versions differ, plan the schema compare for it: Postgres 18
stores `NOT NULL` as `pg_constraint` rows, earlier versions do not. See
`verify-schema-objects`.

**On a multi-master cluster:** Spock 6 supports Postgres 15 through 19;
every node needs one of those major versions. Spock copies the initial
schema to a new node only when the new node runs the same major version
as its source node, or a newer one. Spock can replicate across major
versions, but long-term mixed-version replication is not a design
target. When the move is complete, run every node on the same major
version.

Reference: [Postgres: pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html)
