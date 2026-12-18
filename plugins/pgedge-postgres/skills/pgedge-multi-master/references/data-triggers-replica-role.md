---
title: Leave Data-Changing Triggers as Origin-Only
consequence: breaks
topology: distributed-caution
---

## Leave Data-Changing Triggers as Origin-Only

The Spock apply worker runs with `session_replication_role` set to
`replica`. An ordinary trigger, created with plain `ENABLE`, does not fire
in that mode. A trigger set to `ENABLE REPLICA` or `ENABLE ALWAYS` does.
Spock already replicates the rows a trigger writes on the origin node. A
trigger that fires again during apply writes those rows a second time.

**Avoid:** an audit trigger that fires on the origin and again on every node

```sql
CREATE TABLE products (
    product_id bigint PRIMARY KEY,
    price      numeric(12, 2) NOT NULL
);

CREATE TABLE price_changes (
    change_id  uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    product_id bigint NOT NULL,
    old_price  numeric(12, 2),
    new_price  numeric(12, 2),
    changed_at timestamptz NOT NULL DEFAULT now()
);

CREATE FUNCTION log_price_change() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO price_changes (product_id, old_price, new_price)
    VALUES (NEW.product_id, OLD.price, NEW.price);
    RETURN NEW;
END;
$$;

CREATE TRIGGER products_price_audit
    AFTER UPDATE OF price ON products
    FOR EACH ROW EXECUTE FUNCTION log_price_change();

ALTER TABLE products ENABLE ALWAYS TRIGGER products_price_audit;
-- Each node adds its own audit row for every replicated update.
```

**Use:** the default mode, so the trigger fires only where the change began

```sql
ALTER TABLE products ENABLE TRIGGER products_price_audit;
```

The audit row from the origin node replicates like any other row.

Set `ENABLE ALWAYS` only for a trigger that must act on every node and
writes nothing that Spock also replicates, such as a trigger that clears
a node-local cache. Set `ENABLE REPLICA` only for a trigger
that should fire during apply and never for local writes.

To review trigger modes (`tgenabled`: `O` origin, `R` replica, `A` always,
`D` disabled):

```sql
SELECT tgrelid::regclass AS table_name, tgname, tgenabled
FROM pg_trigger
WHERE NOT tgisinternal
ORDER BY 1, 2;
```

The initial data copy for a new subscription also runs in `replica` mode.

**On a multi-master cluster:** keep triggers that write data in the default
origin mode. Review every `ENABLE REPLICA` and `ENABLE ALWAYS` trigger
before you add its table to replication.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
