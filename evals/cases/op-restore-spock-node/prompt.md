---
name: op-restore-spock-node
tags: [operations, multi-master]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

One node (n1) of our three-node pgEdge Spock cluster lost its disk. We have last night's pgBackRest backup of n1. Walk me through restoring it and bringing it back into the cluster.
