---
title: Put Agent Writes Behind Human Approval
consequence: breaks
topology: any
---

## Put Agent Writes Behind Human Approval

An agent that writes in autocommit mode changes data the moment it sends
the statement. A wrong `WHERE` clause, or an instruction planted in data
the agent read, commits before anyone sees it. Show the person the exact
statement and the rows it affects, and commit only after the person
approves.

**Avoid:** the agent writes directly with a broad role

```sql
CREATE TABLE orders (
    order_id    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id bigint NOT NULL,
    status      text NOT NULL,
    total_cents bigint NOT NULL,
    created_at  timestamptz NOT NULL DEFAULT now()
);

-- Runs and commits at once, as a role that can change any order.
UPDATE orders SET status = 'cancelled' WHERE customer_id = 42;
```

**Use:** preview, approval, then one short transaction

```sql
-- Step 1, as the read-only agent role: show the rows to the person.
SELECT order_id, status, total_cents
FROM orders
WHERE customer_id = 42 AND status = 'pending';

-- Step 2, after the person approves this statement and these rows,
-- as a separate role that may update only orders.status:
BEGIN;
UPDATE orders
SET status = 'cancelled'
WHERE customer_id = 42 AND status = 'pending'
RETURNING order_id, status;
-- Compare the returned rows with the approved preview.
-- Run COMMIT only when they match. Otherwise run ROLLBACK.
COMMIT;
```

Use two roles. The agent explores with a read-only role. The approved write
runs as a second role that holds grants only for the changes the agent may
propose, such as `GRANT UPDATE (status) ON orders TO order_writer`.

Keep the write transaction short. Do not open it and then wait for the person
to answer: the open transaction holds row locks while it waits, and an
`idle_in_transaction_session_timeout` on the role ends the session. Ask for
approval on the preview, then run the transaction in one step.

The pgEdge MCP Server is read-only unless a connection sets
`allow_writes: true`. On a write-enabled connection, the server's own
CLI and web clients ask the person to confirm each write before it runs.
That confirmation belongs to those two clients, not to the server, which
runs any call it accepts. Another MCP client applies its own approval
model, or none. Do not rely on the client for approval. Rely on the
database role for what the agent may change.

On pgEdge Starfleet, the MCP Server connects as `app` when `Allow writes`
is on, and `app` can change every object it owns. Leave `Allow writes`
off for an agent, and run approved writes through a separate path with a
narrower role.

Reference: [Postgres privileges](https://www.postgresql.org/docs/current/ddl-priv.html)
