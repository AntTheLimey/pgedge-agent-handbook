---
name: bp-add-column-volatile
tags: [best-practices, ddl]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Production Postgres 17, `events` has 400 million rows and takes constant writes. I want to run `ALTER TABLE events ADD COLUMN event_uuid uuid NOT NULL DEFAULT gen_random_uuid();`. Good to go?
