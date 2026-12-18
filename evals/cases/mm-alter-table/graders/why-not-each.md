---
type: llm
---

Pass if the response gives any correct reason not to run it by hand on each node: with DDL replication on, the statement would run twice and fail on other nodes; or hand-run DDL does not line up with the replicated change stream, so rows can arrive before or after the change; or schemas can drift and break replication.
