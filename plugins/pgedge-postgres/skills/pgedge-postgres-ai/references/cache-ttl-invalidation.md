---
title: Give Every Cache Entry a TTL and Tags for Invalidation
consequence: breaks
topology: distributed-caution
---

## Give Every Cache Entry a TTL and Tags for Invalidation

A cached answer is correct only while its source data is unchanged. An
entry without a chosen time to live (TTL) gets one hour, whatever the
data: a `NULL` or omitted `ttl_seconds` means 3600 seconds. An entry with
no tag goes only when it expires or the cache is cleared. Expired
entries stay in the table until evicted.

**Avoid:** the default TTL and no tags

```sql
SELECT semantic_cache.cache_query(
    query_text      := $1,
    query_embedding := $2,
    result_data     := $3::jsonb
);
```

**Use:** a TTL that fits the data, and tags for the source tables

```sql
SELECT semantic_cache.cache_query(
    query_text      := $1,
    query_embedding := $2,
    result_data     := $3::jsonb,
    ttl_seconds     := 1800,
    tags            := ARRAY['orders', 'llm-answers']
);

-- After a change to the orders data:
SELECT semantic_cache.invalidate_cache(tag := 'orders');

-- On a schedule, such as every 15 minutes:
SELECT semantic_cache.evict_expired();
```

Set the TTL by how fast the source data changes. The extension's
examples: 60 seconds for real-time data, 1800 for dashboards, 7200 for
model answers on slowly changing data. The maximum is one year
(31536000); `0` expires the entry at once. No entry lives for ever.

Lookups skip expired entries. Run `semantic_cache.evict_expired()` on a
schedule to remove them from the table. `semantic_cache.auto_evict()`
applies the eviction policy (`lru`, `lfu` or `ttl`) set in
`semantic_cache.cache_config`.

Tag each entry with the tables or topics its answer depends on. When
that data changes, invalidate by tag. `invalidate_cache` also accepts a
`LIKE` pattern on the question text, which is less precise than a tag.

**On a multi-master cluster:** `CREATE EXTENSION pg_semantic_cache`
creates the cache tables from its install script. With
`spock.enable_ddl_replication` on, Spock replicates the `CREATE
EXTENSION` and each node runs the script itself. With it off, run
`CREATE EXTENSION` on every node. Spock adds no table an extension
script creates to a replication set, so each node keeps a separate
cache. Call `invalidate_cache` and `evict_expired` on every node. Do not
add the cache tables to a replication set: every lookup updates the one
`semantic_cache.cache_metadata` row that counts hits and misses, Spock
resolves concurrent updates to one row on two nodes with
`last_update_wins` by default so replicated counters lose updates, and
the `bigserial` keys of `cache_entries` and `cache_access_log` can
collide between nodes.

Reference: [pg_semantic_cache invalidate_cache](https://github.com/pgEdge/pg_semantic_cache/blob/main/docs/functions/invalidate_cache.md)
