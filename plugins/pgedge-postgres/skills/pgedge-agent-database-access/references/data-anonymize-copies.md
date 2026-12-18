---
title: Give Non-Production Agents an Anonymized Copy
consequence: breaks
topology: distributed-caution
---

## Give Non-Production Agents an Anonymized Copy

A coding or test agent rarely needs real customer data. A plain copy of
production keeps every email address, phone number and tax ID, and the agent
reads them into its context. Anonymize the personal columns in the copy before
any agent connects to it.

**Avoid:** an exact copy of production, open to the agent

```sql
CREATE TABLE customers (
    customer_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email       text NOT NULL,
    phone       text,
    tax_id      text,
    region      text NOT NULL
);

-- shop_dev was restored from a production backup, unchanged.
GRANT SELECT ON customers TO dev_agent;
```

**Use:** anonymize the copy, then grant, then check

```yaml
# pgedge-anonymizer configuration: connection details without a password,
# and the personal columns to replace.
database:
  host: dev-db.internal
  port: 5432
  database: shop_dev
  user: anonymizer

columns:
  - column: public.customers.email
    pattern: EMAIL
  - column: public.customers.phone
    pattern: US_PHONE
  - column: public.customers.tax_id
    pattern: US_SSN
```

```sql
-- After the anonymizer run commits, grant the agent its access.
GRANT SELECT ON customers TO dev_agent;

-- Spot-check that known production values are gone.
SELECT count(*) AS real_emails_left
FROM customers
WHERE email LIKE '%@yourcompany.example';
```

pgEdge Anonymizer is a command-line tool that replaces personal data in
named columns with realistic fake values. It:

- offers more than 100 built-in patterns, and custom patterns.
- replaces the same input with the same output within one run.
- follows `ON UPDATE CASCADE` foreign keys and processes columns in
  dependency order.
- commits all changes in one transaction, or rolls them all back.

You cannot undo anonymization. The tool is meant for development data, not
production. Run it only on a copy. Keep a backup of the source. List every
personal column, because a column you leave out keeps its real values. Run the
tool with only the privileges it needs.

Anonymization does not replace the role and grant rules for production agents.

**On a multi-master cluster:** the anonymizer changes data with ordinary
`UPDATE` statements, which Spock replicates to every other node for tables in a
replication set. Never run the anonymizer on a node of a production cluster.
Run it on a standalone copy that replicates to nothing.

Reference: [pgEdge Anonymizer](https://github.com/pgEdge/pgedge-anonymizer/blob/main/docs/index.md)
