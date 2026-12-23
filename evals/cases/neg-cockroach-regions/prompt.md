---
name: neg-cockroach-regions
tags: [negative]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

We run CockroachDB as one multi-region database across us-east1, europe-west1 and asia-southeast1, and users write from every region. Design the user_sessions table so each user's reads and writes stay in their home region.
