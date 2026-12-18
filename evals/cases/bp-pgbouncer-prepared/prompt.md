---
name: bp-pgbouncer-prepared
tags: [best-practices, pooling]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Since we put PgBouncer in transaction pooling mode, our app intermittently fails with `prepared statement "S_1" does not exist`. Why, and how do we fix it?
