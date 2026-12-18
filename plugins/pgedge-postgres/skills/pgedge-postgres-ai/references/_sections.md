# Rule Index

Each rule: file, consequence if ignored, topology, title.

- `breaks`: errors, wrong or lost data, a security gap, or a
  stalled cluster.
- `degrades`: works, but slower, larger or holding locks longer.
- `hygiene`: harder to maintain, diagnose or audit.

## Vector columns (`vector-`)

- [vector-choose-type](vector-choose-type.md): breaks, any. Pick the Vector Type That Fits the Embedding
- [vector-match-distance-operator](vector-match-distance-operator.md): breaks, any. Match the Distance Operator to the Embedding Model

## Vector indexes (`index-`)

- [index-build-after-load](index-build-after-load.md): degrades, distributed-caution. Build the Vector Index After the Bulk Load
- [index-choose-hnsw-or-ivfflat](index-choose-hnsw-or-ivfflat.md): degrades, any. Choose HNSW Unless Build Time or Memory Rules It Out
- [index-iterative-scan-filters](index-iterative-scan-filters.md): breaks, any. Turn On Iterative Scans for Filtered Vector Queries
- [index-per-tenant](index-per-tenant.md): degrades, any. Give Each Tenant Its Own Vector Index
- [index-tune-search-per-query](index-tune-search-per-query.md): degrades, any. Set ef_search or probes Per Query With SET LOCAL

## Vector queries (`query-`)

- [query-hybrid-search-rrf](query-hybrid-search-rrf.md): degrades, any. Fuse Full-Text and Vector Results by Rank
- [query-order-by-distance-limit](query-order-by-distance-limit.md): degrades, any. Order by the Distance Operator and Add a LIMIT

## RAG tables and pipelines (`rag-`)

- [rag-async-embedding](rag-async-embedding.md): degrades, distributed-caution. Generate Embeddings Outside the Write Transaction
- [rag-chunk-table-design](rag-chunk-table-design.md): degrades, distributed-caution. Store Chunks in Their Own Table Keyed to the Document
- [rag-keep-chunks-in-sync](rag-keep-chunks-in-sync.md): breaks, distributed-caution. Replace a Document's Chunks When Its Text Changes

## Multi-master clusters (`dist-`)

- [dist-generate-embeddings-once](dist-generate-embeddings-once.md): breaks, distributed-caution. Generate Each Embedding on One Node Only
- [dist-vector-on-every-node](dist-vector-on-every-node.md): breaks, distributed-caution. Create the vector Extension and Indexes on Every Node

## Semantic caching (`cache-`)

- [cache-semantic-cache-fit](cache-semantic-cache-fit.md): breaks, any. Cache Model Answers by Meaning With a Strict Threshold
- [cache-ttl-invalidation](cache-ttl-invalidation.md): breaks, distributed-caution. Give Every Cache Entry a TTL and Tags for Invalidation
