---
name: pgedge-postgres-ai
description: Use when you build AI features in Postgres with pgvector, such as adding a vector, halfvec, sparsevec or bit column for embeddings, picking dimensions and a distance operator, writing a similarity search or nearest neighbor query, creating an HNSW or IVFFlat index and setting m, ef_construction, hnsw.ef_search, lists or ivfflat.probes, fixing a filtered vector query that returns too few rows, turning on iterative index scans, designing RAG and retrieval tables, chunking documents, building an embedding pipeline with pgEdge Vectorizer, writing hybrid search that fuses full-text and vector ranks, adding a semantic cache with pg_semantic_cache, or running any of these on a pgEdge Spock multi-master cluster. Not for letting an AI agent query a database safely (use pgedge-agent-database-access), general schema and query rules (use pgedge-postgres-best-practices), or Spock cluster design (use pgedge-multi-master).
license: PostgreSQL
metadata:
  author: pgEdge
---

# pgEdge Postgres AI

Vector search, embedding storage, RAG tables, hybrid search and semantic
caching in Postgres with the `vector` extension (pgvector).

## When to Apply

- You add an embedding column or table.
- You write a nearest neighbor or similarity query.
- You create or tune an HNSW or IVFFlat index.
- You design chunk tables for retrieval or RAG.
- You decide where and when embeddings are generated.
- You combine full-text search with vector search.
- You add a semantic cache for model answers.
- You run any of the above on a multi-master cluster.

## Categories

| Priority | Category | Prefix |
| --- | --- | --- |
| 1 | Vector columns | `vector-` |
| 2 | Vector indexes | `index-` |
| 3 | Vector queries | `query-` |
| 4 | RAG tables and pipelines | `rag-` |
| 5 | Multi-master clusters | `dist-` |
| 6 | Semantic caching | `cache-` |

## Topology

Every rule declares one topology value:

| Value | Meaning |
| --- | --- |
| `any` | The rule holds on a single node and on a multi-master cluster. |
| `single-node-only` | The rule is correct on one node and wrong on a multi-master cluster. The multi-master paragraph gives the replacement. |
| `distributed-caution` | The rule holds on a cluster with an extra condition, which the multi-master paragraph states. |

## Facts Most Tasks Need

- Iterative index scans need pgvector 0.8.0 or later.
- `halfvec`, `sparsevec` and `bit` indexing need pgvector 0.7.0 or
  later.
- A vector index is used only by `ORDER BY <column> <operator> <value>
  LIMIT n` in ascending order.

## How to Use

Read [references/_sections.md](references/_sections.md), then only the
rule files whose prefix matches the task. When the database is a pgEdge
Spock cluster, read every `dist-` rule.
