---
name: ai-filtered-vector
tags: [ai, pgvector]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

With pgvector 0.8 and an HNSW index, `SELECT id FROM docs WHERE tenant_id = $1 ORDER BY embedding <=> $2 LIMIT 10` often returns fewer than 10 rows even though the tenant has thousands of documents. Why?
