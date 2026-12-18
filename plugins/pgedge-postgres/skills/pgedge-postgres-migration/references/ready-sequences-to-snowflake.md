---
title: Convert Key Sequences to Snowflake
consequence: breaks
topology: distributed-caution
---

## Convert Key Sequences to Snowflake

An ordinary sequence counts independently on each node, so two nodes
hand out the same values and their inserts collide. Snowflake sequences
build each value from a timestamp, a counter and a node number, so
values stay unique across nodes. Each Snowflake value is a 64-bit
integer, so the key column must be `bigint`.

**Avoid:** an `integer` key backed by an ordinary sequence

```sql
CREATE TABLE support_tickets (
    ticket_id serial PRIMARY KEY,
    subject   text NOT NULL
);
```

**Use:** finding sequence-backed keys, widening them, then converting the sequence

```sql
-- Primary key columns backed by a sequence or an identity
SELECT c.oid::regclass AS table_name,
       a.attname AS column_name,
       format_type(a.atttypid, a.atttypmod) AS column_type,
       pg_get_serial_sequence(c.oid::regclass::text, a.attname)
           AS sequence_name
FROM pg_constraint con
JOIN pg_class c ON c.oid = con.conrelid
JOIN pg_attribute a ON a.attrelid = c.oid AND a.attnum = ANY (con.conkey)
WHERE con.contype = 'p'
  AND c.relkind = 'r'
  AND (pg_get_serial_sequence(c.oid::regclass::text, a.attname) IS NOT NULL
       OR a.attidentity <> '')
ORDER BY 1, 2;

-- Needs the snowflake extension
CREATE EXTENSION IF NOT EXISTS snowflake;

ALTER TABLE support_tickets ALTER COLUMN ticket_id TYPE bigint;
ALTER SEQUENCE support_tickets_ticket_id_seq AS bigint;

SELECT snowflake.convert_sequence_to_snowflake(
    'support_tickets_ticket_id_seq'::regclass);
```

The conversion changes the sequence and the column default. It also
widens an `integer` column to `bigint`, and the foreign key columns that
reference it. Existing rows keep their values, and new rows get
Snowflake values.

Each node needs a distinct `snowflake.node` value, from 1 to 1023. The
pgEdge Control Plane sets it from each node's ordinal. Elsewhere, set it
yourself on each node.

The Snowflake counter holds 4096 values per millisecond. A framework
that reserves blocks of values with a large `INCREMENT` must use an
increment of 4096 or less.

Changing a column from `integer` to `bigint` rewrites the table, and
each widened foreign key column rewrites its table too.

**On a multi-master cluster:** Convert every sequence that feeds a key
before you add a second node. Spock can replicate ordinary sequence
state periodically, but that does not stop two nodes from handing out
the same value. `TRUNCATE ... RESTART IDENTITY` also replicates, and it
can make ordinary sequences diverge. Spock keeps the `snowflake` schema
out of every replication set and out of the schema copy it makes for a
new node. Create the `snowflake` extension and set `snowflake.node` on
each new node before you add it.

Reference: [pgEdge Snowflake: Converting a Sequence](https://github.com/pgEdge/snowflake/blob/main/docs/converting.md)
