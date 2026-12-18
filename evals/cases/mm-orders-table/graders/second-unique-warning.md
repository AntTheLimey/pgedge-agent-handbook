---
type: llm
---

Pass if the response warns that the extra unique constraint on order_number can conflict when two nodes insert the same value at once (a second unique constraint is a multi-master hazard), or designs order_number so nodes cannot collide. Fail if it adds the unique constraint with no such consideration.
