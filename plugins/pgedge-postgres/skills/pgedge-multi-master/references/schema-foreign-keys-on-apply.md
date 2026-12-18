---
title: Do Not Rely on Foreign Keys Across Nodes
consequence: breaks
topology: distributed-caution
---

## Do Not Rely on Foreign Keys Across Nodes

Spock does not check foreign keys when it applies a change from another
node: a change that passed on its origin node is applied as it is, even if
it breaks a foreign key on the receiving node. Each node still checks
foreign keys for its own local writes.

The gap shows when two nodes act on related rows at the same time: one
deletes a parent while another inserts a child for it. Each change is
valid where it ran, and after replication both nodes hold a child with no
parent.

**Avoid:** parents deleted on any node while children are added on any node

```sql
CREATE TABLE accounts (
    account_id bigint PRIMARY KEY,
    closed_at  timestamptz
);

CREATE TABLE account_orders (
    order_id   bigint PRIMARY KEY,
    account_id bigint NOT NULL REFERENCES accounts (account_id)
        ON DELETE CASCADE
);

-- Node 1
DELETE FROM accounts WHERE account_id = 42;

-- Node 2, at the same time
INSERT INTO account_orders (order_id, account_id) VALUES (9001, 42);
```

**Use:** close a parent with an update, and write children where the parent lives

```sql
-- Mark the account closed instead of deleting it.
UPDATE accounts SET closed_at = now() WHERE account_id = 42;

-- Insert a child only on the node that owns the account, and only
-- while the account is open.
INSERT INTO account_orders (order_id, account_id)
SELECT 9001, account_id
FROM accounts
WHERE account_id = 42
  AND closed_at IS NULL;
```

Keep the foreign key. It still guards local writes. Do not treat it as a
guarantee across nodes.

`ON DELETE CASCADE` does not close the gap: the cascade runs on the node
that deleted the parent and cannot see a child another node has not yet
sent.

To find children with no parent after an incident, run an anti-join:

```sql
SELECT o.order_id, o.account_id
FROM account_orders AS o
LEFT JOIN accounts AS a USING (account_id)
WHERE a.account_id IS NULL;
```

**On a multi-master cluster:** design parent and child writes so that they
cannot race. Prefer a soft delete for a parent. Route the writes for one
parent and its children to one node, as `conflict-write-locality.md`
describes.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
