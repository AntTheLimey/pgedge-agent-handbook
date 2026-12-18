---
title: Pick Column Types That Store Values Exactly
consequence: breaks
topology: any
---

## Pick Column Types That Store Values Exactly

A wrong column type causes defects that appear late: money that rounds,
times that shift by an hour, or an `integer` key that runs out. Changing a
type on a large table later rewrites the table.

**Avoid:** types that lose precision or meaning

```sql
CREATE TABLE payments (
    id integer PRIMARY KEY,
    customer_name varchar(50) NOT NULL,
    country_code char(2) NOT NULL,
    amount double precision NOT NULL,
    paid_at timestamp NOT NULL
);
```

**Use:** types that hold the value as written

```sql
CREATE TABLE payments (
    id bigint PRIMARY KEY,
    customer_name text NOT NULL,
    country_code text NOT NULL CHECK (country_code ~ '^[A-Z]{2}$'),
    amount numeric(12, 2) NOT NULL,
    paid_at timestamptz NOT NULL
);
```

Choices:

- Use `text` for strings. Postgres stores `text` and `varchar(n)` the same
  way, and neither is faster. When the business rule sets a length limit,
  state it with a `CHECK` constraint, which you can change without a type
  change. Avoid `char(n)`, which pads with spaces and is usually the
  slowest of the three.
- Use `timestamptz` for points in time. Postgres stores the value in UTC
  and converts it to the session time zone on output. A plain `timestamp`
  stores no zone, so the same value means different instants to clients in
  different zones.
- Use `numeric` for money and other exact decimals. `real` and
  `double precision` are inexact and can round sums. Avoid the `money`
  type, because its output depends on the `lc_monetary` setting.
- Use `bigint` for keys and counters that can grow. `integer` stops at
  2147483647.
- Use `boolean` for flags, `uuid` for UUIDs and `jsonb` for JSON
  documents, not `text`.

Reference: [Postgres docs: Character Types](https://www.postgresql.org/docs/current/datatype-character.html)
