---
title: Grant Sensitive Tables Column by Column
consequence: breaks
topology: distributed-caution
---

## Grant Sensitive Tables Column by Column

A table-level `SELECT` grant covers every column, including columns added
later. Revoking one column afterward does not help, because Postgres lets a
role read a column when it holds the privilege on the column or on the whole
table. For a table with sensitive columns, grant the agent only the columns it
needs. Give it no table-level grant.

**Avoid:** a table grant, then a column revoke that changes nothing

```sql
CREATE TABLE employees (
    employee_id   bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    full_name     text NOT NULL,
    department    text NOT NULL,
    salary_cents  bigint NOT NULL,
    tax_id        text NOT NULL,
    hired_on      date NOT NULL
);

GRANT SELECT ON employees TO hr_agent;
-- The table-level grant still covers these columns.
REVOKE SELECT (salary_cents, tax_id) ON employees FROM hr_agent;
```

**Use:** no table grant, and a column list

```sql
REVOKE SELECT ON employees FROM hr_agent;
REVOKE SELECT ON employees FROM PUBLIC;

GRANT SELECT (employee_id, full_name, department, hired_on)
    ON employees TO hr_agent;

-- Check one sensitive column.
SELECT has_column_privilege('hr_agent', 'employees', 'tax_id', 'SELECT')
    AS can_read_tax_id;
```

With column grants in place, the agent's `SELECT *` on the table fails with a
permission error. Tell the agent to name its columns. Never widen the grant to
work around the error, which is the intended result.

A new column gets no agent grant until you add one, the safe default for a
table that may gain more sensitive columns.

Use a view from [role-restricted-views](role-restricted-views.md) when the
agent must also see fewer rows. A view also suits a computed form of a
column, such as the last four characters of `tax_id`. Use column grants
when the agent reads the table directly and only some columns are
sensitive.

**On a multi-master cluster:** when `spock.enable_ddl_replication` is
`on`, Spock replays `GRANT` and `REVOKE` statements on the other nodes.
The agent role must already exist on every node. With automatic DDL
replication off, run the statements on each node. Run the
`has_column_privilege` check on each node, which also confirms that the
`REVOKE` took effect there.

Reference: [Postgres GRANT](https://www.postgresql.org/docs/current/sql-grant.html)
