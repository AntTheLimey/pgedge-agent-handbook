---
title: Match Encoding and Versions, and Replicate One Database at a Time
consequence: breaks
topology: distributed-caution
---

## Match Encoding and Versions, and Replicate One Database at a Time

Spock replicates one database per setup. Each database you replicate
needs its own nodes and subscriptions. Every node must use the same
database encoding. Mixed Postgres major versions can work, but only as a
short step, such as during an upgrade.

**Avoid:** nodes created with different encodings

```sql
-- Node 1
CREATE DATABASE shop ENCODING 'UTF8' TEMPLATE template0;

-- Node 2
CREATE DATABASE shop ENCODING 'LATIN1' TEMPLATE template0;
```

**Use:** the same encoding on every node

```sql
-- Every node
CREATE DATABASE shop ENCODING 'UTF8' TEMPLATE template0;
```

To compare nodes, run on each one:

```sql
SELECT current_database(),
       pg_encoding_to_char(encoding) AS encoding,
       current_setting('server_version') AS server_version
FROM pg_database
WHERE datname = current_database();
```

Spock accepts any encoding, as long as every node uses the same one.
UTF-8 is the common choice. Between different encodings,
`spock.sub_create` succeeds, but the subscription stays `down`: the
worker fails at each start with "expected_encoding ... must be unset or
match server_encoding".

Versions:

- Different minor versions of one major version make no difference.
- Across major versions, send changes from the older version to the
  newer one where you can. Postgres keeps backward compatibility better
  than forward compatibility.
- The initial schema copy works only between equal versions, or from a
  lower version to a higher one.
- Do not plan to run mixed major versions for long.

Do not run Spock and native Postgres logical replication subscriptions on
the same database. Spock's own 16-bit node ID, which records each
commit's origin, can overlap with the origin IDs that native logical
replication uses, which makes the origin of a row unclear.

**On a multi-master cluster:** give every node the same encoding. Run the
same major version on every node in steady state. Use Spock as the only
logical replication on the database. Set up each replicated database on
its own.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
