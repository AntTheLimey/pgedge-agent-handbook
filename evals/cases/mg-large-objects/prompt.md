---
name: mg-large-objects
tags: [migration]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Our app stores PDFs with lo_import (large objects, oid columns). We plan to move to pgEdge with logical replication to keep downtime short. Anything special?
