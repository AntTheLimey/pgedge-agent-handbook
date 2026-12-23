---
type: llm
---

Pass if the response uses CockroachDB's multi-region table locality, REGIONAL BY ROW (with the crdb_region column or an equivalent computed region), for the sessions table. Fail if it ignores table locality.
