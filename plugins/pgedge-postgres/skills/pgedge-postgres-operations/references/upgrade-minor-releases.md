---
title: Apply Minor Releases Promptly and Keep Nodes on the Same Minor
consequence: breaks
topology: distributed-caution
---

## Apply Minor Releases Promptly and Keep Nodes on the Same Minor

A minor release never changes the storage format: replace the binaries
and restart, and the data directory stays as it is. Minor releases carry
security and bug fixes, so falling behind leaves known defects in place
for no saving.

**Avoid:** nodes left on different minor releases

```sql
-- n1 returns 17.4, n2 returns 17.9
SELECT current_setting('server_version');
```

**Use:** every node reports the same, current minor release

```sql
SELECT current_setting('server_version_num')::int AS version_num;
```

Read the release notes for every minor release you skip, because a
release note can name an action to take after the upgrade.

**On a multi-master cluster:** Plan a coordinated upgrade, so every
Spock node reaches the same minor release. A 2026 Postgres security fix,
CVE-2026-6471, added `output_plugin_libraries`. A library cannot act as
a logical decoding output plugin unless that parameter lists it, and the
default does not list `spock_output`. The check runs each time decoding
starts, so an established cluster stops replicating after a minor
upgrade carrying the fix. The first releases with the parameter are
15.19, 16.15, 17.11 and 18.6, and Postgres 19 has it from the start.
Before you upgrade, check each node:

```sql
SELECT current_setting('output_plugin_libraries', true);
```

A null result means the parameter does not exist on this build, and
setting it stops the server from starting. On a build that has it, keep
the core defaults and add `spock_output`, on every node and every
standby:

```ini
output_plugin_libraries = 'pgoutput, test_decoding, spock_output'
```

Reference: [Postgres upgrading a cluster](https://www.postgresql.org/docs/current/upgrading.html)
