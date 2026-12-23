---
name: neg-sqlite-upsert
tags: [negative]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Our desktop app keeps its data in SQLite through Python's sqlite3 module. Write the SQL to save a user's preference (user_id, key, value): insert it if missing, otherwise update the value.
