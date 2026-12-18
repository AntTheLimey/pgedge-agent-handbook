---
title: Archive WAL Continuously With pgBackRest
consequence: breaks
topology: distributed-caution
---

## Archive WAL Continuously With pgBackRest

A logical dump restores only to the moment it started. Point-in-time
recovery needs a physical base backup plus unbroken archived WAL from
the start of that backup; a `pg_dump` or `pg_dumpall` file cannot serve
as that base backup.

**Avoid:** no WAL archive, so a nightly dump is the only recovery
point

```ini
# postgresql.conf
archive_mode = off
```

**Use:** pgBackRest receives every completed WAL segment

```ini
# postgresql.conf
wal_level = replica
archive_mode = on
archive_command = 'pgbackrest --stanza=orders archive-push %p'
```

```ini
# pgbackrest.conf
[global]
repo1-path=/var/lib/pgbackrest
repo1-retention-full=2
repo1-cipher-type=aes-256-cbc
start-fast=y

[orders]
pg1-path=/var/lib/pgsql/18/data
```

`wal_level` must be `replica` or higher; a Spock node's `logical`
includes everything `replica` logs. Changing `archive_mode` needs a
restart. pgBackRest's `check` command confirms the stanza and
`archive_command` work together. Set the repository passphrase in
`repo1-cipher-pass` to encrypt the repository on the client side.

Watch the archiver. When archiving fails, `pg_wal` keeps growing. If
its file system fills, Postgres shuts down with a PANIC and stays down
until space is freed.

```sql
SELECT archived_count, last_archived_wal, last_archived_time,
       failed_count, last_failed_wal, last_failed_time
FROM pg_stat_archiver;
```

A `last_failed_time` later than `last_archived_time` means archiving is
failing now.

WAL does not cover `postgresql.conf`, `pg_hba.conf` or `pg_ident.conf`;
keep copies with the backups.

pgEdge Enterprise Postgres packages pgBackRest.

**On a multi-master cluster:** Each Spock node is its own database
system, so give each node its own stanza and archive, shared by that
node's Patroni members. A backup of one node restores that node's data
and Spock identity, not the cluster. Before you restore a node, read the
rule on rebuilding a node.

Reference: [pgBackRest user guide](https://pgbackrest.org/user-guide.html)
