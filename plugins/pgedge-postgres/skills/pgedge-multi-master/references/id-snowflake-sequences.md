---
title: Generate Keys with pgEdge Snowflake Sequences
consequence: breaks
topology: distributed-caution
---

## Generate Keys with pgEdge Snowflake Sequences

An ordinary sequence counts on each node by itself. Two nodes that both
start at 1 hand out the same keys, and the rows collide when they
replicate. A Snowflake sequence adds the node number to every value, so
each node hands out its own keys.

**Avoid:** an ordinary sequence, written on several nodes

```sql
CREATE TABLE invoices (
    invoice_id bigserial PRIMARY KEY,
    customer   text NOT NULL,
    amount     numeric(12, 2) NOT NULL
);
```

**Use:** the same column, converted to a Snowflake sequence

```sql
-- Needs the snowflake extension and a unique snowflake.node on each node.
CREATE EXTENSION IF NOT EXISTS snowflake;

CREATE TABLE invoices (
    invoice_id bigserial PRIMARY KEY,
    customer   text NOT NULL,
    amount     numeric(12, 2) NOT NULL
);

SELECT snowflake.convert_sequence_to_snowflake(
    pg_get_serial_sequence('invoices', 'invoice_id')::regclass);
```

You cannot create a Snowflake sequence directly. Create a Postgres
sequence (through `CREATE SEQUENCE`, an identity column or a `bigserial`
column), then convert it with `snowflake.convert_sequence_to_snowflake`.
The column then takes its default from `snowflake.nextval`. From
Snowflake 2.4, the function also converts an identity column: it removes
the identity property and sets the same default.

A Snowflake value is a `bigint` made of three parts:

- A timestamp in milliseconds since 2023-01-01.
- The node number, from the `snowflake.node` setting.
- A 12-bit counter, 4096 values per millisecond on each node. When it
  runs out, Snowflake moves the timestamp part one millisecond ahead of the
  clock instead of waiting.

Each node needs its own `snowflake.node` value, from 1 to 1023. Nothing
stops two nodes from sharing a value, and if they do, their keys can
collide. Until `snowflake.node` is set, `snowflake.nextval` raises an
error. To read the parts of a value, call `snowflake.format`:

```sql
SELECT invoice_id, snowflake.format(invoice_id)
FROM invoices
ORDER BY invoice_id DESC
LIMIT 5;
```

Snowflake values rise over time, but they are not gap-free. Do not use
them where a business rule needs consecutive numbers.

For pgEdge Enterprise Postgres, the Control Plane sets `snowflake.node`
for each node from the node's place in the cluster.

**On a multi-master cluster:** use a Snowflake sequence for every key that
more than one node generates. Keep the column `bigint`. Give each node a
different `snowflake.node` value.

Reference: [Snowflake overview](https://github.com/pgEdge/snowflake/blob/main/docs/index.md)
