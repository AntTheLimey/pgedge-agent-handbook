---
title: Expect Whole-Row Last-Update-Wins, Not a Merge of Columns
consequence: breaks
topology: distributed-caution
---

## Expect Whole-Row Last-Update-Wins, Not a Merge of Columns

When two nodes change the same row at about the same time, Spock keeps the
whole row from the newer commit and does not merge columns. Updating
different columns of one row from two nodes loses one of the two changes.

**Avoid:** two nodes update different columns of one row

```sql
CREATE TABLE customer_profiles (
    customer_id  bigint PRIMARY KEY,
    email        text NOT NULL,
    phone        text,
    updated_at   timestamptz NOT NULL DEFAULT now()
);

-- Node 1
UPDATE customer_profiles SET email = 'new@example.com' WHERE customer_id = 7;

-- Node 2, at the same time
UPDATE customer_profiles SET phone = '+1 555 0100' WHERE customer_id = 7;

-- After replication, both nodes keep the row from the later commit.
-- One of the two changes is gone.
```

**Use:** columns that change on their own live in their own rows

```sql
CREATE TABLE customer_contacts (
    customer_id  bigint NOT NULL,
    contact_kind text NOT NULL,
    contact      text NOT NULL,
    PRIMARY KEY (customer_id, contact_kind)
);

-- Node 1
UPDATE customer_contacts SET contact = 'new@example.com'
WHERE customer_id = 7 AND contact_kind = 'email';

-- Node 2, at the same time
UPDATE customer_contacts SET contact = '+1 555 0100'
WHERE customer_id = 7 AND contact_kind = 'phone';
```

How Spock handles common cases:

| Case | What Spock does |
| --- | --- |
| Two nodes insert the same key | Turns the later insert into an update of the whole row, and the newer commit wins |
| Two nodes update the same row | Keeps the row from the newer commit |
| An update arrives for a row that is gone | Raises an error, which goes to the exception handling |
| A delete arrives for a row that is gone | Skips the delete, since the row is already gone |
| A delete arrives for a row that changed later on this node | Skips the delete and keeps the newer row |

If two commits have the same timestamp, the node with the lower
tiebreaker value wins.

Before raising the error for a missing row, Spock searches up to
`spock.read_retry_count` times in all (default `5`), waiting after each
miss. An update that
finds no row is not resolved: `spock.exception_behaviour` handles it, and
the nodes can end up different. The usual cause is a delete on one node
while another node updates the row. For rows that other nodes may still
update, prefer a soft delete, such as a `deleted_at` column.

**On a multi-master cluster:** split columns that different nodes change
into separate rows or tables. For a counter or a balance, use a
delta-apply column instead.

Reference: [Spock conflict types](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflict_types.md)
