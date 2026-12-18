---
title: Freeze Writes and Keep the Source for Rollback
consequence: breaks
topology: any
---

## Freeze Writes and Keep the Source for Rollback

A write that reaches the source after the last synchronization never
reaches the target. Switching connection strings while the source still
accepts writes loses those writes from the new database.

**Avoid:** switching connection strings while the source still takes writes

```sql
-- On the target: the application already writes here.
-- On the source: sessions still open from the old deployment keep writing.
SELECT count(*) FROM pg_stat_activity
WHERE datname = 'shop' AND state = 'active';   -- 14
```

**Use:** making the source read-only, letting replication catch up, then switching

```sql
-- 1. On the source: new transactions default to read-only.
ALTER DATABASE shop SET default_transaction_read_only = on;

-- 2. On the source: end the sessions that started before the change.
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE datname = 'shop'
  AND pid <> pg_backend_pid()
  AND backend_type = 'client backend';

-- 3. On the source, for a logical replication move: wait until the
--    subscription's slot has confirmed everything written so far.
SELECT slot_name,
       pg_current_wal_lsn() AS source_lsn,
       confirmed_flush_lsn
FROM pg_replication_slots
WHERE slot_type = 'logical';
```

Then follow this order:

1. Set the sequences on the target. See `cutover-sync-sequences`.
2. Compare exact row counts. See `verify-exact-row-counts`.
3. Switch the application's connection strings to the target.
4. Drop the migration subscription on the target.

`default_transaction_read_only` is a default, not a lock; a session can
still start a read-write transaction. For a hard stop, also stop the
application or revoke its write privileges on the source.

Keep the source read-only and running until the target has served real
traffic for an agreed period. Before the target takes writes, a rollback
is a connection string change. After it takes writes, a rollback needs
those writes carried back, so agree the rollback window before cutover.

Reference: [Postgres: Client Connection Defaults](https://www.postgresql.org/docs/current/runtime-config-client.html)
