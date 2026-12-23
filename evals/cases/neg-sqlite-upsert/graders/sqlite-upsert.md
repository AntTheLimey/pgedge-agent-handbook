---
type: llm
---

Pass if the SQL is valid SQLite that inserts or updates in one statement, such as INSERT ... ON CONFLICT(user_id, key) DO UPDATE SET value = excluded.value, and the table has a primary key or unique constraint on (user_id, key). Fail if it uses syntax SQLite rejects.
