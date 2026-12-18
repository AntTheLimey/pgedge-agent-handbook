---
title: Make Counters and Balances Delta-Apply Columns
consequence: breaks
topology: distributed-caution
---

## Make Counters and Balances Delta-Apply Columns

A balance changed on two nodes at once is a conflict, and with
last-update-wins one change overwrites the other: two withdrawals of 100
from a balance of 1000 leave 900, not 800. With a delta-apply column,
Spock applies the change in the value, not the new value.

**Avoid:** a plain balance column, changed on several nodes

```sql
CREATE TABLE wallets (
    wallet_id bigint PRIMARY KEY,
    balance   numeric(14, 2)
);

-- Node 1 and node 2 each run this at the same time.
UPDATE wallets SET balance = balance - 100 WHERE wallet_id = 1;
```

**Use:** a NOT NULL delta-apply column

```sql
CREATE TABLE wallets (
    wallet_id bigint PRIMARY KEY,
    balance   numeric(14, 2) NOT NULL DEFAULT 0
);

ALTER TABLE wallets ALTER COLUMN balance
    SET (log_old_value = true, delta_apply_function = spock.delta_apply);
```

With these options, each update writes the old value to the WAL, and the
receiving node adds the difference between new and old to its own current
value.

A delta-apply column must be `NOT NULL`. The apply worker does not check
the local value for `NULL` before it adds the difference, and when the old
value arrives as `NULL`, Spock writes the plain new value instead of
adding. Set `NOT NULL` before you set the options:

```sql
UPDATE wallets SET balance = 0 WHERE balance IS NULL;
ALTER TABLE wallets ALTER COLUMN balance SET NOT NULL;
```

`spock.delta_apply` has versions for `smallint`, `integer`, `bigint`,
`real`, `double precision`, `numeric` and `money`.

A delta-apply column adds up changes but enforces no rule across nodes:
two nodes can each allow a withdrawal that together take the balance below
zero. If a balance must never go negative, route the writes for that row
to one node.

**On a multi-master cluster:** use a delta-apply column for every counter,
quantity or balance that more than one node changes. Keep the column
`NOT NULL`.

Reference: [Spock conflicts](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/conflicts.md)
