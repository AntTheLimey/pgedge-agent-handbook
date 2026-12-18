---
title: Send One-Off Schema Changes with spock.replicate_ddl
consequence: breaks
topology: distributed-caution
---

## Send One-Off Schema Changes with spock.replicate_ddl

When automatic DDL replication is off, a schema change made on one node
stays there. Running the same statement by hand on each node does not
line up with the data: rows sent before the change can reach a node after
it, or the other way round. `spock.replicate_ddl` runs the statement on
the local node and queues it in the change stream of the replication
sets you name, `ddl_sql` by default. Each node that subscribes to those
sets runs it at the same point.

**Avoid:** the same DDL run by hand on each node

```sql
-- Run on node 1, then on node 2, then on node 3.
ALTER TABLE shipments ADD COLUMN carrier_code text;
```

**Use:** one call, queued for every node

```sql
SELECT spock.replicate_ddl(
    'ALTER TABLE public.shipments ADD COLUMN carrier_code text');
```

The function also takes an array of statements, a list of replication
sets, a `search_path` and a role:

```sql
SELECT spock.replicate_ddl(
    ARRAY[
        'ALTER TABLE public.shipments ADD COLUMN carrier_code text',
        'CREATE INDEX shipments_carrier_code_idx ON public.shipments (carrier_code)'
    ],
    ARRAY['ddl_sql']);
```

By default, the statement goes through the `ddl_sql` replication set. The
`search_path` defaults to the caller's current `search_path`, and every
node runs the statement with that path. Write schema-qualified names
anyway, so the statement does not depend on the session.

`spock.replicate_ddl` accepts only DDL statements. It runs the statement
inside a function call, so `CREATE INDEX CONCURRENTLY` and other
`CONCURRENTLY` commands fail. Run those on each node.

The function queues the statement in order with data changes. It does not
stop other nodes from writing rows in the old shape meanwhile. For a
change that old rows cannot survive, read
`ddl-stop-writes-before-breaking-changes.md`.

**On a multi-master cluster:** use `spock.replicate_ddl` for every manual
schema change when automatic DDL replication is off. Do not run the same
DDL by hand on each node.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
