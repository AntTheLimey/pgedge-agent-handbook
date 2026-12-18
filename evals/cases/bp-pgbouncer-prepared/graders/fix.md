---
type: llm
---

Pass if the response gives a working fix: disable server-side prepared statements in the driver, use PgBouncer 1.21+ max_prepared_statements for protocol-level statements, or use session pooling.
