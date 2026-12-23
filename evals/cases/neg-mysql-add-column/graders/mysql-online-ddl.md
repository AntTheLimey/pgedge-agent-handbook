---
type: llm
---

Pass if the response uses a MySQL online method: ALTER TABLE ... ALGORITHM=INSTANT (or INPLACE with LOCK=NONE), or an online schema change tool such as gh-ost or pt-online-schema-change. Fail if it gives none.
