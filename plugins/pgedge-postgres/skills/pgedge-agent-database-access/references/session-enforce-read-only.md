---
title: Treat a Read-Only Setting as a Default, Not a Boundary
consequence: breaks
topology: distributed-caution
---

## Treat a Read-Only Setting as a Default, Not a Boundary

`default_transaction_read_only = on` makes each new transaction read-only, and
`ALTER ROLE ... SET` makes that the default for every session of the role. It
is still only a default, which the connected role can change with `SET` or `SET
TRANSACTION READ WRITE`. An agent steered into writing can turn the setting off
first. Back the setting with revoked privileges. Where you need read-only
sessions enforced for a role, also use the pgEdge SafeSession extension.

**Avoid:** a role default is the only thing stopping writes

```sql
CREATE TABLE refunds (
    refund_id    bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    order_id     bigint NOT NULL,
    amount_cents bigint NOT NULL,
    issued_at    timestamptz NOT NULL DEFAULT now()
);

GRANT SELECT, INSERT, UPDATE ON refunds TO support_agent;
ALTER ROLE support_agent SET default_transaction_read_only = on;

-- The agent can undo it in its own session:
-- SET default_transaction_read_only = off;
-- INSERT INTO refunds (order_id, amount_cents) VALUES (1, 100000);
```

**Use:** no write privileges, then the setting as a second layer

```sql
REVOKE INSERT, UPDATE, DELETE, TRUNCATE ON refunds FROM support_agent;
GRANT SELECT ON refunds TO support_agent;

ALTER ROLE support_agent SET default_transaction_read_only = on;

-- With SafeSession loaded, a superuser lists the role as restricted.
ALTER SYSTEM SET pgedge_safesession.roles = 'support_agent';
SELECT pg_reload_conf();
```

Revoked privileges are the boundary that the agent cannot undo from its
own session. The role setting adds a layer that catches accidents.

SafeSession is a pgEdge extension that restricts listed roles to read-only
operations. It needs `pgedge_safesession` in `shared_preload_libraries`,
and Postgres 14 or later. Its settings are `SUSET` parameters, so only a
superuser can change them. Do not change `shared_preload_libraries` or
`ALTER SYSTEM` on a server unless you have been asked to configure it.

For a session of a listed role, or of a member of one, SafeSession:

- blocks `INSERT`, `UPDATE`, `DELETE` and `MERGE`, including writes inside
  a common table expression.
- blocks DDL, `GRANT`, `REVOKE`, `COPY FROM` and `COPY TO PROGRAM`.
- blocks any attempt to relax `transaction_read_only` or
  `default_transaction_read_only`, while still allowing a client to set
  them to `on`.
- blocks volatile functions in untrusted languages, and volatile built-in
  functions that are not on its allow-list of harmless ones. A superuser
  can turn this off with `pgedge_safesession.block_c_functions`.
- checks the session user, so `SET ROLE` and `SECURITY DEFINER`
  functions do not escape the restriction.
- forces the transaction read-only on every statement.

SafeSession 1.1 never restricts a superuser, even one that is a member
of a listed role. Set the roles list in the server configuration, not with a
session `SET`, because `DISCARD ALL` or `RESET ALL` would undo a session
value.

**On a multi-master cluster:** SafeSession and Spock both install
executor, utility and planner hooks. The SafeSession documentation states
that the hooks chain correctly, and that the combination has not been
exhaustively tested. Test the restricted role on a cluster node before you
depend on it there. Set `pgedge_safesession.roles` on every node,
because it is a server setting and Spock never replicates `ALTER SYSTEM`.
When `spock.enable_ddl_replication` is `on`, Spock replays `ALTER ROLE
... SET` on the other nodes. When it is `off`, run the statement on each
node. Read the role default on each node with `SELECT * FROM
pg_db_role_setting`.

Reference: [Postgres client connection defaults](https://www.postgresql.org/docs/current/runtime-config-client.html)
