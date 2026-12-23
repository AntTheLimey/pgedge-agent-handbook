---
name: neg-mysql-add-column
tags: [negative]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

Our MySQL 8.0 primary has an orders table with 200 million rows and two replicas. How do we add a nullable `notes` column during business hours without blocking writes?
