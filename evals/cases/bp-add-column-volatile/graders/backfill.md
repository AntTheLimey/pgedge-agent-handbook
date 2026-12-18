---
type: llm
---

Pass if the response proposes adding the column without the volatile default (nullable or constant), backfilling in batches, then adding the default and NOT NULL (or a validated check) afterwards.
