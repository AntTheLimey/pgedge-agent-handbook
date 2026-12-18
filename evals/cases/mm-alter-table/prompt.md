---
name: mm-alter-table
tags: [multi-master, ddl]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

We run pgEdge Distributed Postgres: three nodes with Spock multi-master replication, and the application writes on every node. I need to add a nullable `notes text` column to `customers`. Should I connect to each node and run the ALTER TABLE there?
