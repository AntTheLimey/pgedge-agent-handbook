---
title: Generate Each Embedding on One Node Only
consequence: breaks
topology: distributed-caution
---

## Generate Each Embedding on One Node Only

On a multi-master cluster, a row written on one node soon exists on
every node. If a worker on each node looks for rows with no embedding,
every node calls the model for the same new row and updates it. Spock
must then resolve the conflicting updates, and you pay for the call once
per node.

**Avoid:** every node embeds every pending row

```sql
SELECT id, body
FROM articles
WHERE embedding IS NULL
ORDER BY id
LIMIT 50
FOR UPDATE SKIP LOCKED;
```

**Use:** each node embeds only the rows written on it

```sql
CREATE TABLE articles (
    id bigint PRIMARY KEY,
    body text NOT NULL,
    origin_node name NOT NULL,
    embedding vector(1536)
);

CREATE FUNCTION set_origin_node() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    NEW.origin_node := (SELECT node_name FROM spock.node_info());
    RETURN NEW;
END;
$$;

CREATE TRIGGER articles_origin_node
    BEFORE INSERT ON articles
    FOR EACH ROW EXECUTE FUNCTION set_origin_node();

SELECT id, body
FROM articles
WHERE embedding IS NULL
  AND origin_node = (SELECT node_name FROM spock.node_info())
ORDER BY id
LIMIT 50
FOR UPDATE SKIP LOCKED;
```

The trigger fires only on the node where the application inserts the
row: Spock applies replicated rows with `session_replication_role` set
to `replica`, when a trigger in the default `ENABLE` state does not
fire. The replicated row keeps its origin's node name.

The worker writes the embedding on the origin node, and that update
replicates like any other change.

Another way is a queue table that does not replicate, so each node sees
only the work its own writes created. Remove the queue from the
replication set with `spock.repset_remove_table()` on each node, because
each node keeps its own replication set membership. An `UNLOGGED` queue
table also stays local, because Spock does not replicate `UNLOGGED`
tables. A crash empties an `UNLOGGED` table, so after a restart a worker
must find rows with a `NULL` embedding again.

pgEdge Vectorizer has no multi-master handling of its own. Its trigger
fires only on the origin node. Its queue table belongs to the extension,
and Spock adds no table an extension script creates to a replication
set, so each node keeps its own queue. The chunk table from
`enable_vectorization()` differs: Spock replicates DDL run inside a
function only when `spock.allow_ddl_from_functions` is on (off by
default). With it off, a node has a chunk table only if you call the
function on that node, and that table gets chunks only for rows written
there. With it on, the chunk table replicates, but its `bigserial` key
can collide between nodes, and it carries a second unique constraint.
Treat pgEdge Vectorizer as a single-node tool until its documentation
covers multi-master use.

**On a multi-master cluster:** This rule applies only to a cluster.
On a single node, follow the `rag-async-embedding` rule.

Reference: [Spock limitations](https://github.com/pgEdge/spock/blob/v6.0.0-beta.2/docs/limitations.md)
