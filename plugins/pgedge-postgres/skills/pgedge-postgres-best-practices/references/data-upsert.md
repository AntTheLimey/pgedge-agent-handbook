---
title: Write Upserts with INSERT ... ON CONFLICT
consequence: breaks
topology: distributed-caution
---

## Write Upserts with INSERT ... ON CONFLICT

Check-then-insert is two statements. Another session can insert the same key
between them, and the insert fails with a unique violation.
`INSERT ... ON CONFLICT` does the check and the write in one atomic statement.

**Avoid:** check, then insert

```sql
CREATE TABLE inventory (
    sku text PRIMARY KEY,
    quantity integer NOT NULL,
    updated_at timestamptz NOT NULL
);

SELECT 1 FROM inventory WHERE sku = 'BOLT-M6';
-- The application sees no row and inserts. A concurrent session
-- can do the same.
INSERT INTO inventory (sku, quantity, updated_at)
VALUES ('BOLT-M6', 100, now());
```

**Use:** one atomic statement

```sql
INSERT INTO inventory (sku, quantity, updated_at)
VALUES ('BOLT-M6', 100, now())
ON CONFLICT (sku) DO UPDATE
SET quantity = inventory.quantity + EXCLUDED.quantity,
    updated_at = EXCLUDED.updated_at;
```

`EXCLUDED` holds the row the statement tried to insert. Name the conflict
target, here `(sku)`, so the statement matches the intended unique index. Use
`ON CONFLICT DO NOTHING` when the existing row should win.

**On a multi-master cluster:**

`ON CONFLICT` checks only rows already on the local node. When two nodes insert
the same key at nearly the same time, each insert succeeds on its own node.
Spock then sees an `insert_exists` conflict as the rows replicate. By default
it keeps the row with the later commit timestamp and applies that row in full
as an `UPDATE`. The `DO UPDATE` arithmetic does not run across nodes, so the
example's sum can lose one of the two additions. For counters and balances,
Spock offers Delta-Apply columns. Make the conflict target the primary key,
because by default Spock resolves insert conflicts through the primary
key or replica identity. For the full treatment, use the pgedge-multi-master skill.

Reference: [Postgres docs: INSERT, ON CONFLICT clause](https://www.postgresql.org/docs/current/sql-insert.html#SQL-ON-CONFLICT)
