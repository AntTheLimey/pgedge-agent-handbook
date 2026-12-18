# Spock Documentation Bugs

This log records every place where pgEdge documentation disagrees with
the source, found while checking the skills. Each entry cites the doc
and the source at the same tag, so an owner can confirm it without
rerunning the research. Source wins unless a test says otherwise.

Spock entries are checked at tag `v6.0.0-beta.2` of `pgEdge/spock`.
Read a cited line with:

```sh
git -C <spock-repo> show v6.0.0-beta.2:<path> | sed -n '<from>,<to>p'
```

Status values:

- `found`: an agent reported it, not yet rechecked by hand.
- `verified`: the doc and source lines were reread and disagree.
- `tested`: reproduced on a three-node Spock 6.0.0-beta.2 cluster on
  Postgres 18.7, built with Spock's own `tests/docker` harness.
- `needs-test`: the source reading is plausible; a running cluster
  must confirm it.
- `reported`: raised with the owner; the issue or message is linked.
- `fixed`: the doc is corrected upstream.

Spock entries were checked against `main` at `56ba881c` (2026-12-09) before
reporting.

## Spock

### SD-1: REPLICA IDENTITY FULL with Delta-Apply

- **Doc:** `docs/limitations.md:30-34`. FULL "is supported when used in
  conjunction with Delta-Apply columns on tables that have a primary
  key".
- **Source:** `src/spock_repset.c:1095-1137` (rejection at
  `:1101-1103`). A table with `REPLICA IDENTITY FULL` cannot join a set
  that replicates `UPDATE` or `DELETE`.
- **Skills:** `ready-primary-keys`, `schema-primary-key-or-replica-identity`.
- **Status:** verified; reported in pgEdge/spock#829.

### SD-2: Partial unique indexes "ignored"

- **Doc:** `docs/limitations.md:49-50`. Partial secondary unique
  indexes "will be ignored for conflict resolution purposes".
- **Source:** `src/spock_common.c:176-200` and `:340-352`. With
  `spock.check_all_uc_indexes` on, Spock uses a partial unique index
  and evaluates its predicate.
- **Skills:** `ready-unique-constraints`, `schema-one-unique-constraint`.
- **Status:** verified; reported in pgEdge/spock#829.

### SD-3: Error text quoted for deferrable indexes

- **Doc:** `docs/limitations.md:59-70`. The doc is right that a
  deferrable constraint can lead to duplicate rows. Its quoted error
  ("doesn't support index rechecks needed for deferrable indexes") was
  not found in the source and did not appear in testing.
- **Test:** a duplicate on a `UNIQUE DEFERRABLE` column, written on two
  nodes, was applied on every node with no error and no
  `spock.exception_log` row; each node then held two rows with the same
  key. Postgres checks a deferrable key with a constraint trigger
  (`tgenabled = O`), which does not fire under
  `session_replication_role = replica`. An earlier reading of
  `src/spock_apply_heap.c:1337-1341` as "raises an error" was wrong;
  the rules have been corrected back.
- **Skills:** `schema-non-deferrable-unique`, `ready-unique-constraints`,
  `dist-cluster-schema-checklist`.
- **Status:** tested. Report only the error-text part; reported in pgEdge/spock#829.

### SD-4: New partitions must be added manually

- **Doc:** `docs/limitations.md:239-246`. Partitions created after sync
  "must be added manually using `spock.repset_add_partition()`".
- **Source:** `src/spock_autoddl.c:404`, `:492`. With AutoDDL on, a new
  partition joins a replication set automatically. The doc is right
  only when AutoDDL is off; it does not say so.
- **Test:** with AutoDDL on, a partition created after the parent joined
  `default` on every node, and its rows replicated.
- **Skills:** `schema-partitioning`.
- **Status:** tested; reported in pgEdge/spock#829.

### SD-5: Only CREATE DATABASE listed as not replicated

- **Doc:** `docs/limitations.md:258-265`. The "DDL Statements Not
  Replicated" list names only `CREATE DATABASE`.
- **Source:** `src/spock_functions.c:3390-3593`. AutoDDL skips many
  more statements, `ALTER SYSTEM` among them (`:3415`).
- **Skills:** agent-access role rules.
- **Status:** found; reported in pgEdge/spock#829.

### SD-6: AutoDDL adds only tables with a primary key

- **Doc:** `docs/managing/spock_autoddl.md:16-20`. Tables with primary
  keys go to `default`, tables without go to `default_insert_only`.
- **Source:** `src/spock_autoddl.c:404`, `:787-789`. A replica identity
  index also puts a table in `default`, and automatic membership also
  needs `spock.enable_ddl_replication` on, not only
  `spock.include_ddl_repset`.
