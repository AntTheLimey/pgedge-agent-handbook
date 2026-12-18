---
title: Read spock.exception_log and Know What exception_behaviour Does
consequence: hygiene
topology: distributed-caution
---

## Read spock.exception_log and Know What exception_behaviour Does

When the apply worker hits an error, `spock.exception_behaviour` decides
what happens. With the default, Spock discards the whole failed
transaction and moves on: replication keeps running, but that node now
lacks the change, recorded in `spock.exception_log`. Connection errors
are not handled this way; the worker restarts and tries again.

**Avoid:** checking only that replication is running

```sql
SELECT subscription_name, status FROM spock.sub_show_status();
-- replicating
-- Discarded transactions do not show here.
```

**Use:** reading the exception log as well

```sql
SELECT retry_errored_at,
       table_schema,
       table_name,
       operation,
       error_message,
       remote_new_tup
FROM spock.exception_log
ORDER BY retry_errored_at DESC
LIMIT 20;
```

The three values of `spock.exception_behaviour`:

| Value | What happens on an apply error |
| --- | --- |
| `transdiscard` (default) | Discards the whole transaction |
| `discard` | Discards only the failed row change and commits the rest |
| `sub_disable` | Disables the subscription and keeps later changes queued in the WAL |

With `sub_disable`, nothing applies until someone fixes the cause and
enables the subscription again, and the queued WAL grows meanwhile. Its
rows in `spock.exception_log` stay after the transaction applies. To
skip the failing transaction, pass its finish LSN to
`spock.sub_alter_skiplsn`. Spock skips only a transaction whose finish
LSN matches exactly, and never replays the skipped changes.

`spock.exception_logging` decides what goes into the table:

- `all` (default) records every operation in a transaction that had an
  error.
- `discard` records only the operations that were discarded.
- `none` records nothing.

Do not set `spock.exception_logging` to `none` on a cluster you need to
repair.

Common causes of exception log rows:

- An `UPDATE` arrived for a row that another node had deleted.
- A table differs between nodes after a schema change.
- A second unique constraint rejected a row.

**On a multi-master cluster:** check `spock.exception_log` on every node,
not only the subscription status. Treat the rows as leads, not as a list
of missing changes. With `transdiscard`, every logged operation was
discarded. With `discard` and `exception_logging = all`, the table also
holds operations that succeeded and committed. Compare the nodes to find
what actually differs, repair it, then compare again.

Reference: [Spock configuration](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/configuring.md)
