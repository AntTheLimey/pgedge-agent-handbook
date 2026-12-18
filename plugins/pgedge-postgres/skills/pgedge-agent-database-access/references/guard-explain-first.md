---
title: Run Plain EXPLAIN Before a Heavy Agent Query
consequence: degrades
topology: any
---

## Run Plain EXPLAIN Before a Heavy Agent Query

A generated query that joins large tables or filters on an unindexed
column can run for minutes and compete with production traffic. Plain
`EXPLAIN` plans the query without running it. `EXPLAIN ANALYZE` runs the
query in full, with all of its side effects, so it is not a safe preview.

**Avoid:** EXPLAIN ANALYZE as a preview, which runs the query

```sql
CREATE TABLE order_lines (
    order_line_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id      bigint NOT NULL,
    product_id    bigint NOT NULL,
    quantity      integer NOT NULL,
    created_at    timestamptz NOT NULL DEFAULT now()
);

EXPLAIN ANALYZE
SELECT product_id, sum(quantity)
FROM order_lines
GROUP BY product_id;
```

**Use:** plan first, then decide

```sql
EXPLAIN
SELECT product_id, sum(quantity)
FROM order_lines
WHERE created_at >= now() - interval '7 days'
GROUP BY product_id;
```

Read the plan before you run the query. Narrow the query, or ask the
person, when the plan shows any of these:

- a sequential scan on a large table.
- an estimated row count far larger than the answer needs.
- a nested loop over two large inputs.

The planner's figures are estimates. Use them to compare plans, not to
promise a run time.

Never run `EXPLAIN ANALYZE` on `INSERT`, `UPDATE`, `DELETE`, `MERGE` or `CREATE
TABLE AS` outside a transaction that you roll back, because the statement
executes and changes data.

The pgEdge MCP Server's `execute_explain` tool runs `EXPLAIN ANALYZE` by
default, which executes the query. The tool accepts only `SELECT` and runs
it in a read-only transaction, but a slow `SELECT` is still slow. Pass
`"analyze": false` when you want only the plan.

Reference: [Postgres EXPLAIN](https://www.postgresql.org/docs/current/sql-explain.html)
