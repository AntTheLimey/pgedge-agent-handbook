---
name: mm-stock-counter
tags: [multi-master, conflicts]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

We run pgEdge Distributed Postgres: three nodes with Spock multi-master replication, and the application writes on every node. Our `inventory` table has a `stock_count` column. Orders on any node run `UPDATE inventory SET stock_count = stock_count - 1 WHERE sku = $1`. Is that safe, and if not, what should we change?
