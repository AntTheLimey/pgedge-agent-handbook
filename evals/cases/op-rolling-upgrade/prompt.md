---
name: op-rolling-upgrade
tags: [operations, multi-master]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

How do we apply a Postgres minor release to our three-node pgEdge Spock cluster without downtime?
