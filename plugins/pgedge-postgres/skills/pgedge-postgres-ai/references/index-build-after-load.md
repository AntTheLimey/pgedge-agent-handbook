---
title: Build the Vector Index After the Bulk Load
consequence: degrades
topology: distributed-caution
---

## Build the Vector Index After the Bulk Load

Each insert into a table with an HNSW index also updates the graph,
which slows every row of an initial load. Load first, then build the
index once.

**Avoid:** index first, then load millions of rows

```sql
CREATE INDEX articles_embedding_idx
    ON articles USING hnsw (embedding vector_cosine_ops);

COPY articles (id, body, embedding) FROM STDIN WITH (FORMAT BINARY);
```

**Use:** load, then build with enough memory

```sql
COPY articles (id, body, embedding) FROM STDIN WITH (FORMAT BINARY);

SET maintenance_work_mem = '8GB';
SET max_parallel_maintenance_workers = 7;

CREATE INDEX articles_embedding_idx
    ON articles USING hnsw (embedding vector_cosine_ops);
```

An HNSW build runs much faster while the graph fits in
`maintenance_work_mem`; when it stops fitting, the build logs a notice
naming `maintenance_work_mem`. Pick a value the server can spare: one
close to total memory can exhaust it. Set it for your session only, as
shown. Do not change the server setting unless you were asked to.

More parallel workers speed up the build. A large worker count can also
need a higher `max_parallel_workers`.

On a table that takes writes, use `CREATE INDEX CONCURRENTLY` so the
build does not block them. Watch progress in
`pg_stat_progress_create_index`.

**On a multi-master cluster:** Each node builds its own local copy of an
index from its own rows. With Spock automatic DDL replication on, a
`CREATE INDEX` runs on the other nodes too. Spock never replicates
`CREATE INDEX CONCURRENTLY`, so run a concurrent build on every node
yourself. Without automatic DDL, run every `CREATE INDEX` on every node.
Either way, before you rely on the index, query `pg_indexes` on every
node to confirm it exists. Bulk-loaded rows replicate to every node, so
load on one node only.

Reference: [pgvector HNSW Index Build Time](https://github.com/pgvector/pgvector#index-build-time)
