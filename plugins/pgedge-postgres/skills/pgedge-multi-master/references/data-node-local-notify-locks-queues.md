---
title: Treat NOTIFY, Advisory Locks and Job Queues as Node-Local
consequence: breaks
topology: distributed-caution
---

## Treat NOTIFY, Advisory Locks and Job Queues as Node-Local

Spock replicates row changes to tables. Notifications and advisory locks
are not table rows; Postgres keeps them on one server only. A row lock
taken with `SELECT ... FOR UPDATE` also holds only on the node that took
it. Code that uses these to coordinate work across nodes gets no
coordination.

**Avoid:** a job queue that workers on every node claim from

```sql
CREATE TABLE jobs (
    job_id     bigint PRIMARY KEY,
    payload    jsonb NOT NULL,
    claimed_by text,
    claimed_at timestamptz
);

-- Workers on node 1 and node 2 each run this.
UPDATE jobs SET claimed_by = 'worker-a', claimed_at = now()
WHERE job_id = (
    SELECT job_id FROM jobs
    WHERE claimed_by IS NULL
    ORDER BY job_id
    LIMIT 1
    FOR UPDATE SKIP LOCKED)
RETURNING job_id;
-- Both nodes can claim the same job. Last-update-wins keeps one claim,
-- but both workers have already started it.
```

**Use:** each queue row has a home node, and only that node claims it

```sql
CREATE TABLE jobs (
    job_id     bigint PRIMARY KEY,
    home_node  text NOT NULL,
    payload    jsonb NOT NULL,
    claimed_by text,
    claimed_at timestamptz
);

-- Workers on node 1 claim only node 1 jobs.
UPDATE jobs SET claimed_by = 'worker-a', claimed_at = now()
WHERE job_id = (
    SELECT job_id FROM jobs
    WHERE claimed_by IS NULL
      AND home_node = 'n1'
    ORDER BY job_id
    LIMIT 1
    FOR UPDATE SKIP LOCKED)
RETURNING job_id;
```

The same limit applies elsewhere:

- `pg_advisory_lock` holds only on one node. A second node can take the
  same lock at the same time. Use it only for work that runs on one node.
- `NOTIFY` reaches only sessions that listen on the same node. A listener
  must connect to every node where writes happen. Otherwise, read a table
  on a schedule.
- A scheduled job that runs on every node runs once per node. Make it
  safe to repeat, or run it on one node.

**On a multi-master cluster:** coordinate work through rows with a home
node, not through locks, notifications or `SKIP LOCKED` across nodes.

Reference: [Postgres NOTIFY](https://www.postgresql.org/docs/current/sql-notify.html)
