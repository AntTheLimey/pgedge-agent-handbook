---
title: Declare Constraints in the Database
consequence: breaks
topology: distributed-caution
---

## Declare Constraints in the Database

A rule that lives only in application code is skipped by every other
writer: a script, a second service or a manual fix. Declare `NOT NULL`,
`CHECK` and foreign key constraints on the table, so Postgres rejects a bad
row at write time.

**Avoid:** no constraints, the application is trusted

```sql
CREATE TABLE order_lines (
    id bigint PRIMARY KEY,
    order_id bigint,
    quantity integer,
    unit_price numeric(12, 2)
);
```

**Use:** the table states its own rules

```sql
CREATE TABLE order_lines (
    id bigint PRIMARY KEY,
    order_id bigint NOT NULL REFERENCES orders (id),
    quantity integer NOT NULL CHECK (quantity > 0),
    unit_price numeric(12, 2) NOT NULL CHECK (unit_price >= 0)
);

CREATE INDEX order_lines_order_id_idx ON order_lines (order_id);
```

Name a constraint when you expect to drop or validate it later, such as
`CONSTRAINT order_lines_quantity_positive CHECK (quantity > 0)`. Add a
constraint to an existing large table with the steps in the rule
`ddl-constraints-not-valid`.

**On a multi-master cluster:**

A `NOT NULL` or `CHECK` constraint tests one row, so it behaves the same on
every node. A rule that compares rows does not. Spock does not enforce
foreign keys when it applies replicated changes, so a child row can arrive
on a node where its parent was deleted. An exclusion constraint compares a
new row only with the rows already on the same node, so two nodes can each
accept rows that overlap. The replicated row then fails on apply. By
default, Spock finds conflicting rows through the primary key or replica
identity, so a replicated row that breaks a second unique constraint also
fails. With the
default `spock.exception_behaviour` of `transdiscard`, the receiving node
discards the failed transaction and records it in `spock.exception_log`.
Read the `dist-` rules before you add a unique or exclusion constraint.
For the full treatment, use the pgedge-multi-master skill.

Reference: [Postgres docs: Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html)
