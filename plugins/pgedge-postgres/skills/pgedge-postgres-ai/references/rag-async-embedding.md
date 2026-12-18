---
title: Generate Embeddings Outside the Write Transaction
consequence: degrades
topology: distributed-caution
---

## Generate Embeddings Outside the Write Transaction

An embedding model call takes far longer than an insert and can fail or
hit a rate limit. Inside the transaction that writes the row, the call
holds the transaction's locks for its whole length, and a failed call
rolls back the user's data.

**Avoid:** a trigger calls the model during the insert

```sql
CREATE FUNCTION embed_on_insert() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    NEW.embedding := pgedge_vectorizer.generate_embedding(NEW.body);
    RETURN NEW;
END;
$$;

CREATE TRIGGER articles_embed
    BEFORE INSERT OR UPDATE OF body ON articles
    FOR EACH ROW EXECUTE FUNCTION embed_on_insert();
```

**Use:** write now, embed later in a background worker

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pgedge_vectorizer;

CREATE TABLE articles (
    id bigint PRIMARY KEY,
    body text NOT NULL
);

SELECT pgedge_vectorizer.enable_vectorization(
    source_table  := 'articles',
    source_column := 'body'
);
```

pgEdge Vectorizer needs `pgedge_vectorizer` in
`shared_preload_libraries` and a configured embedding provider. It adds
a trigger to the source table that splits the text into chunks and
queues them. Background workers take queue items, call the model in
batches and retry failures with backoff. The chunk rows hold no
embedding until a worker fills it in. Check progress in
`pgedge_vectorizer.queue_status` and errors in
`pgedge_vectorizer.failed_items`.

`pgedge_vectorizer.generate_embedding()` calls the model and waits for
the answer. Use it for the query text at search time, not for stored
rows.

Choose the model before you call `enable_vectorization`, because the
chunk table takes its dimension from the model when it is created,
unless you pass `embedding_dimension`. To
move to a model with a different dimension, call `disable_vectorization`
with `drop_chunk_table => TRUE`, then `enable_vectorization` again.

In your own pipeline, follow the same pattern: insert the row with a
`NULL` embedding. Let a worker select pending rows with `FOR UPDATE SKIP
LOCKED`, call the model outside any open transaction, and write the
embedding in a short new transaction.

**On a multi-master cluster:** Spock applies replicated rows with
`session_replication_role` set to `replica`, so a trigger in the default
`ENABLE` state fires only on the node where the application wrote the
row, and that node creates the chunks. Do not set the embedding trigger
to `ENABLE ALWAYS` or `ENABLE REPLICA`, or every node calls the model
for the same row. Before you run pgEdge Vectorizer on a cluster, read
the `dist-generate-embeddings-once` rule.

Reference: [pgEdge Vectorizer overview](https://github.com/pgEdge/pgedge-vectorizer/blob/main/docs/index.md)
