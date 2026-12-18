---
title: Let Patroni and a DCS Decide Which Node Is Primary
consequence: breaks
topology: distributed-caution
---

## Let Patroni and a DCS Decide Which Node Is Primary

Two servers accepting writes after a failover produce diverged
timelines, and the losing side's writes are lost. Patroni holds a leader
lock in a distributed configuration store (DCS) and stops Postgres when
it cannot renew the lock. A watchdog device covers cases where Patroni
cannot act in time, such as a hung Patroni process or a paused host.

**Avoid:** no watchdog, so a hung Patroni process leaves its primary
running

```yaml
# patroni.yml
bootstrap:
  dcs:
    ttl: 30
    loop_wait: 10
    retry_timeout: 10
watchdog:
  mode: off
```

**Use:** the node refuses the leader role unless the watchdog is
active

```yaml
# patroni.yml
bootstrap:
  dcs:
    ttl: 30
    loop_wait: 10
    retry_timeout: 10
    postgresql:
      use_pg_rewind: true
      use_slots: true
watchdog:
  mode: required
  device: /dev/watchdog
  safety_margin: -1
```

The watchdog `mode` takes `off`, `automatic` or `required`. With
`automatic`, Patroni uses the watchdog only when available, so a
missing device goes unnoticed. With `required`, a node whose watchdog
cannot be activated never becomes leader. By default the watchdog fires
5 seconds before the leader key expires. A `safety_margin` of `-1` sets
the watchdog timeout to half of `ttl`, a stronger guarantee that it
fires in time.

`use_pg_rewind` lets a former primary rejoin as a replica without a full
copy. It needs data checksums or `wal_log_hints = on`.

Patroni reads `bootstrap.dcs` only when it first initializes a
cluster. After that, change these values in Patroni's dynamic
configuration, not in `patroni.yml`.

pgEdge Enterprise Postgres packages Patroni and etcd, which Patroni uses
as its DCS.

**On a multi-master cluster:** Run one Patroni scope per Spock node. A
Spock node and its physical standbys share a scope, and each scope
elects its own leader. Never add another Spock node as a member of a
scope, because each Spock node stays an independent primary in the mesh.
One etcd cluster can serve every scope when each scope name is unique.
Give a production etcd cluster an odd number of members, three or five,
so it keeps quorum.
Build each standby from its own Spock node only. A standby carries the
system identifier and Spock catalog rows of the node it copies, so one
promoted in place of a different node breaks the mesh.

Reference: [Patroni watchdog](https://patroni.readthedocs.io/en/latest/watchdog.html)
