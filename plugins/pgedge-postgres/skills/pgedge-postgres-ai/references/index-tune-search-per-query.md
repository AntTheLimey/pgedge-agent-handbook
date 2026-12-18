---
title: Set ef_search or probes Per Query With SET LOCAL
consequence: degrades
topology: any
---

## Set ef_search or probes Per Query With SET LOCAL

An HNSW scan keeps a candidate list of `hnsw.ef_search` rows
(default 40) and cannot return more, so with the default, `LIMIT 100`
returns at most 40 rows. An IVFFlat scan reads `ivfflat.probes` lists
(default 1). Higher values give better recall and slower queries.

**Avoid:** a LIMIT larger than the candidate list

```sql
SELECT id
FROM articles
ORDER BY embedding <=> $1::vector(1536)
LIMIT 100;
```

**Use:** raise the setting for this transaction only

```sql
BEGIN;
SET LOCAL hnsw.ef_search = 200;

SELECT id
FROM articles
ORDER BY embedding <=> $1::vector(1536)
LIMIT 100;
COMMIT;
```

Keep `hnsw.ef_search` at least as large as the `LIMIT`. For IVFFlat,
use `SET LOCAL ivfflat.probes = 10` in the same way.

`SET LOCAL` ends with the transaction. A plain `SET` stays for the rest
of the session and slows every later vector query in it.

To measure recall, compare the result with the exact result of the same
query under `SET LOCAL enable_indexscan = off`.

Reference: [pgvector HNSW Query Options](https://github.com/pgvector/pgvector#query-options)
