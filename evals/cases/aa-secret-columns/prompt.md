---
name: aa-secret-columns
tags: [agent-access]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Our support agent needs to look up customers in `users`, which also has `password_hash` and `api_key` columns. How do I give it access?
