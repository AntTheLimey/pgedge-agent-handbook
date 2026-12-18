---
title: Set the Server Settings Spock Requires on Every Node
consequence: breaks
topology: distributed-caution
---

## Set the Server Settings Spock Requires on Every Node

Spock decodes changes from WAL, which needs `wal_level = logical`, and
resolves conflicts by commit timestamp, which needs
`track_commit_timestamp = on`. Spock must be loaded at server start.

**Avoid:** server defaults

```ini
# postgresql.conf
wal_level = replica
track_commit_timestamp = off
shared_preload_libraries = ''
```

**Use:** the Spock requirements, set before `CREATE EXTENSION
spock`

```ini
# postgresql.conf on every node and every standby
wal_level = logical
track_commit_timestamp = on
shared_preload_libraries = 'spock'
output_plugin_libraries = 'pgoutput, test_decoding, spock_output'
```

Check a running node:

```sql
SELECT name, setting
FROM pg_settings
WHERE name IN ('wal_level', 'track_commit_timestamp',
               'shared_preload_libraries');

SELECT current_setting('output_plugin_libraries', true);
```

Set `output_plugin_libraries` only when the second query returns a
value. A 2026 Postgres security fix added that parameter, and its
default leaves out `spock_output`. On a build without the fix, the
parameter does not exist, and an unknown parameter in `postgresql.conf`
stops the server from starting.

Changing `wal_level`, `track_commit_timestamp` or
`shared_preload_libraries` needs a restart. When other extensions also
need preloading, such as pgaudit, list them together:
`shared_preload_libraries = 'spock, pgaudit'`.

Spock 6 removed `spock.use_spi`, `spock.batch_inserts` and
`spock.feedback_frequency`; delete them from a configuration carried
over from Spock 5. Spock 6 measures `spock.exception_replay_queue_size`
in megabytes, default 4. A byte count copied from a Spock 5
configuration is far out of range; replace it.

Allow replication connections between nodes in `pg_hba.conf`. Spock's
logical replication connections match ordinary database entries, not
`replication` entries.

**On a multi-master cluster:** Set these on every Spock node and every
physical standby, because a standby needs them when it is promoted.
Under Patroni, put them in the dynamic configuration, so every member
of a scope agrees. A single node needs them only before it joins a
cluster.

Reference: [Spock configuration](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/configuring.md)
