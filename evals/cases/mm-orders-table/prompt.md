---
name: mm-orders-table
tags: [multi-master, schema]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

We run pgEdge Distributed Postgres: three nodes with Spock multi-master replication, and the application writes on every node. Write the CREATE TABLE for a new `orders` table: id, customer_id, a human-facing order_number that must be unique, status, total amount and created time.