- **Skills:** `schema-partitioning`, `rag-keep-chunks-in-sync`.
- **Status:** verified; reported in pgEdge/spock#829.

### SD-7: node_drop run on one surviving node

- **Doc:** `docs/recovery/catastrophic_node_failure.md:346-349`. "From
  one of the surviving nodes, call `spock.node_drop()`".
- **Test:** after n3 was stopped, `sub_drop` of n3's subscription on n1
  and on n2 each removed n3 from that node's `spock.node`. The doc's
  step 2, `spock.node_drop('n3')` without `ifexists`, then failed with
  "node n3 not found". Each survivor also kept its own slot for n3
  (`spk_demo_n1_sub_n1_n3`), which retains WAL; the doc does not say to
  drop it.
- **Skills:** `backup-rebuild-spock-node`.
- **Status:** tested; reported in pgEdge/spock#829.

### SD-8: Frozen rows lose their commit timestamp

- **Doc:** `docs/conflict_types.md:233-240`. Freezing replaces the
  transaction ID, so the timestamp "can no longer be retrieved" and the
  remote change always wins.
- **Source:** `src/spock_conflict.c:250-286`. Spock reads the raw
  `xmin`, which freezing keeps; the timestamp stays readable until
  commit timestamp data is truncated. Only rows frozen before 9.4 and
  carried by `pg_upgrade` have no timestamp.
- **Skills:** `conflict-track-commit-timestamp`.
- **Status:** verified; reported in pgEdge/spock#829.

### SD-9: read_retry_count counts retries after a first search

- **Doc:** `docs/configuring.md:327-332`, and the GUC description at
  `src/spock.c:1409-1415`. "If the row is still missing after the
  configured number of retries" implies one search plus N retries.
- **Source:** `src/spock_apply_heap.c:1473-1490`. The loop searches N
  times in all and waits after every miss, the last one included.
- **Skills:** `conflict-row-level-last-update-wins`.
- **Status:** verified; reported in pgEdge/spock#829.

### SD-10: sync_sequence is spock.sync_seq

- **Doc:** `docs/limitations.md:127` names `sync_sequence`.
- **Source:** `sql/spock--6.0.0.sql:779-780` defines `spock.sync_seq`.
- **Skills:** `id-node-offset-sequences`.
- **Status:** verified; reported in pgEdge/spock#829.

### SD-11: default_insert_only "only replicates INSERT"

- **Doc:** `docs/spock_functions/index.md:15`.
- **Source:** `src/spock_functions.c:284-294`. The set also has
  `replicate_truncate = true`.
- **Skills:** `ddl-truncate-list-tables` (states both sets send
  `TRUNCATE`).
- **Status:** verified; reported in pgEdge/spock#829.

### SD-12: Nullable unique constraints "not supported"

- **Doc:** `docs/configuring.md:156-157`. "Partial unique constraints are
  supported, but nullable unique constraints are not."
- **Source:** `src/spock_common.c:258-269`. Spock handles NULLs as
  distinct by default and honours `NULLS NOT DISTINCT`.
- **Test:** rows with `NULL` in a unique column, inserted on two nodes,
  replicated to every node with no error.
- **Skills:** none affected.
- **Status:** tested; reported in pgEdge/spock#829.

### SD-13: Slot sync worker counted on Postgres 18

- **Doc:** `docs/sizing.md:24-25`, `:33-37`. One slot sync worker per
  instance against `max_worker_processes`, on every node, every version.
- **Source:** `src/spock_failover_slots.c:2657-2680`. Spock does not
  register its worker on Postgres 18 and later; the native slot sync
  process is not a background worker. The page contradicts
  `docs/logical_slot_failover.md:24`, which says "Not registered".
- **Skills:** `config-spock-sizing`.
- **Status:** verified; reported in pgEdge/spock#829.

### SD-14: Native slot sync worker runs on every node

- **Doc:** `docs/logical_slot_failover.md:26-31`. A slot sync worker "is
  running on every node of the cluster, primary and standby alike", for
  every version.
- **Source:** true of Spock's own worker on 15 to 17. Postgres's native
  worker starts only on a standby with `sync_replication_slots = on`
  (Postgres claim, not Spock source).
- **Skills:** `ha-spock-slot-failover`.
- **Status:** found; reported in pgEdge/spock#829.

### SD-15: AutoDDL leaves a deferrable-key table out of every set

- **Doc:** `docs/managing/spock_autoddl.md:16-20` says tables without a
  primary key go to `default_insert_only`.
- **Test:** `CREATE TABLE t (id int PRIMARY KEY DEFERRABLE)` replicated
  to every node, but the table joined no replication set, and its
  inserts did not replicate. Nothing warned.
