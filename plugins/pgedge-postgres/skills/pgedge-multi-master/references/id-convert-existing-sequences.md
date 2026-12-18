---
title: Convert Existing Sequences to Snowflake Before Writing on Several Nodes
consequence: breaks
topology: distributed-caution
---

## Convert Existing Sequences to Snowflake Before Writing on Several Nodes

An existing table keeps its ordinary sequence until you convert it, so
each node that writes to the table counts on its own, and the keys
collide. Convert every key sequence before a second node starts to write.

**Avoid:** several nodes write through the old sequence

```sql
-- The default still calls nextval() on the ordinary sequence.
SELECT column_default
FROM information_schema.columns
WHERE table_name = 'orders' AND column_name = 'order_id';
-- nextval('orders_order_id_seq'::regclass)
```

**Use:** the sequence is converted, and the default now calls Snowflake

```sql
SELECT snowflake.convert_sequence_to_snowflake('orders_order_id_seq'::regclass);

SELECT column_default
FROM information_schema.columns
WHERE table_name = 'orders' AND column_name = 'order_id';
-- snowflake.nextval('orders_order_id_seq'::regclass)
```

The conversion changes the sequence and the column default. It does not
change rows that already exist. If the column is not `bigint`, the
function changes the column type to `bigint`, which rewrites the table.

To list the sequences in a database and their types:

```sql
SELECT sequence_schema, sequence_name, data_type
FROM information_schema.sequences
ORDER BY sequence_schema, sequence_name;
```

Some frameworks fetch a block of values at a time by setting a sequence
`INCREMENT`. Within one millisecond, Snowflake adds the increment to
the counter, but it resets the counter to 0 each new millisecond, so
consecutive values are not always one increment apart. Keep the
increment at 4096 or less, the size of the counter:

```sql
ALTER SEQUENCE orders_order_id_seq INCREMENT 50 NO MAXVALUE;
```

**On a multi-master cluster:** convert each key sequence on a table that
more than one node writes. Make sure each node has a unique
`snowflake.node` value before the first insert. Expect the old values and
the new Snowflake values to sit side by side in the column.

Reference: [Converting a sequence](https://github.com/pgEdge/snowflake/blob/main/docs/converting.md)
