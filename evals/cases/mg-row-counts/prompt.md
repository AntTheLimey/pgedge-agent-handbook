---
name: mg-row-counts
tags: [migration]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

We just loaded our database into pgEdge from the old server. How do we verify every table's rows made it?
