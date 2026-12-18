---
title: Replace a Document's Chunks When Its Text Changes
consequence: breaks
topology: distributed-caution
---

## Replace a Document's Chunks When Its Text Changes

Chunks copy their document's text. When the document changes, the old
chunks still match queries and return text that is no longer true. When
the document is deleted, its chunks remain unless something removes
them.

**Avoid:** update the document and leave the chunks

```sql
UPDATE documents
SET body = $2, updated_at = now()
WHERE id = $1;
```

**Use:** a trigger clears stale chunks when the text changes

```sql
CREATE TABLE documents (
    id bigint PRIMARY KEY,
    body text NOT NULL,
    updated_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE document_chunks (
    document_id bigint NOT NULL
        REFERENCES documents (id) ON DELETE CASCADE,
    chunk_index integer NOT NULL,
    content text NOT NULL,
    embedding vector(1536),
    PRIMARY KEY (document_id, chunk_index)
);

CREATE TABLE chunk_queue (
    document_id bigint PRIMARY KEY,
    queued_at timestamptz NOT NULL DEFAULT now()
);

CREATE FUNCTION queue_rechunk() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    DELETE FROM document_chunks WHERE document_id = NEW.id;
    INSERT INTO chunk_queue (document_id) VALUES (NEW.id)
        ON CONFLICT (document_id) DO UPDATE SET queued_at = now();
    RETURN NEW;
END;
$$;

CREATE TRIGGER documents_rechunk
    AFTER INSERT OR UPDATE OF body ON documents
    FOR EACH ROW
    EXECUTE FUNCTION queue_rechunk();
```

A worker reads `chunk_queue`, writes the new chunks, and embeds them
outside the write transaction. The `ON DELETE CASCADE` removes chunks
when a document is deleted.

Skip the work when the text did not change. Add a condition such as
`OLD.body IS DISTINCT FROM NEW.body` to a separate update trigger, or
compare a stored hash of the text.

pgEdge Vectorizer does this on its chunk tables. It skips an update that
leaves the text the same, deletes the chunks when the text becomes
`NULL` or empty, and removes a deleted row's chunks with a delete
trigger. To rebuild every chunk of a column, call
`pgedge_vectorizer.recreate_chunks()`, which deletes all existing chunks
first.

**On a multi-master cluster:** The trigger fires only on the node where
the application wrote the document, because Spock applies replicated
rows with `session_replication_role` set to `replica`. With
`spock.enable_ddl_replication` and `spock.include_ddl_repset` both on,
Spock adds every new table that has a primary key or a replica identity
index to the `default` replication set, `chunk_queue` included, so a
worker on every node would see the same queue rows. Remove the queue
table from replication with `spock.repset_remove_table('default',
'chunk_queue')` on each node, because each node keeps its own
replication set membership. Then only the node that wrote the document
does the work. Leave `document_chunks` in the replication set so its
rows reach every node.

Reference: [pgEdge Vectorizer API reference](https://github.com/pgEdge/pgedge-vectorizer/blob/main/docs/api_reference.md)
