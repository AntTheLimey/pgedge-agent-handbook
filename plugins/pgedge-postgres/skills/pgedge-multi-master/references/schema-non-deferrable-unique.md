---
title: Make Primary Keys and Unique Constraints Non-Deferrable
consequence: breaks
topology: distributed-caution
---

## Make Primary Keys and Unique Constraints Non-Deferrable

Postgres checks a deferrable primary key or unique constraint with a
trigger, and that trigger does not fire while Spock applies a replicated
change. A replicated row that duplicates a deferrable key is written
anyway, with no error and no `spock.exception_log` row, and the table
then breaks its own constraint on every node. A table whose only key is a
deferrable primary key fares worse: automatic DDL replication creates it
on every node but adds it to no replication set, so none of its rows
replicate.

**Avoid:** a deferrable primary key

```sql
CREATE TABLE seat_bookings (
    booking_id bigint NOT NULL,
    seat_code  text NOT NULL,
    CONSTRAINT seat_bookings_pkey PRIMARY KEY (booking_id)
        DEFERRABLE INITIALLY DEFERRED
);
```

**Use:** an immediate primary key

```sql
CREATE TABLE seat_bookings (
    booking_id bigint NOT NULL,
    seat_code  text NOT NULL,
    CONSTRAINT seat_bookings_pkey PRIMARY KEY (booking_id)
);
```

To find deferrable keys and unique constraints in a schema:

```sql
SELECT conrelid::regclass AS table_name,
       conname            AS constraint_name,
       contype            AS constraint_type
FROM pg_constraint
WHERE contype IN ('p', 'u')
  AND condeferrable;
```

Postgres can change deferrability in place only for a foreign key. For a
primary key or a unique constraint, drop it and add it again in one
transaction:

```sql
BEGIN;
ALTER TABLE seat_bookings DROP CONSTRAINT seat_bookings_pkey;
ALTER TABLE seat_bookings
    ADD CONSTRAINT seat_bookings_pkey PRIMARY KEY (booking_id);
COMMIT;
```

The new constraint builds a new index, which locks the table while it
builds. A foreign key that references the old key blocks the drop; drop
the foreign key first and add it again after.

A deferrable index also cannot be a replica identity. Code that defers a
unique check to the end of a transaction, for example to swap two key
values, needs a new design before it runs on a cluster.

**On a multi-master cluster:** every key and unique constraint on a
replicated table must be immediate. Keep at least one non-deferrable unique
constraint on each table, and make it the primary key where you can.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
