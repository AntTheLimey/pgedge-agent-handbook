---
title: Fix search_path on SECURITY DEFINER Functions
consequence: breaks
topology: any
---

## Fix search_path on SECURITY DEFINER Functions

A `SECURITY DEFINER` function runs with its owner's rights. When it does not
fix its `search_path`, a caller who can create objects in a schema on the path
can add a table or function with a matching name. The function then uses the
caller's object with the owner's rights.

**Avoid:** the function uses the caller's search_path

```sql
CREATE FUNCTION app.close_account(account_id bigint)
RETURNS void
LANGUAGE sql
SECURITY DEFINER
AS $$
    UPDATE accounts SET closed_at = now() WHERE id = account_id;
$$;
```

**Use:** a fixed search_path, qualified names, limited EXECUTE

```sql
CREATE FUNCTION app.close_account(account_id bigint)
RETURNS void
LANGUAGE sql
SECURITY DEFINER
SET search_path = pg_catalog, pg_temp
AS $$
    UPDATE app.accounts SET closed_at = now() WHERE id = account_id;
$$;

REVOKE EXECUTE ON FUNCTION app.close_account(bigint) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION app.close_account(bigint) TO app_user;
```

List `pg_temp` last, so a temporary object cannot hide a real one. Qualify
every table and function name in the body with its schema. New functions are
executable by `PUBLIC` by default. Revoke that, and grant `EXECUTE` to the
roles that need it.

Use `SECURITY DEFINER` only when the caller must do something it cannot do
with its own rights. Otherwise use the default, `SECURITY INVOKER`.

Reference: [Postgres docs: CREATE FUNCTION, writing SECURITY DEFINER functions safely](https://www.postgresql.org/docs/current/sql-createfunction.html#SQL-CREATEFUNCTION-SECURITY)
