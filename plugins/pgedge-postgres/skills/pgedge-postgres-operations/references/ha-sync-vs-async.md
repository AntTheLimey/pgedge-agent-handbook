---
title: Choose Synchronous Replication When Committed Writes Must Survive Failover
consequence: breaks
topology: any
---

## Choose Synchronous Replication When Committed Writes Must Survive Failover

Patroni defaults to asynchronous replication, so a failover can lose
transactions the primary already reported as committed.
`maximum_lag_on_failover` limits how far behind a promoted standby may
be, but does not remove the loss.

**Avoid:** asynchronous replication for a workload that cannot lose a
committed write

```yaml
# Patroni dynamic configuration
synchronous_mode: false
maximum_lag_on_failover: 1048576
```

**Use:** Patroni promotes only a standby that holds every committed
transaction

```yaml
# Patroni dynamic configuration
synchronous_mode: true
synchronous_node_count: 1
maximum_lag_on_failover: 1048576
```

With asynchronous replication, the worst-case loss on failover is the
lag allowed by `maximum_lag_on_failover` plus the writes from the last
`ttl` seconds.

With `synchronous_mode: true`, Patroni promotes a standby only when
certain it has every transaction that may have been reported as
committed. A node that is neither the leader nor the current
synchronous standby does not promote itself. When no synchronous standby
is available, the primary keeps accepting writes without the replication
guarantee.

Add `synchronous_mode_strict: true` only when a write without a
synchronous copy is worse than no write. Strict mode never turns
synchronous replication off, so every write blocks until a synchronous
standby is back.

Synchronous replication adds a network round trip to every commit. A
single transaction can opt out with `SET LOCAL synchronous_commit =
local` when its data can be lost.

```sql
BEGIN;
SET LOCAL synchronous_commit = local;
INSERT INTO page_views (page_id, viewed_at) VALUES (42, now());
COMMIT;
```

Reference: [Patroni replication modes](https://patroni.readthedocs.io/en/latest/replication_modes.html)
