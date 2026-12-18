---
title: Keep One Unique Constraint on Tables Written on Several Nodes
consequence: breaks
topology: distributed-caution
---

## Keep One Unique Constraint on Tables Written on Several Nodes

By default, Spock resolves an `INSERT` conflict through one index, the
primary key or the replica identity; a second unique constraint is not
part of that check. Two nodes can each insert a row that passes the key but breaks the
second constraint. When the rows meet, the apply fails with a duplicate
key error, and `spock.exception_behaviour` decides what happens.

**Avoid:** a key and a second unique constraint, written on every node

```sql
CREATE TABLE app_users (
    user_id bigint NOT NULL,
    email   text NOT NULL,
    PRIMARY KEY (user_id),
    UNIQUE (email)
);
```

**Use:** one unique constraint, which is also the key

```sql
CREATE TABLE app_users (
    email     text NOT NULL,
    user_id   bigint NOT NULL,
    PRIMARY KEY (email)
);

-- A plain index still serves lookups by user_id.
CREATE INDEX app_users_user_id_idx ON app_users (user_id);
```

An `UPDATE` that breaks a secondary unique index on the receiving node
also fails. Spock logs it as an `update_exists` conflict, which it cannot
resolve.

When the second constraint is part of your data model, keep it, and send
all writes that could collide on it to one node, routed as in
`conflict-write-locality.md`.

You may keep extra unique constraints on a node that receives writes from
one upstream node and nowhere else: a node's constraints must not be
stricter than those on the node it receives from.

The experimental setting `spock.check_all_uc_indexes` defaults to `off`.
When it is `on`, Spock also searches every other valid,
immediate unique index during an `INSERT`, after the key, partial indexes
included. Spock then resolves only the first conflict it finds. The setting does
not change `UPDATE` handling. Know these
limits before you turn it on:

- Spock skips deferrable unique constraints.
- A row with `NULL` in a key column never matches, unless the index is
  `NULLS NOT DISTINCT`.
- Resolving a unique constraint can change the primary key value.
- Spock does not check child tables, so a changed key can orphan rows
  that reference it.

**On a multi-master cluster:** design each table with one unique
constraint when more than one node writes to it. Treat
`spock.check_all_uc_indexes` as experimental, and do not rely on it to
make a second constraint safe.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
