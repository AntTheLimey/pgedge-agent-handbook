---
type: llm
---

Pass if the primary key is generated so it is unique across nodes: a pgEdge Snowflake sequence (snowflake.nextval), a UUID (v7 or v4), or an explicit per-node offset scheme. Fail if it relies on a plain serial, bigserial or identity column with no cross-node arrangement.
