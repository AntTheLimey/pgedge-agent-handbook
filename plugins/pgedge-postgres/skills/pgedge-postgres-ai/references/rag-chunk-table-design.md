---
title: Store Chunks in Their Own Table Keyed to the Document
consequence: degrades
topology: distributed-caution
---

## Store Chunks in Their Own Table Keyed to the Document

One embedding for a whole document blurs its meaning, and the model
receives far more text than the answer needs. Split each document into
chunks. Store one row per chunk with its own embedding.

**Avoid:** one embedding per document

```sql
CREATE TABLE documents (
    id bigint PRIMARY KEY,
    title text NOT NULL,
    body text NOT NULL,
    embedding vector(1536)
);
```

**Use:** documents and chunks in two tables

```sql
CREATE TABLE documents (
    id bigint PRIMARY KEY,
    title text NOT NULL,
    body text NOT NULL,
    source_uri text,
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE document_chunks (
    document_id bigint NOT NULL
        REFERENCES documents (id) ON DELETE CASCADE,
    chunk_index integer NOT NULL,
    content text NOT NULL,
    token_count integer,
    model text,
    embedding vector(1536),
    PRIMARY KEY (document_id, chunk_index)
);

CREATE INDEX document_chunks_embedding_idx
    ON document_chunks USING hnsw (embedding vector_cosine_ops);
```

The key `(document_id, chunk_index)` identifies each chunk and keeps
chunks in reading order. A query can join back to `documents` for the
title and the source link.

The `embedding` column allows `NULL` so a chunk can exist before its
embedding, as an asynchronous pipeline needs. The index skips `NULL`
vectors.

For chunk size, the pgEdge Vectorizer guidance is 200 to 500 tokens per
chunk, with 10% to 20% overlap between neighboring chunks. Small chunks
lose context; large chunks dilute the match. For Markdown or other
structured text, split on headings.

pgEdge Vectorizer creates a chunk table like this one, named
`<table>_<column>_chunks`, holding `source_id`, `chunk_index`, `content`
and `embedding`.

**On a multi-master cluster:** Spock matches replicated rows by the
replica identity, normally the primary key. By default, an insert that
collides on any other unique constraint fails to apply. Keep the composite primary
key as the only unique constraint on `document_chunks`. Do not add a
surrogate `id` key with a second `UNIQUE (document_id, chunk_index)`.
Spock does not enforce foreign keys when it applies a replicated change,
so a chunk written on one node can arrive on a node that has already
deleted its document. Write and delete a document and its chunks on the
same node. Generate `documents.id` with pgEdge Snowflake sequences, with
a distinct `snowflake.node` on each node, so two nodes never create the
same id.

Reference: [pgEdge Vectorizer best practices](https://github.com/pgEdge/pgedge-vectorizer/blob/main/docs/best_practices.md)
