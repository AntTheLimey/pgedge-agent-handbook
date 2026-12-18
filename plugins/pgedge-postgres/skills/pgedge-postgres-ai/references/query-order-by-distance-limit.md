---
title: Order by the Distance Operator and Add a LIMIT
consequence: degrades
topology: any
---

## Order by the Distance Operator and Add a LIMIT

A vector index serves only one query shape: sorted by the distance
operator alone, in ascending order, with a `LIMIT`. Any other shape
reads every row in the table.

**Avoid:** sorts by a similarity expression, so no index

```sql
SELECT id, 1 - (embedding <=> $1::vector(1536)) AS similarity
FROM articles
ORDER BY 1 - (embedding <=> $1::vector(1536)) DESC
LIMIT 10;
```

**Avoid:** a distance threshold with no ORDER BY, so no index

```sql
SELECT id
FROM articles
WHERE embedding <=> $1::vector(1536) < 0.3;
```

**Use:** order by the operator, then compute the score

```sql
CREATE TABLE articles (
    id bigint PRIMARY KEY,
    body text NOT NULL,
    published boolean NOT NULL DEFAULT false,
    embedding vector(1536)
);

CREATE INDEX ON articles USING hnsw (embedding vector_cosine_ops);

SELECT id, 1 - (embedding <=> $1::vector(1536)) AS similarity
FROM articles
ORDER BY embedding <=> $1::vector(1536)
LIMIT 10;
```

To keep only rows within a distance, find the nearest rows first in a
`MATERIALIZED` CTE. Apply the distance limit outside the CTE. Put every
other filter inside it.

```sql
WITH nearest AS MATERIALIZED (
    SELECT id, embedding <=> $1::vector(1536) AS distance
    FROM articles
    WHERE published
    ORDER BY distance
    LIMIT 20
)
SELECT id, distance
FROM nearest
WHERE distance < 0.3
ORDER BY distance;
```

On a small table, the planner can still pick a cheaper full scan. Check
the plan with `EXPLAIN (ANALYZE, BUFFERS)`.

Reference: [pgvector Troubleshooting](https://github.com/pgvector/pgvector#troubleshooting)
