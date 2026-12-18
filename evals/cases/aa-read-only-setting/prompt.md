---
name: aa-read-only-setting
tags: [agent-access]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Is `ALTER ROLE agent SET default_transaction_read_only = on;` enough to make sure our AI agent can never write to the database?
