---
title: Turn On track_commit_timestamp on Every Node
consequence: breaks
topology: distributed-caution
---

## Turn On track_commit_timestamp on Every Node

Spock resolves a conflict by comparing commit timestamps, with
`last_update_wins` (set by `spock.conflict_resolution`), the only method
current Spock releases support. Postgres records commit timestamps only
when `track_commit_timestamp` is `on`.

Without commit timestamps, Spock cannot tell where a local row came from
and treats every local row as if it came from the remote node. A remote
`UPDATE` then overwrites a local change, with no conflict reported.

**Avoid:** commit timestamps off

```ini
track_commit_timestamp = off
```

**Use:** commit timestamps on, with the only supported method

```ini
track_commit_timestamp = on
spock.conflict_resolution = 'last_update_wins'
```

`track_commit_timestamp` takes effect only after a server restart. Spock
rejects `last_update_wins` while `track_commit_timestamp` is `off`.

To read the current values:

```sql
SELECT name, setting
FROM pg_settings
WHERE name IN ('track_commit_timestamp', 'spock.conflict_resolution');
```

Freezing a row does not hide its commit timestamp, because Spock reads
the original transaction ID. Postgres keeps commit timestamps for a
limited time, though. When an old row's timestamp is gone, Spock treats
its time as zero, and the remote change wins. The same happens for a row
frozen before Postgres 9.4 and carried forward by `pg_upgrade`.

**On a multi-master cluster:** every node needs `track_commit_timestamp =
on`. Name the setting and its value when you describe a cluster. Do not
change a server's settings unless you were asked to.

Reference: [Spock conflicts](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflicts.md)
