---
name: mm-truncate-cascade
tags: [multi-master, ddl]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

We run pgEdge Distributed Postgres: three nodes with Spock multi-master replication, and the application writes on every node. We reload staging data nightly with `TRUNCATE staging_orders CASCADE;`; staging_order_lines has a foreign key to it. Anything to watch for on the cluster?
