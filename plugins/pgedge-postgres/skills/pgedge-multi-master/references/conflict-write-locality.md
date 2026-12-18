---
title: Write Each Row on One Node, Its Home Region
consequence: breaks
topology: distributed-caution
---

## Write Each Row on One Node, Its Home Region

Conflict resolution repairs a clash after it happens; it does not stop
it. Give each row one home node and send every write for that row there,
so two nodes never race on it. Reads can go to any node.

**Avoid:** any node takes any write

```sql
CREATE TABLE carts (
    cart_id    bigint PRIMARY KEY,
    user_id    bigint NOT NULL,
    item_count integer NOT NULL
);

-- The load balancer sends this to any node, so two nodes can update
-- the same cart at the same time.
UPDATE carts SET item_count = item_count + 1 WHERE cart_id = 55;
```

**Use:** each row records its home region, and the application routes on it

```sql
CREATE TABLE carts (
    cart_id     bigint PRIMARY KEY,
    user_id     bigint NOT NULL,
    home_region text NOT NULL,
    item_count  integer NOT NULL
);

-- The application looks up home_region and sends the write to a node
-- in that region.
SELECT home_region FROM carts WHERE cart_id = 55;
```

Common ways to pick a home:

- The region where the user signed up.
- The region that owns a tenant, for a multi-tenant table.
- One node for a small, shared table, such as a settings table.

A constraint that checks many rows at once, such as an exclusion
constraint that stops two bookings for one room overlapping, is checked
only against the rows a node has when it accepts a write. Two nodes can
each accept a booking that overlaps the other. Conflict resolution works
through the key, so it does not settle this clash: when the other node's
row arrives, the apply raises an error, and `spock.exception_behaviour`
decides what happens. Send all writes that such a constraint compares to
one node:

```sql
CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE room_bookings (
    booking_id bigint PRIMARY KEY,
    room_id    bigint NOT NULL,
    stay       tstzrange NOT NULL,
    EXCLUDE USING gist (room_id WITH =, stay WITH &&)
);
-- Route every booking for one room to that room's home node.
```

The same applies to a check that counts rows, such as a stock level,
and, unless `spock.check_all_uc_indexes` is on, to a unique constraint
that is not the key.

**On a multi-master cluster:** give each row a home node and route writes
to it. Use conflict resolution as a safety net for rare races, such as a
failover, not as the normal path.

Reference: [Spock conflict types](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflict_types.md)
