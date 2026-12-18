---
title: Generate Primary Keys That Stay Unique Across Nodes
consequence: breaks
topology: single-node-only
---

## Generate Primary Keys That Stay Unique Across Nodes

On a single node, a `bigint` identity column is the standard primary key.
It is compact, ordered and SQL-standard. On a multi-master cluster, each
node keeps its own sequence, so two nodes can hand out the same value for
two different rows.

**Avoid:** a 32-bit key, or `serial`, on a new table

```sql
CREATE TABLE orders (
    id serial PRIMARY KEY,
    customer_id bigint NOT NULL
);
```

`serial` is a 32-bit `integer` and runs out at 2147483647. Identity
columns are the SQL-standard form.

**Use:** single node: a `bigint` identity column

```sql
CREATE TABLE orders (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id bigint NOT NULL
);
```

**Use:** multi-master cluster: a Snowflake sequence

```sql
-- Needs the snowflake extension, and a snowflake.node value
-- that is different on every node.
CREATE EXTENSION IF NOT EXISTS snowflake;

CREATE TABLE orders (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id bigint NOT NULL
);

-- Run the conversion on every node.
SELECT snowflake.convert_sequence_to_snowflake('orders_id_seq'::regclass);
```

**Use:** multi-master cluster on Postgres 18 or later: UUIDv7

```sql
CREATE TABLE orders (
    id uuid PRIMARY KEY DEFAULT uuidv7(),
    customer_id bigint NOT NULL
);
```

Postgres 18 added `uuidv7()`. A version 7 UUID starts with a millisecond
timestamp, so new keys sort near each other in the index. A version 4 UUID
from `gen_random_uuid()` is random, so new keys spread across the whole
index. Prefer `bigint` keys when the application does not need UUIDs,
because a `uuid` takes 16 bytes and a `bigint` takes 8.

**On a multi-master cluster:**

Do not use a plain identity column, `serial` or `bigserial` as the source
of new keys. Spock recommends Snowflake sequences in place of ordinary
sequences. A Snowflake value is a `bigint` built from a millisecond
timestamp, the node number from the `snowflake.node` setting, and a
counter. Each node needs a `snowflake.node` value from 1 to 1023 that no
other node uses. You cannot create a Snowflake sequence directly. Create
the identity or `bigserial` column first, then convert its sequence with
`snowflake.convert_sequence_to_snowflake()`. The conversion changes the
column default to `snowflake.nextval()`. It does not change existing rows.
Run the conversion on every node. Spock does not carry it to the other
nodes: it replicates DDL inside a function only when
`spock.allow_ddl_from_functions` is on, and for an identity column the
conversion also edits the system catalog directly, which no replication
carries. Leave `spock.allow_ddl_from_functions` off, its default, while you
run it. Check the column default on every node after the conversion. A `uuidv7()`
default is a second option on Postgres 18 and later, because random bits
make a collision between nodes very unlikely. For the full treatment, use
the pgedge-multi-master skill.

pgEdge Enterprise Postgres includes the Snowflake extension as a
component.

Reference: [Postgres docs: CREATE TABLE, identity columns](https://www.postgresql.org/docs/current/sql-createtable.html)
