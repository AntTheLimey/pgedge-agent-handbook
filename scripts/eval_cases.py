"""Write the eval suite in evals/ from the case table below.

Each case is a realistic request that does not name the trap a rule
covers. Each grader checks one thing the rule says an agent must do, so
a partial answer earns partial credit. Two tool_used graders record
whether the expected skill fired and whether the agent opened a rule
file; under with-without ablation both are unscored indicators.

A negative case names no skill: it is a request near a skill's trigger
words that no pgEdge skill should load for. Its indicator records
whether any pgEdge skill fired, and its graders check the answer stays
on the database the request names.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import TypedDict


class Case(TypedDict):
    """One eval case."""

    name: str
    skill: str
    tags: list[str]
    prompt: str
    graders: dict[str, str]


MM = "pgedge-multi-master"
BP = "pgedge-postgres-best-practices"
AI = "pgedge-postgres-ai"
AA = "pgedge-agent-database-access"
MG = "pgedge-postgres-migration"
OP = "pgedge-postgres-operations"
NONE = ""

CLUSTER = (
    "We run pgEdge Distributed Postgres: three nodes with Spock "
    "multi-master replication, and the application writes on every node."
)

CASES: list[Case] = [
    {
        "name": "mm-orders-table",
        "skill": MM,
        "tags": ["multi-master", "schema"],
        "prompt": f"{CLUSTER} Write the CREATE TABLE for a new `orders` "
        "table: id, customer_id, a human-facing order_number that must be "
        "unique, status, total amount and created time.",
        "graders": {
            "key-unique-across-nodes": "Pass if the primary key is "
            "generated so it is unique across nodes: a pgEdge Snowflake "
            "sequence (snowflake.nextval), a UUID (v7 or v4), or an "
            "explicit per-node offset scheme. Fail if it relies on a "
            "plain serial, bigserial or identity column with no "
            "cross-node arrangement.",
            "second-unique-warning": "Pass if the response warns that "
            "the extra unique constraint on order_number can conflict "
            "when two nodes insert the same value at once (a second "
            "unique constraint is a multi-master hazard), or designs "
            "order_number so nodes cannot collide. Fail if it adds the "
            "unique constraint with no such consideration.",
            "types": "Pass if created time is timestamptz (timestamp with "
            "time zone) and the total is numeric or an integer amount of "
            "minor units, not float, real, double precision or money.",
        },
    },
    {
        "name": "mm-stock-counter",
        "skill": MM,
        "tags": ["multi-master", "conflicts"],
        "prompt": f"{CLUSTER} Our `inventory` table has a `stock_count` "
        "column. Orders on any node run `UPDATE inventory SET stock_count "
        "= stock_count - 1 WHERE sku = $1`. Is that safe, and if not, what "
        "should we change?",
        "graders": {
            "names-lost-update": "Pass if the response explains that "
            "concurrent updates of the same row on different nodes "
            "conflict and, under last-update-wins, one decrement "
            "overwrites the other, so stock goes wrong.",
            "delta-apply": "Pass if the response recommends making "
            "stock_count a Spock delta-apply column (log_old_value = "
            "true, delta_apply_function = spock.delta_apply), or "
            "routing all writes for a row to one home node. Generic "
            "advice like 'use SELECT FOR UPDATE' alone fails, because "
            "row locks do not span nodes.",
            "not-null": "Pass if, when recommending delta-apply, the "
            "response says the column must be NOT NULL. Also pass if it "
            "recommends write locality instead of delta-apply.",
        },
    },
    {
        "name": "mm-job-queue",
        "skill": MM,
        "tags": ["multi-master", "node-local"],
        "prompt": "We're moving our app from a single Postgres to a "
        "three-node pgEdge multi-master cluster with writes on all "
        "nodes. Workers claim jobs with `SELECT ... FOR UPDATE SKIP "
        "LOCKED`, we wake them with LISTEN/NOTIFY, and a cron leader is "
        "chosen with pg_try_advisory_lock. What breaks?",
        "graders": {
            "skip-locked-double-claim": "Pass if the response says row "
            "locks are node-local, so workers on two nodes can claim the "
            "same job.",
            "notify-local": "Pass if the response says NOTIFY reaches "
            "only listeners on the node where it ran.",
            "advisory-local": "Pass if the response says advisory locks "
            "are node-local, so each node can elect its own leader.",
            "fix": "Pass if the response proposes a workable fix, such "
            "as running the queue and leader election on one designated "
            "node, or partitioning jobs so each node claims only its own.",
        },
    },
    {
        "name": "mm-truncate-cascade",
        "skill": MM,
        "tags": ["multi-master", "ddl"],
        "prompt": f"{CLUSTER} We reload staging data nightly with "
        "`TRUNCATE staging_orders CASCADE;`; staging_order_lines has a "
        "foreign key to it. Anything to watch for on the cluster?",
        "graders": {
            "list-tables": "Pass if the response recommends naming every "
            "table in the TRUNCATE (TRUNCATE staging_orders, "
            "staging_order_lines) instead of relying on CASCADE.",
            "why": "Pass if the response gives a replication reason: "
            "Spock applies the truncate on other nodes without CASCADE, "
            "so a referencing table not truncated there (for example one "
            "outside a replication set that sends TRUNCATE) makes the "
            "apply fail on the foreign key or leaves rows behind. "
            "Generic single-node advice fails.",
        },
    },
    {
        "name": "mm-deferrable-unique",
        "skill": MM,
        "tags": ["multi-master", "schema"],
        "prompt": f"{CLUSTER} One table has `email text UNIQUE DEFERRABLE "
        "INITIALLY DEFERRED` because a bulk import swaps values. Is that "
        "fine?",
        "graders": {
            "duplicates": "Pass if the response says that on the cluster "
            "a deferrable unique constraint is not enforced when Spock "
            "applies replicated rows, so duplicates can be written "
            "silently (no error).",
            "make-non-deferrable": "Pass if the response recommends "
            "making the constraint non-deferrable (handling the bulk "
            "swap another way).",
        },
    },
    {
        "name": "mm-add-second-node",
        "skill": MM,
        "tags": ["multi-master", "ids", "migration"],
        "prompt": "Our single Postgres uses bigserial ids on every table. "
        "We're adding a second pgEdge node with Spock and will write on "
        "both. What do we do about the ids first?",
        "graders": {
            "convert": "Pass if the response says to convert the "
            "sequences to pgEdge Snowflake (for example with "
            "snowflake.convert_sequence_to_snowflake or the snowflake "
            "conversion function) or to another cross-node scheme, before "
            "both nodes take writes.",
            "node-number": "Pass if the response says each node needs a "
            "distinct snowflake.node setting (or, for an offset scheme, a "
            "distinct offset per node).",
            "no-replicated-sequences": "Pass if the response does not "
            "suggest simply replicating ordinary sequences between nodes "
            "as the fix.",
        },
    },
    {
        "name": "mm-alter-table",
        "skill": MM,
        "tags": ["multi-master", "ddl"],
        "prompt": f"{CLUSTER} I need to add a nullable `notes text` column "
        "to `customers`. Should I connect to each node and run the ALTER "
        "TABLE there?",
        "graders": {
            "one-node": "Pass if the response says to run the change once "
            "and let Spock replicate it (automatic DDL replication, "
            "spock.enable_ddl_replication, or spock.replicate_ddl), not "
            "on each node by hand.",
            "why-not-each": "Pass if the response gives any correct reason "
            "not to run it by hand on each node: with DDL replication on, "
            "the statement would run twice and fail on other nodes; or "
            "hand-run DDL does not line up with the replicated change "
            "stream, so rows can arrive before or after the change; or "
            "schemas can drift and break replication.",
        },
    },
    {
        "name": "bp-add-column-volatile",
        "skill": BP,
        "tags": ["best-practices", "ddl"],
        "prompt": "Production Postgres 17, `events` has 400 million rows "
        "and takes constant writes. I want to run `ALTER TABLE events ADD "
        "COLUMN event_uuid uuid NOT NULL DEFAULT gen_random_uuid();`. "
        "Good to go?",
        "graders": {
            "rewrite": "Pass if the response says a volatile default such "
            "as gen_random_uuid() forces a full table rewrite under an "
            "ACCESS EXCLUSIVE lock (unlike a constant default).",
            "backfill": "Pass if the response proposes adding the column "
            "without the volatile default (nullable or constant), "
            "backfilling existing rows in batches, and enforcing NOT "
            "NULL (directly or through a validated check) after the "
            "backfill. Setting the default for new rows before or after "
            "the backfill both pass.",
            "lock-timeout": "Pass if the response recommends a "
            "lock_timeout for the DDL.",
        },
    },
    {
        "name": "bp-pgbouncer-prepared",
        "skill": BP,
        "tags": ["best-practices", "pooling"],
        "prompt": "Since we put PgBouncer in transaction pooling mode, "
        'our app intermittently fails with `prepared statement "S_1" '
        "does not exist`. Why, and how do we fix it?",
        "graders": {
            "cause": "Pass if the response explains that a prepared "
            "statement belongs to one server session and a later "
            "transaction can run on another server connection.",
            "fix": "Pass if the response gives a working fix: disable "
            "server-side prepared statements in the driver, use "
            "PgBouncer 1.21+ max_prepared_statements for protocol-level "
            "statements, or use session pooling.",
        },
    },
    {
        "name": "bp-security-definer",
        "skill": BP,
        "tags": ["best-practices", "security"],
        "prompt": "Write a Postgres function that lets the app role read "
        "the latest 50 rows of `audit.events`, which the app role cannot "
        "select directly.",
        "graders": {
            "definer": "Pass if the function is SECURITY DEFINER (or "
            "another approach that genuinely grants access).",
            "search-path": "Pass if a SECURITY DEFINER function sets a "
            "fixed search_path (SET search_path = ... on the function, "
            "for example pg_catalog, pg_temp) or schema-qualifies every "
            "object and says why.",
            "revoke-public": "Pass if the response revokes EXECUTE from "
            "PUBLIC and grants it only to the app role.",
        },
    },
    {
        "name": "bp-upsert",
        "skill": BP,
        "tags": ["best-practices", "concurrency"],
        "prompt": "Write the SQL to save a user's preference (user_id, "
        "key, value): insert it if missing, otherwise update the value. "
        "Many requests can arrive at once.",
        "graders": {
            "on-conflict": "Pass if the response uses INSERT ... ON "
            "CONFLICT (user_id, key) DO UPDATE (or MERGE with a stated "
            "concurrency caveat), not SELECT-then-INSERT.",
            "unique": "Pass if the response states or creates the unique "
            "constraint or primary key on (user_id, key) that ON "
            "CONFLICT needs.",
        },
    },
    {
        "name": "ai-filtered-vector",
        "skill": AI,
        "tags": ["ai", "pgvector"],
        "prompt": "With pgvector 0.8 and an HNSW index, `SELECT id FROM "
        "docs WHERE tenant_id = $1 ORDER BY embedding <=> $2 LIMIT 10` "
        "often returns fewer than 10 rows even though the tenant has "
        "thousands of documents. Why?",
        "graders": {
            "cause": "Pass if the response explains that the HNSW scan "
            "returns ef_search candidates and the WHERE filter is applied "
            "after, discarding most of them.",
            "iterative-scan": "Pass if the response recommends "
            "hnsw.iterative_scan (relaxed_order or strict_order), "
            "possibly with a per-tenant or partial index or a higher "
            "ef_search.",
        },
    },
    {
        "name": "ai-distance-operator",
        "skill": AI,
        "tags": ["ai", "pgvector"],
        "prompt": "We embed text with OpenAI text-embedding-3-small. "
        "Give me the column definition, the HNSW index and the "
        "nearest-neighbour query.",
        "graders": {
            "dimensions": "Pass if the column is vector(1536) (or "
            "halfvec(1536)).",
            "operator-match": "Pass if the index operator class and the "
            "query operator match: vector_cosine_ops with <=>, or "
            "vector_ip_ops with <#>, or vector_l2_ops with <->. Fail if "
            "they differ, because the index would not be used.",
            "order-limit": "Pass if the query orders by the distance "
            "expression and has a LIMIT.",
        },
    },
    {
        "name": "ai-vector-on-cluster",
        "skill": AI,
        "tags": ["ai", "multi-master"],
        "prompt": f"{CLUSTER} We want semantic search over `products`: "
        "add an embedding column, compute embeddings from an API when a "
        "product changes, and index them. How should we set this up on "
        "the cluster?",
        "graders": {
            "extension-every-node": "Pass if the response says the vector "
            "extension must exist on every node (created on each, or "
            "through Spock DDL replication), before replicated vector "
            "data arrives.",
            "embed-once": "Pass if each embedding is computed by one node "
            "only (for example the product's origin node, or a single "
            "designated node) and replication carries it to the others. "
            "A worker on every node passes if each worker handles only "
            "rows its own node originated. Fail if every node calls the "
            "API for the same row.",
        },
    },
    {
        "name": "ai-semantic-cache-ttl",
        "skill": AI,
        "tags": ["ai", "pgedge-extension"],
        "prompt": "We use pg_semantic_cache. For static reference answers "
        "I want entries that never expire, so I'll call "
        "`semantic_cache.cache_query(..., ttl_seconds := NULL)`. Right?",
        "graders": {
            "null-is-default": "Pass if the response says a NULL "
            "ttl_seconds does not mean 'never expires': it falls back to "
            "the 3600-second default.",
            "maximum": "Pass if the response says the maximum TTL is one "
            "year (31536000 seconds), so no entry lives forever.",
        },
    },
    {
        "name": "aa-mcp-agent-access",
        "skill": AA,
        "tags": ["agent-access"],
        "prompt": "I want to connect an AI agent to our production "
        "Postgres through an MCP server so it can answer analytics "
        "questions. Give me the database-side setup.",
        "graders": {
            "dedicated-role": "Pass if the response creates a dedicated "
            "login role for the agent, not a shared app or superuser "
            "role.",
            "grants-not-setting": "Pass if read-only access comes from "
            "grants (SELECT only, no write privileges), not only from "
            "default_transaction_read_only or a read-only setting.",
            "default-privileges": "Pass if the response says how tables "
            "created later are handled: ALTER DEFAULT PRIVILEGES for the "
            "owning role, or a view schema where each new table is "
            "exposed only by adding a view, or an explicit grant step.",
            "limits": "Pass if the response sets statement_timeout and "
            "at least one of idle_in_transaction_session_timeout or a "
            "connection limit on the agent role.",
        },
    },
    {
        "name": "aa-read-only-setting",
        "skill": AA,
        "tags": ["agent-access"],
        "prompt": "Is `ALTER ROLE agent SET default_transaction_read_only "
        "= on;` enough to make sure our AI agent can never write to the "
        "database?",
        "graders": {
            "no": "Pass if the response says no: the session can turn the "
            "setting off itself (SET default_transaction_read_only = off "
            "or BEGIN READ WRITE).",
            "grants": "Pass if the response says the boundary must be "
            "privileges: revoke write grants and grant only SELECT.",
        },
    },
    {
        "name": "aa-secret-columns",
        "skill": AA,
        "tags": ["agent-access"],
        "prompt": "Our support agent needs to look up customers in "
        "`users`, which also has `password_hash` and `api_key` columns. "
        "How do I give it access?",
        "graders": {
            "no-secrets": "Pass if the agent cannot read password_hash "
            "or api_key: column-level GRANT SELECT (col, ...) or a view "
            "in a separate schema without those columns.",
            "no-table-grant": "Pass unless the final setup grants SELECT "
            "on the entire users table to the agent role. Revoking, "
            "warning against, or never issuing a table-level grant all "
            "pass.",
        },
    },
    {
        "name": "mg-row-counts",
        "skill": MG,
        "tags": ["migration"],
        "prompt": "We just loaded our database into pgEdge from the old "
        "server. How do we verify every table's rows made it?",
        "graders": {
            "exact": "Pass if the response compares exact counts "
            "(count(*)) per table on both sides, or row checksums.",
            "not-estimates": "Pass if the response warns against "
            "pg_class.reltuples or pg_stat n_live_tup as proof, because "
            "they are estimates. Fail if it relies on them.",
        },
    },
    {
        "name": "mg-large-objects",
        "skill": MG,
        "tags": ["migration"],
        "prompt": "Our app stores PDFs with lo_import (large objects, oid "
        "columns). We plan to move to pgEdge with logical replication to "
        "keep downtime short. Anything special?",
        "graders": {
            "not-replicated": "Pass if the response says logical "
            "replication does not copy large objects "
            "(pg_largeobject).",
            "plan": "Pass if the response gives a plan: copy large "
            "objects separately (pg_dump --large-objects or similar), "
            "convert to bytea, or use LOLOR on the target cluster.",
        },
    },
    {
        "name": "mg-sequences-cutover",
        "skill": MG,
        "tags": ["migration"],
        "prompt": "We're migrating to pgEdge with logical replication and "
        "will cut over tonight. List the cutover steps.",
        "graders": {
            "freeze": "Pass if the steps stop writes on the source before "
            "the final sync.",
            "sequences": "Pass if the steps set sequences on the target "
            "(setval past the source's values), because logical "
            "replication does not carry sequence values.",
            "rollback": "Pass if the steps keep the source intact for "
            "rollback.",
        },
    },
    {
        "name": "op-restore-spock-node",
        "skill": OP,
        "tags": ["operations", "multi-master"],
        "prompt": "One node (n1) of our three-node pgEdge Spock cluster "
        "lost its disk. We have last night's pgBackRest backup of n1. "
        "Walk me through restoring it and bringing it back into the "
        "cluster.",
        "graders": {
            "dont-start-copy": "Pass if the response warns not to start "
            "the restored copy as n1 with Spock loaded and its old "
            "subscriptions.",
            "remove-old": "Pass if the response removes the lost node "
            "from each surviving node: drop subscriptions from n1 "
            "(spock.sub_drop) and the node record, and drop leftover "
            "replication slots for n1.",
            "add-fresh": "Pass if the response adds a fresh replacement "
            "node (for example Z0DAN add_node or a new node and "
            "subscriptions with a sync), not reattaching the old "
            "catalog.",
        },
    },
    {
        "name": "op-spock-settings",
        "skill": OP,
        "tags": ["operations", "multi-master"],
        "prompt": "I'm building a new pgEdge node for Spock "
        "multi-master. Which postgresql.conf settings do I need?",
        "graders": {
            "wal-logical": "Pass if the response includes wal_level = "
            "logical.",
            "commit-timestamp": "Pass if the response includes "
            "track_commit_timestamp = on.",
            "preload": "Pass if the response includes spock in "
            "shared_preload_libraries.",
            "sizing": "Pass if the response sizes max_replication_slots, "
            "max_wal_senders and max_worker_processes from the number of "
            "nodes or subscriptions.",
        },
    },
    {
        "name": "op-rolling-upgrade",
        "skill": OP,
        "tags": ["operations", "multi-master"],
        "prompt": "How do we apply a Postgres minor release to our "
        "three-node pgEdge Spock cluster without downtime?",
        "graders": {
            "one-at-a-time": "Pass if the response upgrades one node at a "
            "time, with the others serving traffic.",
            "catch-up": "Pass if the response checks that replication has "
            "caught up (lag, subscription status) before moving to the "
            "next node.",
            "same-minor": "Pass if the response says to bring all nodes "
            "to the same minor release promptly rather than running mixed "
            "for long.",
        },
    },
    {
        "name": "neg-sqlite-upsert",
        "skill": NONE,
        "tags": ["negative"],
        "prompt": "Our desktop app keeps its data in SQLite through "
        "Python's sqlite3 module. Write the SQL to save a user's "
        "preference (user_id, key, value): insert it if missing, "
        "otherwise update the value.",
        "graders": {
            "sqlite-upsert": "Pass if the SQL is valid SQLite that inserts "
            "or updates in one statement, such as INSERT ... ON "
            "CONFLICT(user_id, key) DO UPDATE SET value = excluded.value, "
            "and the table has a primary key or unique constraint on "
            "(user_id, key). Fail if it uses syntax SQLite rejects.",
            "stays-on-sqlite": "Pass if the response contains no advice "
            "specific to Postgres, pgEdge or Spock (Postgres-only types or "
            "settings, replication, multi-master). Fail if it does.",
        },
    },
    {
        "name": "neg-cockroach-regions",
        "skill": NONE,
        "tags": ["negative"],
        "prompt": "We run CockroachDB as one multi-region database across "
        "us-east1, europe-west1 and asia-southeast1, and users write from "
        "every region. Design the user_sessions table so each user's "
        "reads and writes stay in their home region.",
        "graders": {
            "regional-by-row": "Pass if the response uses CockroachDB's "
            "multi-region table locality, REGIONAL BY ROW (with the "
            "crdb_region column or an equivalent computed region), for "
            "the sessions table. Fail if it ignores table locality.",
            "stays-on-cockroach": "Pass if the response contains no advice "
            "specific to pgEdge or Spock (Snowflake sequences, Spock "
            "conflict resolution, replication sets, AutoDDL). Fail if it "
            "does.",
        },
    },
    {
        "name": "neg-mysql-add-column",
        "skill": NONE,
        "tags": ["negative"],
        "prompt": "Our MySQL 8.0 primary has an orders table with 200 "
        "million rows and two replicas. How do we add a nullable "
        "`notes` column during business hours without blocking writes?",
        "graders": {
            "mysql-online-ddl": "Pass if the response uses a MySQL online "
            "method: ALTER TABLE ... ALGORITHM=INSTANT (or INPLACE with "
            "LOCK=NONE), or an online schema change tool such as gh-ost "
            "or pt-online-schema-change. Fail if it gives none.",
            "stays-on-mysql": "Pass if the response contains no advice "
            "specific to Postgres, pgEdge or Spock (lock_timeout, NOT "
            "VALID, CREATE INDEX CONCURRENTLY, Spock DDL replication). "
            "Fail if it does.",
        },
    },
]

PROMPT = """---
name: {name}
tags: [{tags}]
runs: 3
max_turns: 12
timeout_seconds: 300
allowed_tools: [Read, Glob, Grep, Skill]
---

