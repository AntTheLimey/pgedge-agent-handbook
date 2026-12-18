---
title: Audit the Statement Classes You Need, Not Everything
consequence: hygiene
topology: distributed-caution
---

## Audit the Statement Classes You Need, Not Everything

`log_statement = all` lacks the detail an audit usually needs, and
pgaudit adds it. Logging every class can produce log files many times
the size of the data written, and even a moderate insert rate then adds
noticeable latency.

**Avoid:** every class, every relation and every parameter

```ini
# postgresql.conf
shared_preload_libraries = 'pgaudit'
pgaudit.log = 'all'
pgaudit.log_relation = on
pgaudit.log_parameter = on
```

**Use:** session audit for schema and privilege changes, without
catalog noise

```ini
# postgresql.conf
shared_preload_libraries = 'pgaudit'
pgaudit.log = 'ddl, role'
pgaudit.log_catalog = off
pgaudit.role = 'auditor'
```

```sql
CREATE EXTENSION pgaudit;

CREATE ROLE auditor NOLOGIN;
GRANT SELECT, UPDATE ON payment_cards TO auditor;
```

pgaudit must be in `shared_preload_libraries`, or it raises an error at
load and audits nothing. `pgaudit.log` defaults to `none`. Its classes
are `read`, `write`, `function`, `role`, `ddl`, `misc`, `misc_set` and
`all`, and a leading `-` removes a class from the list.

Use object audit logging for the tables an auditor cares about. With
`pgaudit.role` set, pgaudit logs a statement on a table when that role
holds the matching privilege on it, so the grants above audit only reads
and updates of `payment_cards`. Object audit logging covers `SELECT`,
`INSERT`, `UPDATE` and `DELETE` only.

`pgaudit.log_catalog = off` skips statements that touch only
`pg_catalog`, which client tools issue constantly. Leave
`pgaudit.log_parameter` off unless the audit needs bound values, which
can include sensitive data. Measure log volume and latency
under load before you enable a class in production.

pgEdge Enterprise Postgres packages pgaudit.

**On a multi-master cluster:** Each Spock node is its own instance with
its own log. Set the same pgaudit settings on every node. A session is
audited on the node it connects to, so collect the audit log from every
node. List `spock` and `pgaudit` together in
`shared_preload_libraries`. Leave `spock.apply_change_logging` at `none`
in normal operation. Its other values log every applied change, so log
volume grows with the replicated workload.

Reference: [pgaudit](https://github.com/pgaudit/pgaudit)
