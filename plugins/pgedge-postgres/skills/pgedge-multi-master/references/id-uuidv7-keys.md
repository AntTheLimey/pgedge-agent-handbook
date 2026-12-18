---
title: Use UUIDv7 When a Key Must Be Made Outside the Database
consequence: breaks
topology: any
---

## Use UUIDv7 When a Key Must Be Made Outside the Database

Some keys must exist before the row reaches the database, such as a key an
offline client makes. A UUID is unique without a node number. A version 7
UUID holds a timestamp, so keys sort by the time they were made. A random
version 4 UUID has no order.

**Avoid:** an integer key chosen by the client

```sql
CREATE TABLE device_readings (
    reading_id integer PRIMARY KEY,
    device_id  bigint NOT NULL,
    reading    numeric NOT NULL
);
```

**Use:** a version 7 UUID, on Postgres 18 or later

```sql
CREATE TABLE device_readings (
    reading_id uuid PRIMARY KEY DEFAULT uuidv7(),
    device_id  bigint NOT NULL,
    reading    numeric NOT NULL
);
```

`uuidv7()` is in Postgres 18 and later. On an earlier version, have the
client make a version 7 UUID, or use `gen_random_uuid()`, which makes a
random version 4 UUID.

A UUID takes 16 bytes; a Snowflake `bigint` takes 8. Choose a Snowflake
sequence when the database makes the key. Choose a UUID when the client
makes it.

The default runs on the node that takes the insert. The value travels with
the row, so every node stores the same key.

**On a multi-master cluster:** a UUID needs no `snowflake.node` setting.
Treat a UUID key like any other key: keep it the primary key, and keep it
immediate.

Reference: [Postgres UUID functions](https://www.postgresql.org/docs/current/functions-uuid.html)
