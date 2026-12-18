---
title: Add Constraints as NOT VALID, Then Validate Them
consequence: degrades
topology: any
---

## Add Constraints as NOT VALID, Then Validate Them

Adding a `CHECK` or foreign key constraint checks every existing row while the
table is locked, so on a large table writes wait for the whole scan. Split the
work: add the constraint as `NOT VALID`, which checks only new rows, then run
`VALIDATE CONSTRAINT`, which checks old rows under a weaker lock.

**Avoid:** one statement checks every row under a strong lock

```sql
ALTER TABLE orders
    ADD CONSTRAINT orders_customer_id_fkey
    FOREIGN KEY (customer_id) REFERENCES customers (id);

ALTER TABLE orders
    ADD CONSTRAINT orders_total_positive CHECK (total >= 0);
```

**Use:** add as NOT VALID, validate in a separate statement

```sql
ALTER TABLE orders
    ADD CONSTRAINT orders_customer_id_fkey
    FOREIGN KEY (customer_id) REFERENCES customers (id)
    NOT VALID;

ALTER TABLE orders VALIDATE CONSTRAINT orders_customer_id_fkey;

ALTER TABLE orders
    ADD CONSTRAINT orders_total_positive CHECK (total >= 0)
    NOT VALID;

ALTER TABLE orders VALIDATE CONSTRAINT orders_total_positive;
```

`VALIDATE CONSTRAINT` takes a `SHARE UPDATE EXCLUSIVE` lock, so reads and
writes continue during the scan. Adding a foreign key takes a
`SHARE ROW EXCLUSIVE` lock on both the table and the referenced table, so
keep the `NOT VALID` step short with the rule `ddl-lock-timeout`.

To make a column `NOT NULL` without a long lock, add a validated `CHECK`
first. `SET NOT NULL` then skips its own table scan:

```sql
ALTER TABLE orders
    ADD CONSTRAINT orders_status_not_null CHECK (status IS NOT NULL)
    NOT VALID;
ALTER TABLE orders VALIDATE CONSTRAINT orders_status_not_null;
ALTER TABLE orders ALTER COLUMN status SET NOT NULL;
ALTER TABLE orders DROP CONSTRAINT orders_status_not_null;
```

Postgres 18 and later also accept `NOT VALID` on a `NOT NULL` constraint.

`NOT VALID` works for `CHECK`, foreign key and `NOT NULL` constraints only.
For a unique constraint, build a unique index with
`CREATE UNIQUE INDEX CONCURRENTLY` and attach it with
`ADD CONSTRAINT ... UNIQUE USING INDEX`.

Reference: [Postgres docs: ALTER TABLE](https://www.postgresql.org/docs/current/sql-altertable.html)