- **Skills:** `schema-non-deferrable-unique`, `ready-unique-constraints`,
  `dist-cluster-schema-checklist`.
- **Status:** tested; reported in pgEdge/spock#829.

### SD-16: SET LOGGED does not rejoin a replication set

- **Doc:** `docs/managing/spock_autoddl.md:21-22` says setting a table to
  `unlogged` removes it from replication, and is silent on the reverse.
- **Test:** a table created logged, set unlogged and then logged again,
  stayed out of every set, and its rows stopped replicating.
- **Skills:** `data-unlogged-temp-tables`.
- **Status:** tested; reported in pgEdge/spock#829.

## LOLOR

### LD-1: Migrating large objects through replicate_ddl

- **Doc:** `pgEdge/lolor` at `84c225d`: `README.md:118`,
  `docs/index.md:86`, `docs/lolor_release_notes.md:10`. Suggests
  `spock.replicate_ddl('SELECT lolor.migrate_from_native()')` to run the
  migration on every node.
- **Source:** Spock `src/spock_apply.c:4772-4780`. Inside
  `replicate_ddl`, a statement that is not DDL raises "spock.replicate_ddl()
  cannot execute %s statement".
- **Skills:** `data-large-objects-lolor`, `move-large-objects`.
- **Status:** fixed on `main` (2.0.0-rc.1), which no longer gives this
  advice. Released 1.2.x has no `migrate_from_native()` at all.

## Spock: Z0DAN

### ZD-1: Z0DAN requires the exact same Spock version

- **Doc:** `docs/modify/zodan/zodan_tutorial.md:175`.
- **Source:** `samples/Z0DAN/zodan.sql:169-199`. Z0DAN compares major
  and minor versions only, and lets the new node run a newer one.
- **Status:** fixed on `main` (`56ba881c`): the rewritten tutorial states the real rule.

## Other pgEdge Projects

These belong to other owners. Each cites the repo and ref checked.

### OP-1: Snowflake counter described as a wall-clock rate

- **Doc:** `snowflake@origin/main` (91e25b3): `docs/converting.md:108`,
  `docs/index.md:12`. At most 4096 values per millisecond, and the
  increment is honoured.
- **Source:** `snowflake.c:553-590`. On overflow, Snowflake moves the
  encoded millisecond ahead of the clock; on a new millisecond it resets
  the counter to 0 without the increment.
- **Status:** verified, not reported. The 4096 limit is per encoded
  millisecond, which the doc states correctly, and the increment is
  honoured; the wording is only open to misreading.

### OP-2: Snowflake get_epoch returns seconds since 2023

- **Doc:** `snowflake@origin/main:docs/snowflake_functions.md:27`.
- **Source:** `snowflake.c:299` adds the 2023 offset and returns Unix
  epoch seconds.
- **Status:** verified; reported in pgEdge/snowflake#77.

### OP-3: Semantic cache NULL TTL means no expiry

- **Doc:** `pg_semantic_cache@origin/main` (7a737cd):
  `docs/functions/cache_query.md:24`, `:120`. Same at `v0.1.0-beta4`.
- **Source:** `pg_semantic_cache.c:229`. A `NULL` TTL becomes 3600
  seconds and sets `expires_at`; the maximum is one year (`:235`).
- **Skills:** `cache-ttl-invalidation`.
- **Status:** verified; reported in pgEdge/pg_semantic_cache#8.

### OP-4: SafeSession block_c_functions describes a block-list

- **Doc:** `pgedge-safesession@v1.1:src/pgedge_safesession.c:2057-2062`,
  the setting's description: "a curated list of side-effecting
  built-ins".
- **Source:** `:100`, `:362-371`. The check is an allow-list of safe
  volatile built-ins; everything else volatile is blocked.
- **Status:** verified; reported in pgEdge/pgedge-safesession#98.

### OP-5: SafeSession comment says superusers are never restricted

- **Doc:** `pgedge-safesession@origin/main:src/pgedge_safesession.c:1853`.
- **Source:** `:1884-1891` restricts a superuser that delegates to a
  restricted role. v1.1 exempts every superuser (`:1021`).
- **Skills:** `session-enforce-read-only` (now scoped to 1.1).
- **Status:** verified; reported in pgEdge/pgedge-safesession#98.

### OP-6: ACE repair error offers an option it does not check

- **Doc:** the error text at `ace@origin/main:internal/consistency/repair/table_repair.go:457`
  (same at `v3.0.0:...:377`) names an explicit source of truth as an
  alternative to `--recovery-mode`.
- **Source:** the condition tests only for recovery mode.
- **Status:** verified; reported in pgEdge/ace#343.
