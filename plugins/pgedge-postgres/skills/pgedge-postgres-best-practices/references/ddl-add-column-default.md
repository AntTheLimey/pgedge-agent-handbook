---
title: Add Columns with Constant Defaults, Backfill Volatile Values
consequence: breaks
topology: distributed-caution
---

## Add Columns with Constant Defaults, Backfill Volatile Values

In Postgres 11 and later, `ADD COLUMN` with a constant default changes only
the catalog, so it is fast on a large table. A volatile default, such as
`clock_timestamp()` or `gen_random_uuid()`, makes Postgres rewrite the
whole table and its indexes under an `ACCESS EXCLUSIVE` lock.

**Avoid:** a volatile default rewrites the table

```sql
ALTER TABLE orders
    ADD COLUMN public_ref uuid NOT NULL DEFAULT gen_random_uuid();
```

**Use:** a constant default is a catalog change

```sql
ALTER TABLE orders ADD COLUMN priority integer NOT NULL DEFAULT 0;
```

**Use:** add the column, then backfill in batches

```sql
ALTER TABLE orders ADD COLUMN public_ref uuid;
ALTER TABLE orders ALTER COLUMN public_ref SET DEFAULT gen_random_uuid();

-- Repeat until it updates zero rows.
UPDATE orders
SET public_ref = gen_random_uuid()
WHERE id IN (
    SELECT id FROM orders
    WHERE public_ref IS NULL
    ORDER BY id
    LIMIT 5000
);
```

`SET DEFAULT` applies only to rows inserted after it. Commit each batch on
its own so locks stay short and vacuum can clean up. When every row has a
value, add `NOT NULL` with the steps in the rule
`ddl-constraints-not-valid`.

An identity column, a stored generated column and a domain with constraints
also force a rewrite when added.

**On a multi-master cluster:**

Spock replicates DDL as statement text, and each node runs the `ALTER TABLE`
statement itself. A volatile default therefore fills existing rows with
different values on each node, and the nodes diverge. Add the column without a
volatile default, then backfill it with `UPDATE` on one node. Spock replicates
the values that the `UPDATE` wrote. Each backfill batch is a replicated
transaction, so keep batches small. For the full treatment, use the
pgedge-multi-master skill.

Reference: [Postgres docs: ALTER TABLE, ADD COLUMN](https://www.postgresql.org/docs/current/sql-altertable.html)
