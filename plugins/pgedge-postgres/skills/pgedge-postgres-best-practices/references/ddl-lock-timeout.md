---
title: Set lock_timeout Before Schema Changes
consequence: degrades
topology: any
---

## Set lock_timeout Before Schema Changes

Most `ALTER TABLE` forms need an `ACCESS EXCLUSIVE` lock, which blocks every
other use of the table, plain `SELECT` included. Without a limit, the statement
waits as long as any conflicting lock is held, for example by a long query or
an idle open transaction. Set `lock_timeout` so the migration gives up and can
retry.

**Avoid:** no limit on the lock wait

```sql
ALTER TABLE orders ADD COLUMN notes text;
```

**Use:** a short lock limit for this transaction only

```sql
BEGIN;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '30s';
ALTER TABLE orders ADD COLUMN notes text;
COMMIT;
```

A statement that fails with a lock timeout changed nothing. Retry it after a
pause, or first find the blocking session:

```sql
SELECT pid, state, xact_start, left(query, 80) AS query
FROM pg_stat_activity
WHERE pid = ANY (pg_blocking_pids(<blocked-pid>));
```

`lock_timeout` applies to each lock wait separately. Keep `lock_timeout`
smaller than `statement_timeout`, because an equal or shorter statement timeout
always fires first. Use `SET LOCAL` inside a transaction, so the setting ends
with the transaction and does not leak into a pooled connection.

Reference: [Postgres docs: Client Connection Defaults, lock_timeout](https://www.postgresql.org/docs/current/runtime-config-client.html#GUC-LOCK-TIMEOUT)
