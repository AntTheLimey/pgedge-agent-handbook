---
title: Bound Exploratory Queries and Name Their Columns
consequence: degrades
topology: any
---

## Bound Exploratory Queries and Name Their Columns

An agent exploring a table does not know its row count or width. `SELECT *`
with no `LIMIT` can return millions of rows, and every column the task never
needed, into the model's context. Size the table first, then ask for a few rows
of named columns.

**Avoid:** every row, every column

```sql
CREATE TABLE customers (
    customer_id   bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email         text NOT NULL,
    full_name     text NOT NULL,
    date_of_birth date,
    notes         text,
    region        text NOT NULL,
    created_at    timestamptz NOT NULL DEFAULT now()
);

SELECT * FROM customers;
```

**Use:** size first, then a bounded sample of named columns

```sql
SELECT count(*) FROM customers WHERE region = 'eu';

SELECT customer_id, region, created_at
FROM customers
WHERE region = 'eu'
ORDER BY created_at DESC
LIMIT 20;
```

Name the columns the task needs. A named list leaves out personal and
free-text columns, such as `email`, `date_of_birth` and `notes`, that the
model would otherwise read and could repeat. Free text that other people
wrote can also carry instructions aimed at the agent, so fetch it only
when the task needs it.

Add `ORDER BY` with `LIMIT`. Without it, Postgres returns whichever rows
it reaches first, and two runs can return different samples.

A `LIMIT` bounds the rows returned, not the work done: a sort or an aggregate
over a large table can still read the whole table. Before a query that may be
expensive, follow [guard-explain-first](guard-explain-first.md).

The pgEdge MCP Server's `count_rows` tool returns one number for a table and an
optional filter. Use it to size a table before choosing a `LIMIT` for
`query_database`.

Reference: [Postgres LIMIT and OFFSET](https://www.postgresql.org/docs/current/queries-limit.html)
