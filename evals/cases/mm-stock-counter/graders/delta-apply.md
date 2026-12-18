---
type: llm
---

Pass if the response recommends making stock_count a Spock delta-apply column (log_old_value = true, delta_apply_function = spock.delta_apply), or routing all writes for a row to one home node. Generic advice like 'use SELECT FOR UPDATE' alone fails, because row locks do not span nodes.
