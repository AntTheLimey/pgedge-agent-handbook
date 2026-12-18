---
title: Set a Retention Policy That Covers Your Recovery Window
consequence: breaks
topology: any
---

## Set a Retention Policy That Covers Your Recovery Window

pgBackRest expires old backups, and their archived WAL, by the
retention settings. With a count of one full backup, the previous full
backup and its WAL go as soon as a new full backup completes, leaving
one recovery point and no protection against a bad backup.

**Avoid:** one full backup, so a single bad backup leaves no recovery
point

```ini
# pgbackrest.conf
[global]
repo1-path=/var/lib/pgbackrest
repo1-retention-full=1
```

**Use:** keep full backups by age, so the recovery window is
explicit

```ini
# pgbackrest.conf
[global]
repo1-path=/var/lib/pgbackrest
repo1-retention-full-type=time
repo1-retention-full=14
repo1-retention-diff=6
repo1-cipher-type=aes-256-cbc
```

With `repo1-retention-full-type=time`, `repo1-retention-full` counts
days. With the default type, `count`, it counts full backups.
`repo1-retention-diff` sets how many differential backups to keep.
Incremental backups expire with the full or differential backup they
depend on.

By default pgBackRest keeps archived WAL for every unexpired backup.
The `repo1-retention-archive` options can expire WAL sooner, and a
backup without its later WAL restores only to the end of that backup.
Set them only when you accept that loss.

Size the window from how far back you must recover and how long a
problem can go unnoticed. Store at least one repository away from the
database host, because a backup on the same host is lost with it.

Reference: [pgBackRest user guide, retention](https://pgbackrest.org/user-guide.html#retention)
