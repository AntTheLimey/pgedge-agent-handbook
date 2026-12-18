---
title: Keep Unique Constraints Non-Deferrable and Few
consequence: breaks
topology: distributed-caution
---

## Keep Unique Constraints Non-Deferrable and Few

Spock checks each replicated insert for a conflicting local row, by
default through the replica identity index, normally the primary key. A
deferrable primary key or unique constraint takes no part in that check,
and Postgres's own check for it, a trigger, does not fire while Spock
applies. A duplicate on it is written silently on every node. A table
whose only key is a deferrable primary key joins no replication set
under automatic DDL replication, so none of its rows replicate. A row
that matches no primary key but breaks a second, immediate unique
constraint fails to apply instead. With the default
`spock.exception_behaviour`, `transdiscard`, the receiving node discards
the whole transaction and logs it in `spock.exception_log`.

**Avoid:** a deferrable key, and a second unique constraint on the same table

```sql
CREATE TABLE customer_accounts (
    account_id    bigint PRIMARY KEY DEFERRABLE INITIALLY DEFERRED,
    email_address text NOT NULL UNIQUE,
    created_at    timestamptz NOT NULL DEFAULT now()
);
```

**Use:** finding both patterns, then replacing the deferrable key

```sql
-- Deferrable primary key and unique constraints
SELECT con.conrelid::regclass AS table_name,
       con.conname,
       con.contype
FROM pg_constraint con
WHERE con.contype IN ('p', 'u')
  AND con.condeferrable
ORDER BY 1, 2;

-- Tables with more than one unique index
SELECT ix.indrelid::regclass AS table_name,
       count(*) AS unique_indexes,
       array_agg(ix.indexrelid::regclass) AS index_names
FROM pg_index ix
JOIN pg_class c ON c.oid = ix.indrelid
WHERE ix.indisunique
  AND c.relkind = 'r'
  AND c.relnamespace NOT IN ('pg_catalog'::regnamespace,
                             'information_schema'::regnamespace)
GROUP BY ix.indrelid
HAVING count(*) > 1
ORDER BY 2 DESC;

-- Replace a deferrable primary key with a non-deferrable one
CREATE UNIQUE INDEX CONCURRENTLY customer_accounts_account_id_key
    ON customer_accounts (account_id);
ALTER TABLE customer_accounts
    DROP CONSTRAINT customer_accounts_pkey,
    ADD CONSTRAINT customer_accounts_pkey
        PRIMARY KEY USING INDEX customer_accounts_account_id_key;
```

A constraint added with `USING INDEX` is not deferrable unless you say
so. Before you drop the old key, drop any foreign key that references
it, and add the foreign key back afterward.

For a table with more than one unique index, decide whether each
secondary unique constraint is still needed.

**On a multi-master cluster:** Make every primary key and unique
constraint non-deferrable. Where a table must keep a second unique
constraint, keep writes that can conflict on it on one node. The
`spock.check_all_uc_indexes` setting makes Spock also search every
other non-deferrable unique index for the conflicting row, partial
indexes included. Spock documents that setting as experimental. Spock
does not replicate `CREATE INDEX CONCURRENTLY`. When the table is
already on a cluster with automatic DDL replication on, build the
unique index on every node before you run the `ALTER TABLE`.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
