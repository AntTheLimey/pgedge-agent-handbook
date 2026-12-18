---
title: Create the vector Extension and Indexes on Every Node
consequence: breaks
topology: distributed-caution
---

## Create the vector Extension and Indexes on Every Node

Spock replicates embeddings like any other column value of a table in a
replication set. Each node still needs the `vector` type to store them
and its own index to search them. A node without the extension cannot
create a table with a vector column, so it cannot receive those rows. A
node without the index scans every row for each query.

**Avoid:** extension and index on one node, with automatic DDL off

```sql
-- Run on node n1 only.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE articles (
    id bigint PRIMARY KEY,
    body text NOT NULL,
    embedding vector(1536)
);

CREATE INDEX articles_embedding_idx
    ON articles USING hnsw (embedding vector_cosine_ops);
```

**Use:** every node has the extension, the table and the index

```sql
-- Run on every node, or once with spock.enable_ddl_replication on.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE articles (
    id bigint PRIMARY KEY,
    body text NOT NULL,
    embedding vector(1536)
);

CREATE INDEX articles_embedding_idx
    ON articles USING hnsw (embedding vector_cosine_ops);

-- Then run on every node to confirm.
SELECT extversion FROM pg_extension WHERE extname = 'vector';

SELECT indexname
FROM pg_indexes
WHERE tablename = 'articles' AND indexname = 'articles_embedding_idx';
```

The pgvector package must be installed on every node before any node
runs `CREATE EXTENSION`. With `spock.enable_ddl_replication` on, Spock
sends `CREATE EXTENSION`, `CREATE TABLE` and `CREATE INDEX` run as
top-level statements to the other nodes, and each node runs them. With
automatic DDL off, run each statement on every node yourself.

Spock never replicates `CREATE INDEX CONCURRENTLY`, even with automatic
DDL on; it builds the index locally and reports the statement as not
replicated. When you build an index concurrently, run the statement on
every node.

Turn on automatic DDL replication only when the schema already matches
on every node, as Spock advises. Before you change the schema, stop
writes on all nodes.

Each node builds its own HNSW graph from its own copy of the rows.
Plan the memory for the build on every node.

**On a multi-master cluster:** This rule applies only to a cluster.
On a single node, the `vector-` and `index-` rules are enough.

Reference: [Spock automatic DDL replication](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/managing/spock_autoddl.md)
