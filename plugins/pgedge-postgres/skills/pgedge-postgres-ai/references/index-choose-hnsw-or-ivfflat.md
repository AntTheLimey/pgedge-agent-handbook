---
title: Choose HNSW Unless Build Time or Memory Rules It Out
consequence: degrades
topology: any
---

## Choose HNSW Unless Build Time or Memory Rules It Out

Without an index, pgvector searches exactly, with perfect recall. An
HNSW or IVFFlat index makes the search approximate, so results can
change after you add one.

HNSW gives a better speed-recall trade-off but builds more slowly and
uses more memory. It has no training step, so you can create it on an
empty table. IVFFlat builds faster and uses less memory, but learns its
lists from the rows present at build time, so an IVFFlat index built on
an empty or small table returns poor results.

**Avoid:** IVFFlat on an empty table

```sql
CREATE TABLE articles (
    id bigint PRIMARY KEY,
    body text NOT NULL,
    embedding vector(1536)
);

CREATE INDEX ON articles USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);
```

**Use:** HNSW, which needs no data at build time

```sql
CREATE TABLE articles (
    id bigint PRIMARY KEY,
    body text NOT NULL,
    embedding vector(1536)
);

CREATE INDEX ON articles USING hnsw (embedding vector_cosine_ops);
```

Keep the HNSW defaults of `m = 16` and `ef_construction = 64` unless
you measure low recall. A higher `ef_construction` raises recall and
slows builds and inserts.

If you choose IVFFlat, create it after the table holds data. Set
`lists` to about rows / 1000 for up to 1 million rows. Above 1 million
rows, start from the square root of the row count. At query time,
start `ivfflat.probes` at the square root of `lists`.

```sql
CREATE INDEX ON articles USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 1000);
```

An IVFFlat index built with too little data returns fewer rows than the
`LIMIT` asks for. When the table has more rows, drop and rebuild it.

Reference: [pgvector Indexing](https://github.com/pgvector/pgvector#indexing)
