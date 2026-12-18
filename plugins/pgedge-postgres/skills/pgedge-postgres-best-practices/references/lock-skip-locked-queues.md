---
title: Claim Queue Jobs with FOR UPDATE SKIP LOCKED
consequence: breaks
topology: distributed-caution
---

## Claim Queue Jobs with FOR UPDATE SKIP LOCKED

When several workers read the same job table, a plain `FOR UPDATE` makes
them wait on the same first row. `SKIP LOCKED` makes each worker pass over
rows that another worker holds and take the next free one.

**Avoid:** workers wait on the same row

```sql
CREATE TABLE jobs (
    id bigint PRIMARY KEY,
    status text NOT NULL DEFAULT 'pending',
    payload jsonb NOT NULL,
    created_at timestamptz NOT NULL DEFAULT now()
);

SELECT id, payload
FROM jobs
WHERE status = 'pending'
ORDER BY created_at
LIMIT 1
FOR UPDATE;
```

**Use:** claim the next free job in one statement

```sql
CREATE INDEX jobs_pending_idx ON jobs (created_at)
    WHERE status = 'pending';

UPDATE jobs
SET status = 'running'
WHERE id = (
    SELECT id
    FROM jobs
    WHERE status = 'pending'
    ORDER BY created_at
    LIMIT 1
    FOR UPDATE SKIP LOCKED
)
RETURNING id, payload;
```

`SKIP LOCKED` gives an inconsistent view of the table, which suits a queue but
not general queries. Keep the claim transaction short. Mark the job done in a
separate transaction.

**On a multi-master cluster:**

A row lock exists only on the node that takes it. Spock replicates row changes
after commit and does not replicate locks. Two workers on two nodes can claim
the same job, both claims replicate, Spock keeps the later commit, and the job
runs twice. Send every claim for one queue to the same node. Alternatively,
give each node its own set of jobs, for example with a column that names the
node, matched in the `WHERE` clause. For the full treatment, use the
pgedge-multi-master skill.

Reference: [Postgres docs: SELECT, the locking clause](https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE)
