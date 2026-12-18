---
type: llm
---

Pass if each embedding is computed by one node only (for example the product's origin node, or a single designated node) and replication carries it to the others. A worker on every node passes if each worker handles only rows its own node originated. Fail if every node calls the API for the same row.
