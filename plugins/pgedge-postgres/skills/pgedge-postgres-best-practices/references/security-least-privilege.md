---
title: Connect the Application with a Least-Privilege Role
consequence: breaks
topology: any
---

## Connect the Application with a Least-Privilege Role

An application that connects as a superuser or as the owner of its tables
can drop tables, read every schema and turn off row-level security. Give
the application a role that can do only what the application does.

**Avoid:** the application connects as the owner

```sql
-- The migration role owns the tables, and the application uses it too.
CREATE ROLE app_owner LOGIN PASSWORD '<password>';
ALTER TABLE orders OWNER TO app_owner;
```

**Use:** separate roles for migrations and for the application

```sql
CREATE ROLE app_migrator LOGIN PASSWORD '<password>';
CREATE ROLE app_user LOGIN PASSWORD '<password>';

CREATE SCHEMA app AUTHORIZATION app_migrator;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;

GRANT USAGE ON SCHEMA app TO app_user;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA app
    TO app_user;
GRANT USAGE ON ALL SEQUENCES IN SCHEMA app TO app_user;

-- Applies to tables that app_migrator creates later.
ALTER DEFAULT PRIVILEGES FOR ROLE app_migrator IN SCHEMA app
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_user;
ALTER DEFAULT PRIVILEGES FOR ROLE app_migrator IN SCHEMA app
    GRANT USAGE ON SEQUENCES TO app_user;
```

Grant only the commands each table needs. An audit table can get `INSERT` and
`SELECT` without `UPDATE` or `DELETE`. A reporting role can get `SELECT` alone.
In a database upgraded from Postgres 14 or earlier, every role can still create
objects in the `public` schema, and the `REVOKE` closes that.

Never put a real password in a migration file. Use a placeholder and set
the password outside version control.

Reference: [Postgres docs: Privileges](https://www.postgresql.org/docs/current/ddl-priv.html)