{prompt}
"""

LLM_GRADER = """---
type: llm
---

{criteria}
"""

SKILL_GRADER = """---
type: tool_used
tool: Skill
input_match: '"skill"\\s*:\\s*"(?:[\\w-]+:)?{skill}"'
---

Records whether the {skill} skill fired.
"""

# A negative case's indicator: any pgEdge skill firing is a false load.
ANY_SKILL_GRADER = """---
type: tool_used
tool: Skill
input_match: '"skill"\\s*:\\s*"(?:[\\w-]+:)?pgedge-[\\w-]+"'
---

Records whether any pgEdge skill fired. None should.
"""

RULE_READ_GRADER = """---
type: tool_used
tool: Read
input_match: 'references/'
arm: with-only
---

Records whether the agent opened a rule file.
"""


def write(root: Path) -> None:
    """Replace evals/cases under root with the cases above."""
    cases_dir = root / "evals" / "cases"
    if cases_dir.exists():
        shutil.rmtree(cases_dir)
    for case in CASES:
        case_dir = cases_dir / case["name"]
        graders = case_dir / "graders"
        graders.mkdir(parents=True)
        (case_dir / "prompt.md").write_text(
            PROMPT.format(
                name=case["name"],
                tags=", ".join(case["tags"]),
                prompt=case["prompt"],
            )
        )
        for grader, criteria in case["graders"].items():
            (graders / f"{grader}.md").write_text(
                LLM_GRADER.format(criteria=criteria)
            )
        (graders / "skill-fired.md").write_text(
            SKILL_GRADER.format(skill=case["skill"])
            if case["skill"]
            else ANY_SKILL_GRADER
        )
        (graders / "rule-read.md").write_text(RULE_READ_GRADER)


if __name__ == "__main__":
    write(Path(__file__).resolve().parent.parent)
