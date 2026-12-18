---
title: Match the Distance Operator to the Embedding Model
consequence: breaks
topology: any
---

## Match the Distance Operator to the Embedding Model

Each embedding model is trained for one distance measure, named in its
documentation. The query operator and the index operator class must both
use that measure. If they differ, the planner ignores the index and does
a full scan.

| Measure | Operator | Operator class for `vector` |
| --- | --- | --- |
| L2 distance | `<->` | `vector_l2_ops` |
| Negative inner product | `<#>` | `vector_ip_ops` |
| Cosine distance | `<=>` | `vector_cosine_ops` |
| L1 distance | `<+>` | `vector_l1_ops` |

**Avoid:** cosine index, L2 query, so the index is not used

```sql
CREATE INDEX articles_embedding_idx
    ON articles USING hnsw (embedding vector_cosine_ops);

SELECT id
FROM articles
ORDER BY embedding <-> $1::vector(1536)
LIMIT 10;
```

**Use:** index and query use the same measure

```sql
CREATE INDEX articles_embedding_idx
    ON articles USING hnsw (embedding vector_cosine_ops);

SELECT id
FROM articles
ORDER BY embedding <=> $1::vector(1536)
LIMIT 10;
```

If you need two measures, build one index for each.

The `<#>` operator returns the inner product times -1, because Postgres
index scans only run in ascending order. Multiply by -1 when you show
the score. For cosine similarity, show `1 - (embedding <=> $1)`.

For models that return vectors of length 1, inner product gives the same
order as cosine distance and costs less to compute. If you are not sure
that a model returns unit vectors, use cosine distance. You can also
store `l2_normalize(embedding)`, which needs pgvector 0.7.0 or later.

The index skips `NULL` vectors for every measure, and zero vectors with
cosine distance.

Reference: [pgvector Querying](https://github.com/pgvector/pgvector#querying)
