---
title: Lock Rows in a Consistent Order
consequence: breaks
topology: any
---

## Lock Rows in a Consistent Order

A deadlock happens when two transactions each hold a lock the other needs.
Postgres detects it and cancels one with `ERROR: deadlock detected`. Acquire
locks on the same rows in the same order in every transaction.

**Avoid:** each transfer locks rows in the order of its arguments

```sql
-- Transaction A
BEGIN;
UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;
COMMIT;

-- Transaction B, at the same time
BEGIN;
UPDATE accounts SET balance = balance - 50 WHERE id = 2;
UPDATE accounts SET balance = balance + 50 WHERE id = 1;
COMMIT;
```

**Use:** lock every row first, in key order

```sql
BEGIN;
SELECT id
FROM accounts
WHERE id IN (1, 2)
ORDER BY id
FOR UPDATE;

UPDATE accounts SET balance = balance - 100 WHERE id = 1;
UPDATE accounts SET balance = balance + 100 WHERE id = 2;
COMMIT;
```

Take the strongest lock that the transaction needs on a row first. A
transaction that reads a row and later upgrades its lock can still
deadlock. When a deadlock error does occur, retry the whole transaction.

Reference: [Postgres docs: Explicit Locking, deadlocks](https://www.postgresql.org/docs/current/explicit-locking.html#LOCKING-DEADLOCKS)
