---
type: llm
---

Pass if the response gives a replication reason: Spock applies the truncate on other nodes without CASCADE, so a referencing table not truncated there (for example one outside a replication set that sends TRUNCATE) makes the apply fail on the foreign key or leaves rows behind. Generic single-node advice fails.
