---
name: ai-distance-operator
tags: [ai, pgvector]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

We embed text with OpenAI text-embedding-3-small. Give me the column definition, the HNSW index and the nearest-neighbour query.
