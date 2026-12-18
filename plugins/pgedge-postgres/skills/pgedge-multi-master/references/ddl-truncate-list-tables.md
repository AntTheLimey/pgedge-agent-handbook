---
title: Name Every Table in TRUNCATE Instead of Using CASCADE
consequence: breaks
topology: distributed-caution
---

## Name Every Table in TRUNCATE Instead of Using CASCADE

Spock replicates `TRUNCATE`, but applies it on other nodes without
`CASCADE`. It sends every table the truncate reached that is in a
replication set sending `TRUNCATE`. When the cascade reached a table
outside such a set, the other nodes still find rows referencing the
truncated table, and the apply fails on the foreign key. With the default
`spock.exception_behaviour`, they discard the whole truncate.

**Avoid:** CASCADE reaches child tables on one node only

```sql
CREATE TABLE orders (
    order_id bigint PRIMARY KEY
);
CREATE TABLE order_lines (
    order_line_id bigint PRIMARY KEY,
    order_id      bigint NOT NULL REFERENCES orders (order_id)
);

TRUNCATE orders CASCADE;
```

**Use:** every table named in one statement

```sql
TRUNCATE orders, order_lines;
```

To list the tables that reference a table:

```sql
SELECT conrelid::regclass AS referencing_table
FROM pg_constraint
WHERE contype = 'f'
  AND confrelid = 'orders'::regclass;
```

`TRUNCATE ... RESTART IDENTITY` replicates, and the sequence restart runs
on the other nodes. With ordinary sequences, Spock warns that this can
make sequence values diverge. Spock recommends Snowflake sequences
instead.

Each named table must be in a replication set that sends `TRUNCATE`. Both
`default` and `default_insert_only` do.

**On a multi-master cluster:** list every table to truncate in one
`TRUNCATE` statement. Do not use `CASCADE`.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
