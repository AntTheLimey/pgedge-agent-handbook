---
title: Stop Writes and Wait for Replication Before a Breaking Schema Change
consequence: breaks
topology: distributed-caution
---

## Stop Writes and Wait for Replication Before a Breaking Schema Change

Spock cannot pause the cluster and drain its queues for you, so some
changes are still in flight when you change a table. If the new table
shape cannot take them, replication stops on the node that receives them.
On a multi-master cluster, `spock.replicate_ddl` alone is not enough:
other nodes keep writing rows in the old shape after the change commits.

A breaking change is one that a row in the old shape cannot pass, such as
dropping or renaming a column, making a column `NOT NULL`, or narrowing a
type.

**Avoid:** a column dropped while every node still writes to it

```sql
ALTER TABLE orders DROP COLUMN legacy_status;
```

**Use:** stop writes, wait until each node has caught up, then change

```sql
-- 1. Stop application writes to orders on every node.

-- 2. On each node, mark the current point in its change stream.
SELECT spock.sync_event();
-- Returns an LSN, for example 0/1A2B3C4D.

-- 3. On every other node, wait until it has applied that point.
CALL spock.wait_for_sync_event(NULL, 'n1', '0/1A2B3C4D'::pg_lsn, 600);
-- Go on only when it returns result = t. f means the timeout passed.

-- 4. With every node caught up, make the change once.
ALTER TABLE orders DROP COLUMN legacy_status;
```

Repeat steps 2 and 3 for each node that took writes. The last argument of
`spock.wait_for_sync_event` is a timeout in seconds; `0` waits with no
limit. It raises an error when no subscription from that origin exists
on the node.

You can often avoid the pause with a change in steps:

1. Add the new column as nullable, and deploy code that writes both.
2. Fill the new column for old rows.
3. Deploy code that no longer uses the old column.
4. Drop the old column once nothing writes to it.

Steps 1 to 3 are safe for rows still in flight. Before step 4, run the
sync event and wait above, so no node still has queued changes that
carry the old column.

**On a multi-master cluster:** before a breaking schema change, stop
writes on all nodes and confirm that every node has applied every other
node's changes. Prefer a change in steps, which needs no pause in
writes, only the wait before the final drop.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
