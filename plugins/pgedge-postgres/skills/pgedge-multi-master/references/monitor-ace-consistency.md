---
title: Confirm That Nodes Match with ACE After Any Incident
consequence: hygiene
topology: distributed-caution
---

## Confirm That Nodes Match with ACE After Any Incident

A multi-master cluster is eventually consistent. A node failure, a network
split, a discarded transaction or a skipped LSN can leave nodes with
different rows. Spock does not compare nodes for you. ACE, the Active
Consistency Engine, compares tables across nodes and repairs the
differences.

**Avoid:** row counts as proof that nodes match

```sql
-- Run on each node and compare.
SELECT count(*) FROM orders;
-- Equal counts can hide rows with different values.
```

**Use:** compare row contents by key, which is what ACE does

```sql
-- ACE splits each table into ranges of primary key values, hashes each
-- range on every node, and compares the hashes. Equal hashes mean the
-- range almost certainly matches. The idea, for one range:
SELECT md5(string_agg(o::text, ',' ORDER BY order_id))
FROM orders AS o
WHERE order_id BETWEEN 1 AND 100000;
```

ACE offers these checks, each run by an operator:

| Check | Use it for |
| --- | --- |
| Table diff | One table, when you suspect a problem there |
| Replication set diff | Every table in one replication set |
| Schema diff | Objects that differ between nodes |
| Spock diff | Spock settings and metadata that differ between nodes |

After a diff, ACE can repair a table from a node you choose as the source
of truth. Follow this order:

1. Run a diff and read the report.
2. Run the repair as a dry run first.
3. On tables where a delete would be costly, repair with inserts and
   updates only.
4. Run the diff again to confirm the repair.

For very large tables, ACE can keep Merkle trees so that later compares
read less data.

A table diff needs a primary key on the table, because ACE splits and
hashes by key (see `schema-primary-key-or-replica-identity.md`).

Use ACE after a node rejoins, after rows appear in `spock.exception_log`,
after a call to `spock.sub_alter_skiplsn`, and on a schedule for
important tables.

**On a multi-master cluster:** do not assume that nodes match after an
incident. Compare them with ACE, repair from a known good node, and
compare again.

Reference: [ACE overview](https://github.com/pgEdge/ace/blob/main/docs/index.md)
