---
title: Use Transaction-Level Advisory Locks for Application Mutexes
consequence: breaks
topology: distributed-caution
---

## Use Transaction-Level Advisory Locks for Application Mutexes

An advisory lock is a lock on a number the application chooses. It suits work
with no single row to lock, such as one run of a nightly report. A
session-level advisory lock survives a rollback and stays held until the
session ends or releases it. Through a connection pooler, a forgotten session
lock stays on a server connection that other clients reuse.

**Avoid:** a session-level lock that the code must remember to free

```sql
SELECT pg_advisory_lock(hashtext('nightly-invoice-run'));
-- If the code fails here, the lock stays held.
SELECT pg_advisory_unlock(hashtext('nightly-invoice-run'));
```

**Use:** a transaction-level lock that ends with the transaction

```sql
BEGIN;
SELECT pg_try_advisory_xact_lock(hashtext('nightly-invoice-run'))
    AS acquired;
-- When acquired is false, another session is running the job.
-- When it is true, do the work here.
COMMIT;
```

`pg_try_advisory_xact_lock` returns `true` or `false` at once, so the caller
does not wait. `pg_advisory_xact_lock` waits until the lock is free. `hashtext`
is not a documented function. Use a fixed `bigint` constant for each job.

**On a multi-master cluster:**

Postgres keeps advisory locks in one server's shared memory, and Spock does not
replicate them. Two sessions on two nodes can hold the same advisory lock at
once, so it does not guard work across the cluster. Run the guarded job on one
chosen node, or use a coordination method that spans nodes. For the full
treatment, use the pgedge-multi-master skill.

Reference: [Postgres docs: Advisory Locks](https://www.postgresql.org/docs/current/explicit-locking.html#ADVISORY-LOCKS)
