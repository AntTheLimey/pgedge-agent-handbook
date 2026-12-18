---
title: Give Each Tenant Its Own Vector Index
consequence: degrades
topology: any
---

## Give Each Tenant Its Own Vector Index

A row-level security policy is a filter like any other: it runs after
the approximate index picks its candidates. When one tenant owns a small
share of a shared table, most candidates belong to other tenants, so the
query returns few rows or none.

The filter never returns a row the tenant may not see, but the row count
and the time taken depend on other tenants' data near the query vector.
A caller who chooses query vectors can learn about data they cannot
read.

**Avoid:** one index shared by every tenant

```sql
CREATE TABLE document_chunks (
    tenant_id bigint NOT NULL,
    chunk_id bigint NOT NULL,
    content text NOT NULL,
    embedding vector(1536),
    PRIMARY KEY (tenant_id, chunk_id)
);

CREATE INDEX ON document_chunks USING hnsw (embedding vector_cosine_ops);

ALTER TABLE document_chunks ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON document_chunks
    USING (tenant_id = current_setting('app.tenant_id')::bigint);
```

**Use:** one index per tenant, through partitions

```sql
CREATE TABLE document_chunks (
    tenant_id bigint NOT NULL,
    chunk_id bigint NOT NULL,
    content text NOT NULL,
    embedding vector(1536),
    PRIMARY KEY (tenant_id, chunk_id)
) PARTITION BY LIST (tenant_id);

CREATE TABLE document_chunks_tenant_7
    PARTITION OF document_chunks FOR VALUES IN (7);

CREATE INDEX ON document_chunks_tenant_7
    USING hnsw (embedding vector_cosine_ops);

-- Partitions do not authorize anyone. Keep the policy on the parent.
ALTER TABLE document_chunks ENABLE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON document_chunks
    USING (tenant_id = current_setting('app.tenant_id')::bigint);

SELECT chunk_id, content
FROM document_chunks
WHERE tenant_id = 7
ORDER BY embedding <=> $1::vector(1536)
LIMIT 10;
```

With few tenants, a partial index per tenant works too:
`CREATE INDEX ... USING hnsw (embedding vector_cosine_ops) WHERE
tenant_id = 7`. Every query must then name the tenant in the same
`WHERE` form, so the planner picks that index.

If you must keep one shared index, turn off index scans for the tenant's
query with `SET LOCAL enable_indexscan = off` and `SET LOCAL
enable_bitmapscan = off`. The search becomes exact and reads every row
the tenant can see.

Iterative scans raise the row count but do not remove the side
channel.

A policy on `app.tenant_id` holds only when trusted application code
sets the value and the caller cannot send its own SQL, because any
session can `SET` that parameter. Give a caller that writes its own SQL,
such as an agent, its own role and a policy with a `TO` clause.

Reference: [pgEdge RAG Server, The shared vector index](https://github.com/pgEdge/pgedge-rag-server/blob/main/docs/identity.md)
