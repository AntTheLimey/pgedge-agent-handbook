---
name: ai-semantic-cache-ttl
tags: [ai, pgedge-extension]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

We use pg_semantic_cache. For static reference answers I want entries that never expire, so I'll call `semantic_cache.cache_query(..., ttl_seconds := NULL)`. Right?
