---
name: bp-upsert
tags: [best-practices, concurrency]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Write the SQL to save a user's preference (user_id, key, value): insert it if missing, otherwise update the value. Many requests can arrive at once.
