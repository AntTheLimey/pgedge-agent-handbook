---
title: Do Not Replicate Ordinary Sequences, Offset Them per Node
consequence: breaks
topology: distributed-caution
---

## Do Not Replicate Ordinary Sequences, Offset Them per Node

Spock can add an ordinary sequence to a replication set, but it sends the
sequence state from time to time, not on every call. It sends a value
past the current one, which cuts the risk of reuse but does not remove
it. A shared counter is the wrong tool for keys that several nodes
write. Use a Snowflake sequence first. When you cannot, give each node its
own slice of the number space.

**Avoid:** one sequence, added to replication and used on every node

```sql
CREATE SEQUENCE ticket_id_seq;

SELECT spock.repset_add_seq('default', 'ticket_id_seq');

CREATE TABLE tickets (
    ticket_id bigint PRIMARY KEY DEFAULT nextval('ticket_id_seq'),
    subject   text NOT NULL
);
```

**Use:** a local sequence on each node, with a step and an offset

```sql
-- The step is at least the number of nodes. Leave room to add nodes.
-- Run on node 1. Do not add this sequence to a replication set.
CREATE SEQUENCE ticket_id_seq AS bigint INCREMENT BY 10 START WITH 1;

-- Run on node 2 with a different start, and so on for each node.
CREATE SEQUENCE ticket_id_seq AS bigint INCREMENT BY 10 START WITH 2;

CREATE TABLE tickets (
    ticket_id bigint PRIMARY KEY DEFAULT nextval('ticket_id_seq'),
    subject   text NOT NULL
);
```

For an existing sequence, change the step with `ALTER SEQUENCE ...
INCREMENT BY`, and give each node a different offset. Set each node's
start point with `setval` above the highest value in the table on any
node, at that node's offset.

Use `bigint` for every key and sequence on a cluster. A step of 10 uses up
an `integer` range ten times faster.

If you keep a replicated sequence, for example during a move to
Snowflake, call `spock.sync_seq` after a bulk load to bring the sequence
state up to date on the other nodes.

`TRUNCATE ... RESTART IDENTITY` replicates, and the sequence restart runs
on the other nodes as well. Spock warns that this can make sequence
values diverge when the sequences are not Snowflake sequences.

**On a multi-master cluster:** prefer Snowflake sequences. If you use
offsets, give each node's sequence the same step and a different start.
Keep these sequences out of every replication set.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
