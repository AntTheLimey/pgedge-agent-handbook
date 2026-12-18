---
title: Fuse Full-Text and Vector Results by Rank
consequence: degrades
topology: any
---

## Fuse Full-Text and Vector Results by Rank

Vector search can miss rows that contain the query's exact words, such
as names, error codes or order numbers. Full-text search finds them.
Hybrid search runs both and merges the two lists.

A full-text rank and a vector distance use different scales, so their
sum means nothing. Reciprocal rank fusion (RRF) merges by position: each
row scores `1 / (k + rank)` in each list, and the scores are added.

**Avoid:** adds a text rank to a vector distance

```sql
SELECT id
FROM articles
WHERE body_tsv @@ websearch_to_tsquery('english', $2)
ORDER BY ts_rank_cd(body_tsv, websearch_to_tsquery('english', $2))
       - (embedding <=> $1::vector(1536)) DESC
LIMIT 10;
```

**Use:** rank each list on its own index, then fuse by rank

```sql
CREATE TABLE articles (
    id bigint PRIMARY KEY,
    body text NOT NULL,
    body_tsv tsvector
        GENERATED ALWAYS AS (to_tsvector('english', body)) STORED,
    embedding vector(1536)
);

CREATE INDEX articles_body_tsv_idx ON articles USING gin (body_tsv);
CREATE INDEX articles_embedding_idx
    ON articles USING hnsw (embedding vector_cosine_ops);

WITH semantic AS (
    SELECT id, row_number() OVER (ORDER BY distance) AS rank
    FROM (
        SELECT id, embedding <=> $1::vector(1536) AS distance
        FROM articles
        ORDER BY distance
        LIMIT 40
    ) AS nearest
),
keyword AS (
    SELECT id, row_number() OVER (ORDER BY score DESC) AS rank
    FROM (
        SELECT id, ts_rank_cd(body_tsv, query) AS score
        FROM articles, websearch_to_tsquery('english', $2) AS query
        WHERE body_tsv @@ query
        ORDER BY score DESC
        LIMIT 40
    ) AS matches
)
SELECT coalesce(semantic.id, keyword.id) AS id,
       coalesce(1.0 / (60 + semantic.rank), 0)
     + coalesce(1.0 / (60 + keyword.rank), 0) AS rrf_score
FROM semantic
FULL OUTER JOIN keyword ON keyword.id = semantic.id
ORDER BY rrf_score DESC
LIMIT 10;
```

`$1` is the query embedding, `$2` the query text, and 60 is `k`. A
higher `k` gives less weight to the top positions.

Name the text search configuration, such as `'english'`, in the
generated column, because Postgres can index only the two-argument form
of `to_tsvector`. Queries then need not repeat the configuration.

Ranking reads the `tsvector` of every matching row, so a broad query
can be slow. Keep the `LIMIT` in each list.

pgEdge Vectorizer has this built in: with
`pgedge_vectorizer.enable_hybrid = true`,
`pgedge_vectorizer.hybrid_search()` fuses BM25 and vector results by RRF
on the chunk tables it manages.

Reference: [Postgres Tables and Indexes for text search](https://www.postgresql.org/docs/current/textsearch-tables.html)
