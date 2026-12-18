---
title: Cache Model Answers by Meaning With a Strict Threshold
consequence: breaks
topology: any
---

## Cache Model Answers by Meaning With a Strict Threshold

An exact-match cache misses a question asked in other words. The
`pg_semantic_cache` extension stores each result with its question's
embedding, and a lookup returns a stored result whose question is close
enough in cosine similarity.

A low threshold returns answers to questions that only look alike: worse
than a miss, because the user gets a wrong answer with no sign it came
from the cache.

**Avoid:** a loose threshold on data that must be current

```sql
SELECT found, result_data
FROM semantic_cache.get_cached_result(
    query_embedding      := $1,
    similarity_threshold := 0.80,
    max_age_seconds      := NULL
);
```

**Use:** start at 0.95 and bound the age

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_semantic_cache;

SELECT semantic_cache.init_schema();

SELECT found, result_data, similarity_score
FROM semantic_cache.get_cached_result(
    query_embedding      := $1,
    similarity_threshold := 0.95,
    max_age_seconds      := 3600
);
```

Pass the embedding as text: `'[0.1, 0.2, ...]'`. On a miss (`found` is
false), call the model and store the answer with
`semantic_cache.cache_query()`.

The extension's guidance: start at 0.95. If the hit rate is too low,
lower it toward 0.92. If hits return answers to different questions,
raise it toward 0.97. Values below 0.85 are too loose.

Cache a result that is costly to produce, asked often in similar words,
and can be slightly stale. Do not cache results that must be current, or
one-off questions. Do not cache answers that differ by user: a lookup
matches on the question embedding alone, not by tag, so one user can
receive another user's answer.

The cache defaults to 1536 dimensions. For another model size, call
`semantic_cache.set_vector_dimension()` then
`semantic_cache.rebuild_index()` right after `init_schema()`. A rebuild
clears all cached data.

`pg_semantic_cache` is a beta pgEdge Labs project. Check its current
release before you depend on it.

Reference: [pg_semantic_cache overview](https://github.com/pgEdge/pg_semantic_cache/blob/main/docs/index.md)
