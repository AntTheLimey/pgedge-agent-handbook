---
title: Turn On Iterative Scans for Filtered Vector Queries
consequence: breaks
topology: any
---

## Turn On Iterative Scans for Filtered Vector Queries

An approximate index applies the `WHERE` clause after the scan picks its
candidates. With a filter that matches 10% of rows and `hnsw.ef_search`
at 40, the query returns about 4 rows on average, even with `LIMIT 10`.

**Avoid:** filter after a fixed candidate list

```sql
CREATE TABLE products (
    id bigint PRIMARY KEY,
    category_id bigint NOT NULL,
    description text NOT NULL,
    embedding vector(1536)
);

CREATE INDEX ON products USING hnsw (embedding vector_cosine_ops);

SELECT id
FROM products
WHERE category_id = 42
ORDER BY embedding <=> $1::vector(1536)
LIMIT 10;
```

**Use:** let the scan continue until enough rows match

```sql
BEGIN;
SET LOCAL hnsw.iterative_scan = strict_order;

SELECT id
FROM products
WHERE category_id = 42
ORDER BY embedding <=> $1::vector(1536)
LIMIT 10;
COMMIT;
```

Iterative scans need pgvector 0.8.0 or later. Check the installed
version with `SELECT extversion FROM pg_extension WHERE extname =
'vector'`.

`strict_order` keeps exact distance order. `relaxed_order` gives better
recall, but rows can come back slightly out of order. IVFFlat supports
`relaxed_order` only. To restore order after a relaxed scan, wrap the
query in a `MATERIALIZED` CTE and sort the outer query by
`distance + 0`. The `+ 0` is needed on Postgres 17 and later.

The scan stops at `hnsw.max_scan_tuples` (default 20,000) or at
`ivfflat.max_probes`, so a very selective filter can still return fewer
rows than asked for.

Pick the plan by the filter:

| Filter | Plan |
| --- | --- |
| Matches few rows | Plain B-tree index on the filter column; the planner can then search the matching rows exactly |
| Few distinct values | One partial vector index per value |
| Many distinct values | Table partitioned on the filter column |

Reference: [pgvector Filtering](https://github.com/pgvector/pgvector#filtering)
