---
title: Route Writes to the Current Primary, Not a Fixed Host
consequence: breaks
topology: distributed-caution
---

## Route Writes to the Current Primary, Not a Fixed Host

A connection string naming one host keeps pointing at the old primary
after a failover, so the application fails or writes to a server that is
no longer primary. Route by role instead, in the client or in a proxy
that asks Patroni which node is leader.

**Avoid:** one fixed host

```text
host=db1.internal port=5432 dbname=orders user=orders_app
```

**Use:** libpq tries each host and keeps the first one that accepts
writes

```text
host=db1.internal,db2.internal,db3.internal port=5432 dbname=orders user=orders_app target_session_attrs=read-write
```

libpq tries the listed hosts in order. With
`target_session_attrs=read-write`, it rejects a server in hot standby
and a server whose `default_transaction_read_only` is on. Use `primary`
instead when only the hot standby check matters. Use `standby` or
`prefer-standby` for read-only traffic.

When a proxy or pooler fronts the servers, give it a health check
against Patroni's REST API. `GET /primary` returns 200 only on the
node that is primary and holds the leader lock. `GET /replica` returns
200 only on a running replica, and `GET /replica?lag=<max-lag>` also
requires the replica to be within that lag.

**On a multi-master cluster:** Each Spock node is its own Patroni scope
with its own leader. Route each node's connections to that scope's
leader, with its own host list or its own health-checked endpoint. Which
Spock node an application writes to is a design decision for the
cluster, not a failover setting.

Reference: [libpq connection strings](https://www.postgresql.org/docs/current/libpq-connect.html)
