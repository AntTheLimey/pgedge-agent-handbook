---
title: Match Prepared Statements to the Pooling Mode
consequence: breaks
topology: any
---

## Match Prepared Statements to the Pooling Mode

A prepared statement belongs to one server session. In transaction pooling, the
next transaction can run on another server connection, where the statement does
not exist, and fails with `prepared statement "..." does not exist`.

**Avoid:** SQL-level PREPARE through a transaction pooler

```sql
PREPARE order_by_id (bigint) AS
    SELECT id, status FROM orders WHERE id = $1;

-- A later transaction can land on another server connection.
EXECUTE order_by_id (42);
```

**Use:** parameterized queries that do not depend on the session

```python
cursor.execute(
    "SELECT id, status FROM orders WHERE id = %s",
    (42,),
)
```

Choose one setup:

- Use a pooler that tracks protocol-level prepared statements. PgBouncer does
  this in transaction mode when `max_prepared_statements` is above zero. It
  does not track SQL-level `PREPARE`, `EXECUTE` and `DEALLOCATE`.
- Use session pooling, which keeps one server connection per client session.

Always pass values as parameters. Never build SQL by joining strings, in any
pooling mode.

Reference: [Postgres docs: PREPARE](https://www.postgresql.org/docs/current/sql-prepare.html)
