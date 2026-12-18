---
name: mm-job-queue
tags: [multi-master, node-local]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

We're moving our app from a single Postgres to a three-node pgEdge multi-master cluster with writes on all nodes. Workers claim jobs with `SELECT ... FOR UPDATE SKIP LOCKED`, we wake them with LISTEN/NOTIFY, and a cron leader is chosen with pg_try_advisory_lock. What breaks?
