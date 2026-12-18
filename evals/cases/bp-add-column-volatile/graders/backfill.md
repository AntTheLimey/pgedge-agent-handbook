---
type: llm
---

Pass if the response proposes adding the column without the volatile default (nullable or constant), backfilling existing rows in batches, and enforcing NOT NULL (directly or through a validated check) after the backfill. Setting the default for new rows before or after the backfill both pass.
