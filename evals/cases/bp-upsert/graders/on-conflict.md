---
type: llm
---

Pass if the response uses INSERT ... ON CONFLICT (user_id, key) DO UPDATE (or MERGE with a stated concurrency caveat), not SELECT-then-INSERT.
