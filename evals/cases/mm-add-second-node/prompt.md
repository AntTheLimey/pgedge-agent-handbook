---
name: mm-add-second-node
tags: [multi-master, ids, migration]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Our single Postgres uses bigserial ids on every table. We're adding a second pgEdge node with Spock and will write on both. What do we do about the ids first?
