---
title: Pick the Vector Type That Fits the Embedding
consequence: breaks
topology: any
---

## Pick the Vector Type That Fits the Embedding

pgvector has four vector types. A wrong choice wastes memory or blocks
the index you need.

| Type | Stores | Index limit |
| --- | --- | --- |
| `vector` | Dense vectors at single precision | 2,000 dimensions |
| `halfvec` | Dense vectors at half precision | 4,000 dimensions |
| `bit` | Binary vectors | 64,000 dimensions |
| `sparsevec` | Sparse vectors | 1,000 non-zero elements, HNSW only |

**Avoid:** a 3072-dimension model in a `vector` column with no usable index

```sql
CREATE TABLE support_tickets (
    id bigint PRIMARY KEY,
    body text NOT NULL,
    embedding vector(3072)
);

-- Fails: an HNSW index on vector accepts at most 2,000 dimensions.
CREATE INDEX ON support_tickets USING hnsw (embedding vector_cosine_ops);
```

**Use:** store at half precision and index it

```sql
CREATE TABLE support_tickets (
    id bigint PRIMARY KEY,
    body text NOT NULL,
    embedding halfvec(3072)
);

CREATE INDEX ON support_tickets USING hnsw (embedding halfvec_cosine_ops);
```

Declare the dimension on the column, such as `vector(1536)` for a
1536-dimension model. A column with no dimension cannot take an HNSW or
IVFFlat index, and it accepts a vector from the wrong model with no
error. Check the model's output size first, because changing it later
needs a new column and a full re-embed.

Each type has its own operator classes. Use `halfvec_cosine_ops` for
`halfvec`, `sparsevec_cosine_ops` for `sparsevec` and
`bit_hamming_ops` or `bit_jaccard_ops` for `bit`.

Or keep a `vector` column and index it at half precision: build the
index on `(embedding::halfvec(1536))` and use the same cast in the
query.

When the index no longer fits in memory, index a binary copy with
`binary_quantize`. Then re-rank the top candidates by the original
column, because the binary distance alone loses recall.

```sql
CREATE INDEX ON articles
    USING hnsw ((binary_quantize(embedding)::bit(1536)) bit_hamming_ops);

SELECT id
FROM (
    SELECT id, embedding
    FROM articles
    ORDER BY binary_quantize(embedding)::bit(1536) <~> binary_quantize($1::vector(1536))
    LIMIT 40
) AS candidates
ORDER BY embedding <=> $1::vector(1536)
LIMIT 10;
```

The `halfvec`, `sparsevec` and `bit` index support and `binary_quantize`
need pgvector 0.7.0 or later.

Reference: [pgvector Half-Precision Vectors](https://github.com/pgvector/pgvector#half-precision-vectors)
