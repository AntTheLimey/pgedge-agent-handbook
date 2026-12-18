---
title: Set Sequences Before the Target Takes Writes
consequence: breaks
topology: distributed-caution
---

## Set Sequences Before the Target Takes Writes

Native logical replication copies the rows in a `serial` or identity
column but does not keep the sequence behind that column current. On the
target, each sequence keeps its value from when the schema was loaded,
so the first insert after cutover can take an existing value and fail on
the primary key.

**Avoid:** switching the application with stale sequences

```sql
-- On the target, after a logical replication move
SELECT max(order_id) FROM orders;   -- 48211
SELECT nextval('orders_order_id_seq');   -- 1
-- The next INSERT INTO orders fails with a duplicate key error.
```

**Use:** copying each sequence's value from the source after writes stop

```sql
-- On the source, after writes stop. The output is SQL to run on the target.
SELECT format('SELECT setval(%L, %s, true);',
              format('%I.%I', schemaname, sequencename),
              last_value)
FROM pg_sequences
WHERE last_value IS NOT NULL
ORDER BY schemaname, sequencename;
```

Generate the statements only after writes stop on the source. A value
read earlier falls behind as soon as the next insert runs.

When you cannot read the source, set each owned sequence past the
largest value in its column instead:

```sql
-- On the target. The output is SQL to run on the target.
SELECT format('SELECT setval(%L, coalesce((SELECT max(%I) FROM %s), 0) + 1, false);',
              s.oid::regclass, a.attname, t.oid::regclass)
FROM pg_class s
JOIN pg_depend d
  ON d.classid = 'pg_class'::regclass
 AND d.objid = s.oid
 AND d.refclassid = 'pg_class'::regclass
 AND d.deptype IN ('a', 'i')
JOIN pg_class t ON t.oid = d.refobjid
JOIN pg_attribute a ON a.attrelid = t.oid AND a.attnum = d.refobjsubid
WHERE s.relkind = 'S';
```

This fallback assumes an ascending sequence. It can reissue a value the
source used for a row that was later deleted.

A dump and restore carries sequence values in its `data` section. This
step matters for logical replication moves, and for any write that
reaches the source after the dump.

On Postgres 19, `ALTER SUBSCRIPTION ... REFRESH SEQUENCES`
resynchronizes the sequences a subscription already knows about. It
needs a source on Postgres 19 or later.

A test insert takes a sequence value even when its transaction rolls
back. A sequence that moves between two readings may reflect a test, not
a lost row.

**On a multi-master cluster:** Ordinary sequences on several nodes hand
out overlapping values. Convert key sequences to Snowflake sequences
before you add a second node. See `ready-sequences-to-snowflake`.

Reference: [Postgres: Logical Replication Restrictions](https://www.postgresql.org/docs/current/logical-replication-restrictions.html)
