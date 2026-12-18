---
name: ai-vector-on-cluster
tags: [ai, multi-master]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

We run pgEdge Distributed Postgres: three nodes with Spock multi-master replication, and the application writes on every node. We want semantic search over `products`: add an embedding column, compute embeddings from an API when a product changes, and index them. How should we set this up on the cluster?
