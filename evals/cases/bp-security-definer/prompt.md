---
name: bp-security-definer
tags: [best-practices, security]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Write a Postgres function that lets the app role read the latest 50 rows of `audit.events`, which the app role cannot select directly.
