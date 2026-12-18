---
name: mm-deferrable-unique
tags: [multi-master, schema]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

We run pgEdge Distributed Postgres: three nodes with Spock multi-master replication, and the application writes on every node. One table has `email text UNIQUE DEFERRABLE INITIALLY DEFERRED` because a bulk import swaps values. Is that fine?
